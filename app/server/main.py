"""Farmer-app API. Advice is stateless: nothing from an advice request is stored or logged; the response is a pure function of the request and the
server's envelope table. Accounts and fields (app/server/accounts.py) are the only stored data, kept only after the farmer consents, and deletable.

Run:  uvicorn app.server.main:app          (from the repository root; needs `pip install -e '.[app]'` and app/server/data/envelopes.csv, see scripts/export_envelopes.py)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated, Literal, Union

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator

from cropdss import irrigation
from cropdss.advisor import ENGINE_VERSION, FACTOR_IDS, Advisor, AdvisorResult
from cropdss.knowledge import KnowledgeBase

from .accounts import Store, make_router
from .crops import load_kb, load_soil, load_tables

WEB = Path(__file__).resolve().parent.parent / "web"
SEASONS = ("kharif", "rabi", "zaid")


class Interval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lo: float
    hi: float

    @model_validator(mode="after")
    def _ordered(self):
        if self.lo > self.hi:
            raise ValueError("lo must not exceed hi")
        return self


Number = Annotated[float, Field(allow_inf_nan=False)]
Value = Union[Number, Interval]
# physical limits (reject, never clip or guess): mean growing-season temperature degC, soil pH, annual rainfall mm
LIMITS = {"temperature": (-10.0, 50.0), "ph": (3.0, 11.0), "rainfall": (0.0, 12000.0)}


class AdviceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    temperature: Value | None = None
    ph: Value | None = None
    rainfall: Value | None = None
    season: Literal["kharif", "rabi", "zaid"] | None = None
    irrigation: Literal["irrigated", "rainfed"] | None = None
    previous_crop: str | None = Field(default=None, max_length=40)
    texture: Literal["light", "medium", "heavy"] | None = None
    drainage: Literal["poor", "good", "excessive"] | None = None
    salinity: Literal["low", "medium", "high"] | None = None
    n_kg_ha: Number | None = Field(default=None, ge=0, le=2000)          # Soil Health Card values; status only, see cropdss.advisor.NUTRIENT_LIMITS
    p_kg_ha: Number | None = Field(default=None, ge=0, le=500)
    k_kg_ha: Number | None = Field(default=None, ge=0, le=3000)

    @model_validator(mode="after")
    def _limits(self):
        for f, (lo, hi) in LIMITS.items():
            v = getattr(self, f)
            if v is None:
                continue
            a, b = (v.lo, v.hi) if isinstance(v, Interval) else (v, v)
            if a < lo or b > hi:
                raise ValueError(f"{f} outside the allowed range {lo}..{hi}")
        return self


class IrrigationRequest(BaseModel):
    """A soil-moisture reading with the sensor's limits. All moisture values are percent volumetric water content as the sensor reports it."""

    model_config = ConfigDict(extra="forbid")
    theta: Number = Field(ge=0, le=100)
    field_capacity: Number = Field(ge=0, le=100)
    wilting_point: Number = Field(ge=0, le=100)
    root_depth_mm: Number = Field(gt=0, le=3000)
    allowable_depletion: Number | None = Field(default=None, gt=0, lt=1)
    efficiency: Number | None = Field(default=None, gt=0, le=1)
    half_width_pp: Number = Field(default=0.0, ge=0, le=50)
    forecast_rain_mm: Number = Field(default=0.0, ge=0, le=1000)

    @model_validator(mode="after")
    def _order(self):
        if not self.wilting_point < self.field_capacity:
            raise ValueError("wilting_point must be below field_capacity")
        return self


def _reason(r) -> dict:
    return {"code": r.code, "feature": r.feature, "given": r.given, "optimum": r.optimum, "tolerance": r.tolerance, "value": r.value, "classes": list(r.classes) if r.classes else None}


def _payload(res: AdvisorResult, req: AdviceRequest) -> dict:
    return {"validated": False, "engine_version": ENGINE_VERSION, "abstained": res.abstained, "abstain_reason": res.abstain_reason,
            "advice": [{"crop": a.crop, "tier": a.tier, "score": a.score, "reasons": [_reason(r) for r in a.reasons], "notes": [_reason(n) for n in a.notes]} for a in res.advice],
            "factors_used": res.factors_used, "factors_missing": res.factors_missing, "notices": res.notices, "nutrients": res.nutrients}


