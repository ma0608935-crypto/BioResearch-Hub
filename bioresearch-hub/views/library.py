import pathlib, re, streamlit as st
from core import db

uid = st.session_state["uid"]

st.title("Library")
ROOT = pathlib.Path("data/library"); CATS = ["Molecular Biology", "Genetics", "Genetic Engineering", "Biotechnology", "Biochemistry", "Microbiology", "Immunology", "Genomics", "Proteomics", "Bioinformatics", "Biostatistics", "Other"]
ALLOWED = ["pdf", "fasta", "fa", "txt", "csv", "xlsx", "pdb", "docx"]
st.markdown('<div class="note warn">Only upload files you are allowed to share. Copyrighted books and papers without a license don\'t belong here.</div>', unsafe_allow_html=True)
with st.expander("Add a resource"):
    with st.form("up", clear_on_submit=True):
        f = st.file_uploader("File", type=ALLOWED); name = st.text_input("Title"); cat = st.selectbox("Category", CATS); tags = st.text_input("Tags (comma separated)")
        if st.form_submit_button("Save to library") and f:
            safe = re.sub(r"[^A-Za-z0-9._-]", "_", pathlib.Path(f.name).name)
            rid = db.x("INSERT INTO resources(user_id,name,category,tags,filename) VALUES(?,?,?,?,?)", (uid, name or f.name, cat, tags, ""))
            (ROOT / f"{rid}_{safe}").write_bytes(f.getvalue()); db.x("UPDATE resources SET filename=? WHERE id=? AND user_id=?", (f"{rid}_{safe}", rid, uid)); st.toast("Added")
c1, c2 = st.columns([3, 1]); s = c1.text_input("Search title or tags"); cat = c2.selectbox("Category", ["All"] + CATS, key="fc")
rows = [r for r in db.q("SELECT * FROM resources WHERE user_id=? ORDER BY id DESC", (uid,)) if (cat == "All" or r["category"] == cat) and s.lower() in (r["name"] + " " + r["tags"]).lower()]
if not rows: st.caption("No resources yet. Add one above.")
for r in rows:
    p = ROOT / r["filename"]
    with st.container(border=True):
        a, b, c = st.columns([4, 1, 1]); a.markdown(f"**{r['name']}**"); a.caption(f"{r['category']} · {r['tags']} · {r['uploaded'][:10]}")
        if p.exists(): b.download_button("Download", p.read_bytes(), p.name.split("_", 1)[1], key=f"d{r['id']}")
        if c.button("Delete", key=f"x{r['id']}"): p.unlink(missing_ok=True); db.x("DELETE FROM resources WHERE id=? AND user_id=?", (r["id"], uid)); st.rerun()