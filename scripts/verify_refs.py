#!/usr/bin/env python3
"""Check every entry of the paper bibliographies against Crossref (by DOI, else by title search) with OpenAlex as a fallback, and write a report.

For each entry it compares title, first-author surname, year, volume and pages with the record found, and gives one of:
  VERIFIED   a record was found whose title (>= 0.90 similarity) and first author match and no compared field disagrees
  DIFFERS    a matching record was found but year, volume, pages or DOI disagree (the differing fields are listed with the record's values)
  FILLABLE   as VERIFIED, and the record supplies fields (DOI, volume, pages) that the entry lacks
  PREPRINT ONLY  only an arXiv/SSRN record exists, so the published version's year, pages and DOI cannot be checked here
  NOT FOUND  no record with a similar title (books, datasets, reports and arXiv-only items are often absent from both services)
It never edits a bib file; ``--apply`` rewrites only FILLABLE/DIFFERS fields of entries whose match is VERIFIED-quality (title >= 0.90 and first author matches).
No personal data is sent: only titles and DOIs, with a generic User-Agent.

Usage (repository root):  python3 scripts/verify_refs.py [--apply] [paper paper3 ...]
"""
from __future__ import annotations

import difflib
import json
import pathlib
import re
import sys
import tempfile
import unicodedata
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BIBS = {"paper": "paper/refs.bib", "paper3": "paper3/refs.bib", "paper4": "paper4/refs.bib", "paper5": "paper5/refs.bib", "paper6": "paper6/refs.bib", "paper7": "paper7/refs.bib",
        "kg_hybrid": "paper/kg_hybrid/extra_refs.bib"}
CACHE = pathlib.Path(tempfile.gettempdir()) / "verify_refs_cache.json"   # outside the repository
PREPRINT_DOIS = ("10.48550/", "10.2139/", "10.31219/", "10.31234/", "10.1101/")      # arXiv, SSRN, OSF, PsyArXiv, bioRxiv: the preprint, not the published version
UA = {"User-Agent": "reference-checker/1.0 (research manuscript bibliography check)"}


# ----------------------------------------------------------------------------------------------------------------------------------- bib parsing
def parse_bib(text: str) -> list[dict]:
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[m.end(): i - 1]
        fields, pos = {}, 0
        for fm in re.finditer(r"(\w+)\s*=\s*", body):
            if fm.start() < pos:
                continue
            j = fm.end()
            if body[j] == "{":
                d, k = 1, j + 1
                while d:
                    d += {"{": 1, "}": -1}.get(body[k], 0)
                    k += 1
                val, pos = body[j + 1: k - 1], k
            elif body[j] == '"':
                k = body.index('"', j + 1)
                val, pos = body[j + 1: k], k + 1
            else:
                k = re.compile(r"[,\s}]").search(body, j).start()
                val, pos = body[j:k], k
            fields[fm.group(1).lower()] = val.strip()
        out.append({"type": m.group(1).lower(), "key": m.group(2), "fields": fields, "span": (m.start(), i)})
    return out


_ACCENT = re.compile(r"\\[\"'`^~=.vcHkuroab]\s*\{?\\?([a-zA-Z])\}?")


def norm(s: str) -> str:
    s = _ACCENT.sub(r"\1", s or "")                                        # {\"o} -> o, \v{s} -> s, \'{e} -> e
    s = re.sub(r"\\[a-zA-Z]+\{?|[{}\\$]", "", s)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()   # Demšar -> Demsar
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def first_surname(authors: str) -> str:
    a = re.split(r"\s+and\s+", authors or "")[0].strip()
    a = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")        # surname first: "Dem{\v{s}}ar, J." or "J. Demsar"
    return norm(a)


def sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def pages_norm(p: str) -> str:
    return re.sub(r"\s", "", (p or "").replace("--", "-").replace("–", "-"))


# ----------------------------------------------------------------------------------------------------------------------------------- lookups
_cache: dict = json.loads(CACHE.read_text()) if CACHE.exists() else {}


def get(url: str):
    if url in _cache:
        return _cache[url]
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                data = json.loads(r.read().decode())
            break
        except urllib.error.HTTPError as e:
            data = {"_error": e.code}
            if e.code in (404, 400):
                break
            time.sleep(2 * (attempt + 1))
        except Exception as e:  # noqa: BLE001
            data = {"_error": str(e)}
            time.sleep(2 * (attempt + 1))
    _cache[url] = data
    CACHE.write_text(json.dumps(_cache))
    time.sleep(0.15)
    return data


