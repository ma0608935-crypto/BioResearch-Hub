import re, requests
H = {"User-Agent": "BioResearchHub/0.1 (student project)"}
def _strip(t): return re.sub(r"<[^>]+>", "", t or "").strip()

def epmc_search(query, year_from=None, open_access=False, size=15):
    q = query
    if year_from: q += f" AND PUB_YEAR:[{int(year_from)} TO 3000]"
    if open_access: q += " AND OPEN_ACCESS:y"
    r = requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", headers=H, timeout=20,
                     params={"query": q, "format": "json", "resultType": "core", "pageSize": size})
    r.raise_for_status()
    return [{"source": "Europe PMC", "ext_id": f"{p.get('source')}:{p.get('id')}", "title": _strip(p.get("title")),
             "authors": p.get("authorString", ""), "journal": p.get("journalTitle", ""), "year": p.get("pubYear", ""),
             "doi": p.get("doi", ""), "url": f"https://europepmc.org/article/{p.get('source')}/{p.get('id')}",
             "abstract": _strip(p.get("abstractText"))} for p in r.json()["resultList"]["result"]]

def crossref_doi(doi):
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi.strip(), flags=re.I)
    r = requests.get(f"https://api.crossref.org/works/{doi}", headers=H, timeout=20)
    if r.status_code == 404: raise LookupError("DOI not found in Crossref")
    r.raise_for_status(); m = r.json()["message"]
    au = ", ".join(f"{a.get('given','')} {a.get('family','')}".strip() for a in m.get("author", []))
    yr = (m.get("issued", {}).get("date-parts") or [[""]])[0][0]
    return {"source": "Crossref", "ext_id": m["DOI"], "title": _strip((m.get("title") or [""])[0]), "authors": au,
            "journal": (m.get("container-title") or [""])[0], "year": str(yr), "doi": m["DOI"],
            "url": m.get("URL", ""), "abstract": _strip(m.get("abstract"))}
