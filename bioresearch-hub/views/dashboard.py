import streamlit as st
from core import auth, db

me = auth.current(); uid = me['id']

rungs = "".join(f'<div class="rung" style="--i:{i}"><i></i><b></b><i></i></div>' for i in range(22))
st.markdown(f'<div class="hero"><div><h1>Sequences, papers and projects in one lab bench.</h1>'
            f'<p>Analyze DNA and protein sequences, search the literature through Europe PMC and Crossref, '
            f'and keep your notes, files and tasks together.</p></div><div class="helix">{rungs}</div></div>', unsafe_allow_html=True)

st.markdown(f"Welcome back, **{me['display_name']}**.")
n = lambda t: db.q(f"SELECT COUNT(*) n FROM {t} WHERE user_id=?", (uid,))[0]["n"]
for col, (label, val) in zip(st.columns(4), [("Saved papers", n("papers")), ("Projects", n("projects")),
                                             ("Library files", n("resources")), ("Analyses run", n("runs"))]):
    col.markdown(f'<div class="stat"><span>{val}</span>{label}</div>', unsafe_allow_html=True)

st.write("")
tools = [("Bioinformatics", "views/bioinformatics.py", "GC content, reverse complement, ORFs, protein properties and primer checks."),
         ("Research", "views/research.py", "Search Europe PMC, look up a DOI, and save papers to your library."),
         ("Drug Discovery", "views/drug_discovery.py", "Find targets and known compounds, draw molecules, check drug-likeness."),
         ("Projects", "views/projects.py", "Hypothesis, objectives, notes and a task list for each study.")]
for col, (t, page, d) in zip(st.columns(4), tools):
    with col.container(border=True):
        st.subheader(t); st.caption(d); st.page_link(page, label=f"Open {t}")

st.subheader("Recent analyses")
runs = db.q("SELECT tool,summary,at FROM runs WHERE user_id=? ORDER BY id DESC LIMIT 6", (uid,))
if runs: st.dataframe(runs, hide_index=True, use_container_width=True)
else: st.caption("Nothing yet. Run a tool in Bioinformatics and it will show up here.")