import pandas as pd, requests, streamlit as st
from core import db, sources

uid = st.session_state["uid"]

st.title("Research")
SAVE = "INSERT OR IGNORE INTO papers(user_id,source,ext_id,title,authors,journal,year,doi,url,abstract) VALUES(?,?,?,?,?,?,?,?,?,?)"

def card(p, key, saved=False):
    with st.container(border=True):
        st.markdown(f"**{p['title']}**"); st.caption(f"{p['authors'][:160]} · {p['journal']} · {p['year']} · {p['source']}")
        if p["abstract"]:
            with st.expander("Abstract"): st.write(p["abstract"])
        a, b, _ = st.columns([1, 1, 4])
        if p["url"]: a.link_button("Open source", p["url"])
        if saved:
            if b.button("Remove", key="rm" + key): db.x("DELETE FROM papers WHERE ext_id=? AND user_id=?", (p["ext_id"], uid)); st.rerun()
        elif b.button("Save", key="sv" + key):
            db.x(SAVE, (uid,) + tuple(p[k] for k in ("source", "ext_id", "title", "authors", "journal", "year", "doi", "url", "abstract"))); st.toast("Saved")

t1, t2, t3 = st.tabs(["Search literature", "DOI lookup", "Saved papers"])
with t1:
    with st.form("s"):
        q = st.text_input("Topic, title, author or keywords"); c1, c2 = st.columns(2)
        yr = c1.number_input("Published from year (0 = any)", 0, 2100, 0); oa = c2.checkbox("Open access only")
        go = st.form_submit_button("Search Europe PMC")
    if go and q.strip():
        try: st.session_state["res"] = sources.epmc_search(q, yr or None, oa)
        except requests.RequestException: st.error("Europe PMC isn't reachable right now. Check your connection and try again.")
    res = st.session_state.get("res")
    if res is not None and not res: st.info("No results. Try broader keywords.")
    for i, p in enumerate(res or []): card(p, f"s{i}")
with t2:
    d = st.text_input("DOI", placeholder="10.1000/xyz123")
    if st.button("Look up") and d.strip():
        try: st.session_state["doi"] = sources.crossref_doi(d)
        except LookupError as e: st.warning(str(e))
        except requests.RequestException: st.error("Crossref isn't reachable right now.")
    if st.session_state.get("doi"): card(st.session_state["doi"], "doi")
with t3:
    saved = db.q("SELECT * FROM papers WHERE user_id=? ORDER BY id DESC", (uid,))
    if not saved: st.caption("Saved papers appear here.")
    else:
        st.download_button("Export CSV", pd.DataFrame(saved).drop(columns=["id", "user_id"]).to_csv(index=False), "saved_papers.csv")
        for p in saved: card(p, f"p{p['id']}", saved=True)