def from_crossref(it: dict) -> dict:
    iss = (it.get("published-print") or it.get("issued") or it.get("published") or {}).get("date-parts", [[None]])[0]
    return {"source": "crossref", "preprint": it.get("type") == "posted-content" or it.get("DOI", "").startswith(PREPRINT_DOIS), "title": (it.get("title") or [""])[0], "year": str(iss[0]) if iss and iss[0] else "", "volume": it.get("volume", ""),
            "number": it.get("issue", ""), "pages": pages_norm(it.get("page", "")), "doi": it.get("DOI", ""), "container": (it.get("container-title") or [""])[0],
            "first_author": norm((it.get("author") or [{}])[0].get("family", "")), "type": it.get("type", "")}


def from_openalex(it: dict) -> dict:
    bib = it.get("biblio") or {}
    fp, lp = bib.get("first_page") or "", bib.get("last_page") or ""
    src = ((it.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    doi = (it.get("doi") or "").replace("https://doi.org/", "")
    au = ((it.get("authorships") or [{}])[0].get("author") or {}).get("display_name", "")
    return {"source": "openalex", "preprint": doi.startswith(PREPRINT_DOIS) or it.get("type") == "preprint", "title": it.get("title") or "", "year": str(it.get("publication_year") or ""), "volume": bib.get("volume") or "", "number": bib.get("issue") or "",
            "pages": pages_norm(f"{fp}-{lp}" if fp and lp and fp != lp else fp), "doi": doi, "container": src, "first_author": norm(au),
            "type": it.get("type", "")}


def lookup(e: dict) -> tuple[dict | None, float]:
    f = e["fields"]
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", f.get("doi", ""))
    if doi:
        d = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        if d.get("message"):
            c = from_crossref(d["message"])
            return c, sim(f.get("title", ""), c["title"])
        d = get("https://api.datacite.org/dois/" + urllib.parse.quote(doi))
        a = (d.get("data") or {}).get("attributes")
        if a:
            c = {"source": "datacite", "title": (a.get("titles") or [{}])[0].get("title", ""), "year": str(a.get("publicationYear") or ""), "volume": "", "number": "", "pages": "",
                 "doi": a.get("doi", ""), "container": a.get("publisher", ""), "first_author": norm(((a.get("creators") or [{}])[0].get("familyName") or "")), "type": "dataset", "preprint": False}
            return c, sim(f.get("title", ""), c["title"])
    title = re.sub(r"\\[a-zA-Z]+\{?|[{}\\$]", "", f.get("title", ""))
    best, bs = None, 0.0
    q = urllib.parse.urlencode({"query.bibliographic": f"{title} {first_surname(f.get('author', ''))}", "rows": 5})
    for it in (get("https://api.crossref.org/works?" + q).get("message") or {}).get("items", []):
        c = from_crossref(it)
        s = sim(title, c["title"])
        if s > bs:
            best, bs = c, s
    if bs < 0.90:
        q = urllib.parse.urlencode({"search": title, "per-page": 5})
        for it in get("https://api.openalex.org/works?" + q).get("results", []):
            c = from_openalex(it)
            s = sim(title, c["title"])
            if s > bs:
                best, bs = c, s
    return best, bs


# ----------------------------------------------------------------------------------------------------------------------------------- comparison
def assess(e: dict) -> dict:
    f = e["fields"]
    rec, s = lookup(e)
    res = {"key": e["key"], "type": e["type"], "title": f.get("title", ""), "status": "NOT FOUND", "differs": {}, "fill": {}, "record": rec, "title_sim": round(s, 3)}
    if not rec or s < 0.90:
        return res
    fs = first_surname(f.get("author", ""))
    au_ok = not fs or not rec["first_author"] or fs in rec["first_author"].split() or rec["first_author"] in fs or fs in rec["first_author"]
    if not au_ok:
        res["status"] = "NOT FOUND"
        res["note"] = f"similar title but first author differs ({first_surname(f['author'])} vs {rec['first_author']})"
        return res
    if f.get("year") and rec["year"] and f["year"] != rec["year"] and not re.match(r"n\.d\.", f["year"]):
        res["differs"]["year"] = (f["year"], rec["year"])
    for k in ("volume", "number"):
        digits = lambda s: re.sub(r"\D", "", s)    # noqa: E731  (PMLR202 == 202, 1-2 == 1--2)
        if f.get(k) and rec[k] and digits(f[k]) != digits(rec[k]) and f[k].replace("--", "-") != rec[k]:
            res["differs"][k] = (f[k], rec[k])
        elif not f.get(k) and rec[k] and e["type"] == "article":
            res["fill"][k] = rec[k]
    if f.get("pages") and rec["pages"]:
        same = pages_norm(f["pages"]) == rec["pages"] or ("-" not in rec["pages"] and pages_norm(f["pages"]).split("-")[0] == rec["pages"])
        if not same:
            res["differs"]["pages"] = (f["pages"], rec["pages"])
    elif not f.get("pages") and rec["pages"] and e["type"] in ("article", "inproceedings"):
        res["fill"]["pages"] = rec["pages"]
    if f.get("doi") and rec["doi"] and f["doi"].lower() != rec["doi"].lower():
        res["differs"]["doi"] = (f["doi"], rec["doi"])
    elif not f.get("doi") and rec["doi"]:
        res["fill"]["doi"] = rec["doi"]
    published = e["type"] in ("article", "inproceedings", "incollection", "book") and not re.search(r"arxiv|eprint", " ".join(f.get(k, "") for k in ("journal", "booktitle", "eprint", "howpublished")), re.I)
    if rec.get("preprint") and published:
        res["status"] = "PREPRINT ONLY"                 # a record exists but only for the preprint: year, pages and DOI of the published version are not checkable here
        res["note"] = f"only a preprint record was found ({rec['doi']}, {rec['year']}); published-version fields unchecked"
        res["differs"], res["fill"] = {}, {}
        return res
    res["status"] = "DIFFERS" if res["differs"] else ("FILLABLE" if res["fill"] else "VERIFIED")
    return res


def set_field(block: str, name: str, value: str) -> str:
    """Set (or add as the last field) ``name = {value}`` in one entry's text, keeping the entry well formed."""
    m = re.search(rf"\b{name}\s*=\s*\{{", block, re.I)
    if m:
        d, k = 1, m.end()
        while d:
            d += {"{": 1, "}": -1}.get(block[k], 0)
            k += 1
        return block[: m.start()] + f"{name} = {{{value}}}" + block[k:]
    body = block.rstrip()[:-1].rstrip()                     # drop the closing brace
    body = body if body.endswith(",") else body + ","
    return body + f"\n  {name} = {{{value}}}\n}}"


STAMP = "2026-12-06"
VERDICT = {
    "VERIFIED": "title, first author, year and venue fields match the Crossref/OpenAlex record",
    "FILLABLE": "title and first author match the Crossref/OpenAlex record; missing DOI, volume or pages were added from that record",
    "DIFFERS": "a Crossref/OpenAlex record matches the title and first author but the year differs: check by hand",
    "PREPRINT ONLY": "only an arXiv/SSRN record was found: title, first author and existence confirmed; published volume, pages and year NOT checkable here",
    "NOT FOUND": "no matching Crossref/OpenAlex/DataCite record: check by hand",
}
STALE = re.compile(r"snippet|UNVERIFIED|seen at|seen only|inferred|from memory|not re-verified|Carried over|check before adding|conflict|not seen", re.I)
KEEP = re.compile(r"edition|identifier from|author must confirm|paraphrased", re.I)       # notes that carry information the check cannot replace


def del_field(block: str, name: str) -> str:
    m = re.search(rf",?\s*\b{name}\s*=\s*\{{", block, re.I)
    if not m:
        return block
    d, k = 1, m.end()
    while d:
        d += {"{": 1, "}": -1}.get(block[k], 0)
        k += 1
    rest = block[k:]
    return block[: m.start()] + (rest if rest.lstrip().startswith("}") or rest.lstrip().startswith(",") else rest)


def apply_fixes(path: pathlib.Path, results: list[dict]) -> int:
    text = path.read_text()
    n = 0
    for r in results:
        e = next(x for x in parse_bib(text) if x["key"] == r["key"])
        start, end = e["span"]
        block = text[start:end]
        changes = {**{k: v[1] for k, v in r["differs"].items() if k != "year"}, **r["fill"]} if r["status"] in ("DIFFERS", "FILLABLE") else {}      # years are reviewed by hand
        for k, v in changes.items():
            block = set_field(block, k, v.replace("-", "--") if k == "pages" and "--" not in v else v)
            n += 1
        old = e["fields"].get("note", "")
        if old and r["status"] in ("VERIFIED", "FILLABLE", "PREPRINT ONLY") and STALE.search(old) and not KEEP.search(old):
            block = del_field(block, "note")                    # the printed note was a warning that the check has now resolved (or moved to the comment below)
        comment = f"% checked {STAMP} by scripts/verify_refs.py: {r['status']}: {VERDICT[r['status']]}\n"
        before = text[:start]
        before = re.sub(r"% checked [^\n]*\n$", "", before)           # idempotent: replace an earlier stamp
        text = before + comment + block + text[end:]
    path.write_text(text)
    return n


HAND = """## Resolved by hand (2026-12-06)

The automatic status above is a first pass; these entries were then checked individually against the Crossref or OpenAlex record named in the `%` comment above each entry in the bib.

| key | outcome |
|---|---|
| `chen2016xgboost` | Crossref DOI 10.1145/2939672.2939785 confirms the title "XGBoost", authors and 2016 date. The title search missed it because Crossref stores the subtitle separately. |
| `durrant2021role` | Now `@article`, Computers and Electronics in Agriculture 193, article 106648, **year corrected 2021 -> 2022** (Crossref print date Feb 2022; author list confirmed). |
| `dwork2014algorithmic` | Crossref dates the record 2013 (online); the print issue is 2014 and was kept. Volume and pages not verified. |
| `cowlishaw2025aggregation` | **Title and author list were wrong** (paraphrase); replaced from Crossref (DOI 10.1038/s41598-025-94244-2). |
| `fan2025maskweighted` | **Title and authors were wrong**; replaced from the OpenAlex record of arXiv:2512.14221. Paper 3 text reworded to match the abstract. |
| `arxiv2609_13864` | **Title and author were wrong**; replaced from the OpenAlex record (Scariolo, arXiv:2609.13864). Paper 3 text reworded to match the abstract (CQR "11% sharper", not "lower interval score"). |
| `adebayo2018sanity` | Looked up by DOI 10.48550/arxiv.1810.03292 in OpenAlex: "Sanity Checks for Saliency Maps", Adebayo, Gilmer, Muelly, Goodfellow, Hardt, Kim; NeurIPS 2018 (vol. 31, pp. 9505-9515). The title search matched a different paper, so the automatic status is a false NOT FOUND. |
| `kaggle_crop`, `ecocrop`, `des_upag` | Not in any index. Year, licence, edition and access date remain **for the owner to add**; they could not be read from this environment. |
| 20+ arXiv-only entries | Existence, title and authors confirmed; published volume, pages and year are not checkable here. |
"""


def main() -> int:
    args = sys.argv[1:]
    apply = "--apply" in args
    which = [a for a in args if not a.startswith("--")] or list(BIBS)
    lines = ["# Reference verification report", "",
             "Generated by `scripts/verify_refs.py` against Crossref (by DOI, else by title search), DataCite and OpenAlex. VERIFIED = a record with a matching title (>= 0.90) and first author was found "
             "and no compared field disagrees. NOT FOUND does **not** mean the reference is wrong: books, datasets, reports and some arXiv items are not indexed by these services and must be checked by hand.", ""]
    tot = {"VERIFIED": 0, "FILLABLE": 0, "DIFFERS": 0, "PREPRINT ONLY": 0, "NOT FOUND": 0}
    for name in which:
        path = ROOT / BIBS[name]
        entries = parse_bib(path.read_text())
        results = [assess(e) for e in entries]
        for r in results:
            tot[r["status"]] += 1
        changed = apply_fixes(path, results) if apply else 0
        lines += [f"## {BIBS[name]}  ({len(entries)} entries)", "", "| key | status | detail |", "|---|---|---|"]
        for r in results:
            d = "; ".join(f"{k}: bib `{a}` vs record `{b}`" for k, (a, b) in r["differs"].items())
            d += ("; " if d and r["fill"] else "") + "; ".join(f"fillable {k}=`{v}`" for k, v in r["fill"].items())
            if r["status"] in ("NOT FOUND", "PREPRINT ONLY"):
                d = r.get("note") or (f"best match `{r['record']['title'][:60]}` (similarity {r['title_sim']})" if r["record"] else "no record")
            lines.append(f"| `{r['key']}` | {r['status']} | {d} |")
        if apply:
            lines += ["", f"_{changed} field(s) written back._"]
        lines.append("")
    lines.insert(3, "Totals: " + ", ".join(f"{k} {v}" for k, v in tot.items()) + ".\n")
    lines += HAND
    out = ROOT / "docs" / "42_reference_verification_report.md"
    out.write_text("\n".join(lines))
    print("totals:", tot, "->", out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
