import hashlib, hmac, os, pathlib, re, shutil, time
import streamlit as st
from core import db

ITER = 310_000
GENERIC = "Wrong username or password."

def _hash(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, ITER)

def register(username, display, pw):
    u = username.strip().lower()
    if not re.fullmatch(r"[a-z0-9_.]{3,30}", u): raise ValueError("Username must be 3–30 characters: letters, numbers, dot or underscore.")
    if len(pw) < 8: raise ValueError("Password must be at least 8 characters.")
    if db.q("SELECT 1 FROM users WHERE username=?", (u,)): raise ValueError("That username is already taken.")
    first = not db.q("SELECT 1 FROM users LIMIT 1")
    salt = os.urandom(16)
    uid = db.x("INSERT INTO users(username,display_name,pw_hash,salt) VALUES(?,?,?,?)", (u, display.strip() or u, _hash(pw, salt), salt))
    if first:  # the first account adopts anything saved before accounts existed
        for t in db.USER_TABLES: db.x(f"UPDATE {t} SET user_id=? WHERE user_id=0", (uid,))
        old = pathlib.Path("data/drug_discovery.json")
        if old.exists():
            dst = pathlib.Path(f"data/users/{uid}"); dst.mkdir(parents=True, exist_ok=True); shutil.move(str(old), dst / "drug_discovery.json")
    return uid

def login(username, pw):
    rows = db.q("SELECT * FROM users WHERE username=?", (username.strip().lower(),))
    if not rows:
        _hash(pw, b"0" * 16); raise ValueError(GENERIC)  # same cost whether or not the user exists
    r = rows[0]
    if r["locked_until"] > time.time(): raise ValueError("Too many failed attempts. Try again in a few minutes.")
    if hmac.compare_digest(_hash(pw, r["salt"]), r["pw_hash"]):
        db.x("UPDATE users SET failed=0, locked_until=0 WHERE id=?", (r["id"],)); return r["id"]
    n = r["failed"] + 1
    db.x("UPDATE users SET failed=?, locked_until=? WHERE id=?", (0 if n >= 5 else n, time.time() + 300 if n >= 5 else 0, r["id"]))
    raise ValueError(GENERIC)

def change_password(uid, old, new):
    r = db.q("SELECT pw_hash, salt FROM users WHERE id=?", (uid,))[0]
    if not hmac.compare_digest(_hash(old, r["salt"]), r["pw_hash"]): raise ValueError("Current password is wrong.")
    if len(new) < 8: raise ValueError("New password must be at least 8 characters.")
    salt = os.urandom(16); db.x("UPDATE users SET pw_hash=?, salt=? WHERE id=?", (_hash(new, salt), salt, uid))

def current():
    uid = st.session_state.get("uid")
    if not uid: return None
    rows = db.q("SELECT id,username,display_name,university,field,interests,bio,created FROM users WHERE id=?", (uid,))
    return rows[0] if rows else None

def _start(uid):
    st.session_state.clear()  # nothing from a previous user may survive in this tab
    st.session_state.update(splashed=True, uid=uid); st.rerun()

def logout():
    st.session_state.clear(); st.session_state["splashed"] = True; st.rerun()

def login_page():
    _, mid, _ = st.columns([1, 1.4, 1])
    with mid.container(key="auth"):
        st.markdown('<div class="brand big">Bio<em>Research</em> Hub</div>', unsafe_allow_html=True)
        st.caption("Your projects, saved papers and files stay private to your account.")
        t1, t2 = st.tabs(["Log in", "Create account"])
        with t1, st.form("login"):
            u = st.text_input("Username", key="li_u"); p = st.text_input("Password", type="password", key="li_p")
            if st.form_submit_button("Log in", use_container_width=True):
                try: _start(login(u, p))
                except ValueError as e: st.error(str(e))
        with t2, st.form("register"):
            n = st.text_input("Display name", key="rg_n"); u = st.text_input("Username", key="rg_u")
            p = st.text_input("Password (8+ characters)", type="password", key="rg_p"); p2 = st.text_input("Repeat password", type="password", key="rg_p2")
            if st.form_submit_button("Create account", use_container_width=True):
                try:
                    if p != p2: raise ValueError("The two passwords don't match.")
                    _start(register(u, n, p))
                except ValueError as e: st.error(str(e))