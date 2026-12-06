"""Farmer-app API. Stateless: nothing from a request is stored or logged; the response is a pure function of the request and the server's envelope table.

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

from cropdss.advisor import ENGINE_VERSION, FACTOR_IDS, Advisor, AdvisorResult
from cropdss.knowledge import KnowledgeBase

from .crops import load_kb, load_tables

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


def _reason(r) -> dict:
    return {"code": r.code, "feature": r.feature, "given": r.given, "optimum": r.optimum, "tolerance": r.tolerance}


def _payload(res: AdvisorResult, req: AdviceRequest) -> dict:
    return {"validated": False, "engine_version": ENGINE_VERSION, "abstained": res.abstained, "abstain_reason": res.abstain_reason,
            "advice": [{"crop": a.crop, "tier": a.tier, "score": a.score, "reasons": [_reason(r) for r in a.reasons], "notes": [_reason(n) for n in a.notes]} for a in res.advice],
            "factors_used": res.factors_used, "factors_missing": res.factors_missing, "notices": res.notices}


def create_app(kb: KnowledgeBase | None = None, tables: dict | None = None, serve_web: bool = True, cors_origins: list[str] | None = None) -> FastAPI:
    kb = kb or load_kb(rds_path=os.environ.get("ECOCROP_RDS"))
    t = tables if tables is not None else load_tables()
    advisor = Advisor(kb, t.get("seasons"), t.get("family"), t.get("legumes", ()))
    app = FastAPI(title="Crop advice API", version=ENGINE_VERSION, docs_url=None, redoc_url=None, openapi_url=None)
    origins = cors_origins if cors_origins is not None else [o for o in os.environ.get("APP_ORIGINS", "").split(",") if o]
    if origins:
        app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["POST", "GET"], allow_headers=["content-type"])

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "engine_version": ENGINE_VERSION, "crops": len(kb.crops)}

    @app.get("/api/v1/crops")
    def crops():
        return {"crops": list(kb.crops), "factors": list(FACTOR_IDS), "seasons": list(SEASONS)}

    @app.post("/api/v1/advice")
    def advice(req: AdviceRequest):
        if req.previous_crop is not None and req.previous_crop not in kb.crops:
            raise HTTPException(status_code=422, detail="unknown previous_crop")
        numeric = {f: ((v.lo, v.hi) if isinstance(v, Interval) else v) for f in ("temperature", "ph", "rainfall") if (v := getattr(req, f)) is not None}
        res = advisor.advise(numeric, req.season, req.irrigation, req.previous_crop)
        return _payload(res, req)

    if serve_web and WEB.exists():
        @app.get("/sw.js", include_in_schema=False)
        def sw():                                              # the service worker must be served from the root scope and never cached by the browser HTTP cache
            return FileResponse(WEB / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})

        app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
    return app


def _default_app() -> FastAPI:
    return create_app()


def __getattr__(name):                                          # lazy: `uvicorn app.server.main:app` builds the app; importing the module for tests does not need envelopes.csv
    if name == "app":
        return _default_app()
    raise AttributeError(name)
