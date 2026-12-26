"""Fetch bibliographic records from Crossref for the extra references and format them as IEEE strings. Entries that cannot be fetched stay out of the papers."""
import json, re, time, urllib.request
DOIS = {
 "yadav26": "10.59543/mwg5gs97", "lobo08": "10.1111/j.1466-8238.2007.00358.x", "jv12": "10.1111/j.1466-8238.2011.00683.x",
 "sofaer19": "10.1111/2041-210x.13140", "allouche06": "10.1111/j.1365-2664.2006.01214.x", "leroy18": "10.1111/jbi.13402",
 "fourcade18": "10.1111/geb.12684", "beale08": "10.1073/pnas.0803506105", "bahn07": "10.1111/j.1466-8238.2007.00331.x",
 "roberts17": "10.1111/ecog.02881", "ploton20": "10.1038/s41467-020-18321-y", "koldas25": "10.1016/j.ecoinf.2025.103521", "valavi19": "10.1111/2041-210X.13107",
 "moller21": "10.3390/agronomy11040703", "rv13": "10.1016/j.agrformet.2011.09.005", "jahanshiri20": "10.3390/su12083110",
 "heikonen25": "10.1038/s43016-025-01135-w", "kummu21": "10.1016/j.oneear.2021.04.017", "sloat20": "10.1038/s41467-020-15076-4",
 "fh79": "10.1080/01621459.1979.10482505", "em73": "10.1080/01621459.1973.10481350", "drs05": "10.1093/biomet/92.1.183",
 "buhlmann67": "10.1017/s0515036100008989", "prity24": "10.1007/s44230-024-00081-3", "mah24": "10.1007/s43621-024-00292-5", "imlapc22": "10.18280/ria.360120",
 "dld21": "10.21421/D2/XFB1BZ", "shc26": "10.5281/zenodo.24269013",
}
def fmt_author(a):
    g = " ".join(p[0] + "." for p in re.split(r"[\s-]+", a.get("given", "").strip()) if p) if a.get("given") else ""
    return f"{g} {a.get('family','')}".strip() if a.get("family") else a.get("name", "")
out, bad = {}, {}
for key, doi in DOIS.items():
    rec = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"https://api.crossref.org/works/{doi}", headers={"User-Agent": "research-script/1.0"})
            rec = json.load(urllib.request.urlopen(req, timeout=30))["message"]
            break
        except Exception as e:
            time.sleep(2 + attempt * 2); err = str(e)
    if not rec:
        bad[key] = err; continue
    au = [fmt_author(a) for a in rec.get("author", [])]
    authors = ", ".join(au[:6]) + (" et al." if len(au) > 6 else "") if au else ""
    title = re.sub(r"<[^>]+>", "", (rec.get("title") or [""])[0]).rstrip(".")
    venue = (rec.get("container-title") or [rec.get("publisher", "")])[0]
    year = (rec.get("issued", {}).get("date-parts") or [[None]])[0][0]
    bits = [f'{authors}, "{title},"', f"*{venue}*" if venue else ""]
    if rec.get("volume"): bits.append(f"vol. {rec['volume']}")
    if rec.get("issue"): bits.append(f"no. {rec['issue']}")
    if rec.get("page"): bits.append(f"pp. {rec['page']}")
    elif rec.get("article-number"): bits.append(f"Art. no. {rec['article-number']}")
    bits.append(str(year)); s = ", ".join(b for b in bits if b) + f", doi: {rec['DOI']}."
    out[key] = {"ieee": s, "type": rec.get("type"), "authors_found": len(au)}
    time.sleep(0.8)
json.dump({"entries": out, "failed": bad}, open("refs_crossref.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "fetched;", len(bad), "failed", list(bad))
for k, v in out.items(): print(k, "|", v["ieee"][:200])
