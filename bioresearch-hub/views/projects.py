import streamlit as st
from core import db

uid = st.session_state["uid"]

st.title("Projects")
with st.form("np", clear_on_submit=True):
    t = st.text_input("New project title")
    if st.form_submit_button("Create project") and t.strip(): db.x("INSERT INTO projects(user_id,title) VALUES(?,?)", (uid, t.strip())); st.rerun()
ps = db.q("SELECT * FROM projects WHERE user_id=? ORDER BY id DESC", (uid,))
if not ps: st.caption("Create your first project above."); st.stop()
p = st.selectbox("Project", ps, format_func=lambda r: r["title"])
tasks = db.q("SELECT * FROM tasks WHERE project_id=?", (p["id"],))
done = sum(t["done"] for t in tasks); st.progress(done / len(tasks) if tasks else 0.0, text=f"{done} of {len(tasks)} tasks done")
with st.form(f"pf{p['id']}"):
    desc = st.text_area("Description", p["description"]); hyp = st.text_area("Hypothesis", p["hypothesis"])
    obj = st.text_area("Objectives", p["objectives"]); notes = st.text_area("Notes", p["notes"], height=160)
    if st.form_submit_button("Save changes"):
        db.x("UPDATE projects SET description=?,hypothesis=?,objectives=?,notes=? WHERE id=? AND user_id=?", (desc, hyp, obj, notes, p["id"], uid)); st.toast("Saved")
st.subheader("Tasks")
for t in tasks:
    a, b = st.columns([8, 1])
    if a.checkbox(t["text"], bool(t["done"]), key=f"t{t['id']}") != bool(t["done"]):
        db.x("UPDATE tasks SET done=? WHERE id=? AND project_id=?", (1 - t["done"], t["id"], p["id"])); st.rerun()
    if b.button("✕", key=f"dt{t['id']}"): db.x("DELETE FROM tasks WHERE id=? AND project_id=?", (t["id"], p["id"])); st.rerun()
with st.form(f"tf{p['id']}", clear_on_submit=True):
    nt = st.text_input("Add a task")
    if st.form_submit_button("Add") and nt.strip(): db.x("INSERT INTO tasks(user_id,project_id,text) VALUES(?,?,?)", (uid, p["id"], nt.strip())); st.rerun()
if st.button("Delete this project"):
    db.x("DELETE FROM tasks WHERE project_id=?", (p["id"],)); db.x("DELETE FROM projects WHERE id=? AND user_id=?", (p["id"], uid)); st.rerun()