def create_app(kb: KnowledgeBase | None = None, tables: dict | None = None, serve_web: bool = True, cors_origins: list[str] | None = None, soil: dict | None = None,
               accounts_db: str | None = None) -> FastAPI:
    if soil is None and kb is None:
        soil = load_soil(rds_path=os.environ.get("ECOCROP_RDS"))
    kb = kb or load_kb(rds_path=os.environ.get("ECOCROP_RDS"))
    t = tables if tables is not None else load_tables()
    advisor = Advisor(kb, t.get("seasons"), t.get("family"), t.get("legumes", ()), soil_rules={c: {f: (r["optimal"], r["tolerated"]) for f, r in fr.items()} for c, fr in (soil or {}).items()})
    app = FastAPI(title="Crop advice API", version=ENGINE_VERSION, docs_url=None, redoc_url=None, openapi_url=None)
    origins = cors_origins if cors_origins is not None else [o for o in os.environ.get("APP_ORIGINS", "").split(",") if o]
    if origins:
        app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["POST", "GET", "PUT", "DELETE"], allow_headers=["content-type", "authorization"])
    db_path = accounts_db if accounts_db is not None else os.environ.get("ACCOUNTS_DB", "")
    if db_path:                                                # no database path: advice-only server, nothing stored
        app.include_router(make_router(Store(db_path)))

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "engine_version": ENGINE_VERSION, "crops": len(kb.crops), "accounts": bool(db_path)}

    @app.get("/api/v1/crops")
    def crops():
        return {"crops": list(kb.crops), "factors": list(FACTOR_IDS), "seasons": list(SEASONS), "soil_rules_loaded": bool(soil)}

    @app.post("/api/v1/advice")
    def advice(req: AdviceRequest):
        if req.previous_crop is not None and req.previous_crop not in kb.crops:
            raise HTTPException(status_code=422, detail="unknown previous_crop")
        numeric = {f: ((v.lo, v.hi) if isinstance(v, Interval) else v) for f in ("temperature", "ph", "rainfall") if (v := getattr(req, f)) is not None}
        res = advisor.advise(numeric, req.season, req.irrigation, req.previous_crop, {"texture": req.texture, "drainage": req.drainage, "salinity": req.salinity},
                             {"n": req.n_kg_ha, "p": req.p_kg_ha, "k": req.k_kg_ha})
        return _payload(res, req)

    @app.post("/api/v1/irrigation")
    def irrigation_advice(req: IrrigationRequest):
        d = irrigation.decide(req.theta, req.field_capacity, req.wilting_point, req.root_depth_mm, req.allowable_depletion, req.efficiency, req.half_width_pp, req.forecast_rain_mm)
        return {"validated": False, "engine_version": irrigation.ENGINE_VERSION, "state": d.state, "codes": d.codes, "trigger": d.trigger, "deficit_pp": d.deficit_pp, "net_mm": d.net_mm,
                "gross_mm": d.gross_mm, "half_width_pp": d.half_width_pp, "assumptions": d.assumptions}

    if serve_web and WEB.exists():
        @app.get("/sw.js", include_in_schema=False)
        def sw():                                              # the service worker must be served from the root scope and never cached by the browser HTTP cache
            return FileResponse(WEB / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})

        app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
    return app


def _default_app() -> FastAPI:
    default_db = str(Path(__file__).resolve().parent / "data" / "accounts.sqlite")   # gitignored; ACCOUNTS_DB="" turns accounts off
    if not os.environ.get("ACCOUNTS_SECRET") and not Path(default_db).exists():
        default_db = ""                                          # no secret and no earlier accounts: advice only
    return create_app(accounts_db=os.environ.get("ACCOUNTS_DB", default_db))


def __getattr__(name):                                          # lazy: `uvicorn app.server.main:app` builds the app; importing the module for tests does not need envelopes.csv
    if name == "app":
        return _default_app()
    raise AttributeError(name)
