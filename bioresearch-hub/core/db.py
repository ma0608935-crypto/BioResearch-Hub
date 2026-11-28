import sqlite3, pathlib
DB = pathlib.Path("data/hub.db")
DB.parent.mkdir(exist_ok=True)
USER_TABLES = ["projects", "tasks", "papers", "resources", "runs"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, display_name TEXT, pw_hash BLOB NOT NULL, salt BLOB NOT NULL,
  university TEXT DEFAULT '', field TEXT DEFAULT '', interests TEXT DEFAULT '', bio TEXT DEFAULT '', failed INTEGER DEFAULT 0, locked_until REAL DEFAULT 0, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, title TEXT, description TEXT DEFAULT '', hypothesis TEXT DEFAULT '', objectives TEXT DEFAULT '', notes TEXT DEFAULT '', created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, project_id INTEGER, text TEXT, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS papers(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, source TEXT, ext_id TEXT, title TEXT, authors TEXT, journal TEXT, year TEXT, doi TEXT, url TEXT, abstract TEXT, saved TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, ext_id));
CREATE TABLE IF NOT EXISTS resources(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, name TEXT, category TEXT, tags TEXT, filename TEXT, uploaded TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, tool TEXT, summary TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
_ready = False

def _migrate(c):
    """Upgrade a database created before accounts existed."""
    for t in USER_TABLES:
        if "user_id" not in [r[1] for r in c.execute(f"PRAGMA table_info({t})")]:
            c.execute(f"ALTER TABLE {t} ADD COLUMN user_id INTEGER DEFAULT 0")
    if "ext_id TEXT UNIQUE" in c.execute("SELECT sql FROM sqlite_master WHERE name='papers'").fetchone()[0]:
        c.executescript("""ALTER TABLE papers RENAME TO papers_old;
CREATE TABLE papers(id INTEGER PRIMARY KEY, user_id INTEGER DEFAULT 0, source TEXT, ext_id TEXT, title TEXT, authors TEXT, journal TEXT, year TEXT, doi TEXT, url TEXT, abstract TEXT, saved TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, ext_id));
INSERT INTO papers(id,user_id,source,ext_id,title,authors,journal,year,doi,url,abstract,saved) SELECT id,user_id,source,ext_id,title,authors,journal,year,doi,url,abstract,saved FROM papers_old;
DROP TABLE papers_old;""")
    c.commit()

def _c():
    global _ready
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    if not c.execute("SELECT 1 FROM sqlite_master WHERE name='users'").fetchone():
        c.executescript(SCHEMA); _migrate(c)
    return c

def q(sql, args=()):
    c = _c()
    try: return [dict(r) for r in c.execute(sql, args).fetchall()]
    finally: c.close()

def x(sql, args=()):
    c = _c()
    try:
        cur = c.execute(sql, args); c.commit(); return cur.lastrowid
    finally: c.close()

def log_run(tool, summary):
    import streamlit as st
    x("INSERT INTO runs(user_id,tool,summary) VALUES(?,?,?)", (st.session_state.get("uid", 0), tool, summary))