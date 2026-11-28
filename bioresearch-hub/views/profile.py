import json
import streamlit as st
from core import auth, db

u = auth.current(); uid = u["id"]
st.title("Profile")
st.caption(f"@{u['username']} · member since {u['created'][:10]}")
with st.form("prof"):
    name = st.text_input("Display name", u["display_name"]); uni = st.text_input("University", u["university"])
    field = st.text_input("Field of study", u["field"]); interests = st.text_input("Research interests", u["interests"], placeholder="e.g. molecular genetics, CRISPR, plant taxonomy")
    bio = st.text_area("About you", u["bio"], height=110)
    if st.form_submit_button("Save profile"):
        db.x("UPDATE users SET display_name=?,university=?,field=?,interests=?,bio=? WHERE id=?", (name.strip() or u["username"], uni, field, interests, bio, uid)); st.toast("Profile saved")
st.subheader("Password")
with st.form("pw", clear_on_submit=True):
    old = st.text_input("Current password", type="password"); new = st.text_input("New password (8+ characters)", type="password"); new2 = st.text_input("Repeat new password", type="password")
    if st.form_submit_button("Change password"):
        try:
            if new != new2: raise ValueError("The two new passwords don't match.")
            auth.change_password(uid, old, new); st.success("Password changed.")
        except ValueError as e: st.error(str(e))
st.subheader("Your data")
data = {t: db.q(f"SELECT * FROM {t} WHERE user_id=?", (uid,)) for t in db.USER_TABLES}
st.download_button("Download my data (JSON)", json.dumps(data, indent=2, ensure_ascii=False, default=str), f"{u['username']}_data.json")
if st.button("Log out"): auth.logout()