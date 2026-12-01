"""Local RoboLab API: accounts, simulation telemetry and operator reports."""
import hashlib, hmac, json, os, secrets, sqlite3, time
from contextlib import contextmanager
from typing import Literal
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get('ROBOLAB_DB', ROOT / 'data' / 'robolab.db'))
@contextmanager
def db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    try:
        conn.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT UNIQUE COLLATE NOCASE, password TEXT NOT NULL, role TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id), expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS progress(user_id INTEGER PRIMARY KEY REFERENCES users(id), payload TEXT NOT NULL);''')
        yield conn
        conn.commit()
    finally: conn.close()

def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ':' + hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 300_000).hex()

def digest(token): return hashlib.sha256(token.encode()).hexdigest()

api = FastAPI(title='RoboLab API', version='3.0.0')
class Credentials(BaseModel):
    name: str = Field(min_length=3, max_length=40, pattern=r'^[a-zA-Z0-9_. -]+$')
    password: str = Field(min_length=8, max_length=128)
    role: str = 'student'
    teacher_key: str = ''
class TelemetryRecord(BaseModel):
    at: str = Field(max_length=40, pattern=r'^\d{4}-\d{2}-\d{2}T[0-9:.]+Z
    lessons: list[str] = Field(default_factory=list, max_length=20)
    quiz: int = Field(default=0, ge=0, le=6)
    runs: int = Field(default=0, ge=0, le=100000)
    circuits: int = Field(default=0, ge=0, le=100000)
    flights: int = Field(default=0, ge=0, le=100000)

@api.middleware('http')
async def local_origin(request: Request, call_next):
    # Local deployment only; reject cross-origin mutations.
    if request.method not in ('GET','HEAD','OPTIONS'):
        origin = request.headers.get('origin')
        if origin and origin != str(request.base_url).rstrip('/'):
            return Response('Cross-origin request rejected', status_code=403)
    return await call_next(request)

def current(request: Request):
    token = request.cookies.get('robolab_session','')
    with db() as c:
        user = c.execute('SELECT u.id,u.name,u.role FROM users u JOIN sessions s ON u.id=s.user_id WHERE s.token=? AND s.expires>?', (digest(token), int(time.time()))).fetchone()
    if not user: raise HTTPException(401, 'Sign in required')
    return dict(user)

def session(c, uid, response):
    token = secrets.token_urlsafe(32)
    c.execute('DELETE FROM sessions WHERE expires <= ?', (int(time.time()),))
    c.execute('INSERT INTO sessions VALUES (?,?,?)',(digest(token),uid,int(time.time())+86400*7))
    response.set_cookie('robolab_session', token, httponly=True, samesite='strict', max_age=86400*7)

@api.post('/api/register')
def register(body: Credentials, response: Response):
    if body.role not in ('student','teacher'): raise HTTPException(400,'Invalid role')
    if body.role == 'teacher':
        key = os.getenv('ROBOLAB_TEACHER_KEY','')
        if not key or not hmac.compare_digest(body.teacher_key,key): raise HTTPException(403,'Administrator registration requires the server setup key')
    with db() as c:
        try: uid = c.execute('INSERT INTO users(name,password,role) VALUES (?,?,?)',(body.name.strip(),password_hash(body.password),body.role)).lastrowid
        except sqlite3.IntegrityError: raise HTTPException(409,'Username already exists')
        session(c,uid,response)
    return {'name':body.name.strip(),'role':body.role}

@api.post('/api/login')
def login(body: Credentials,response: Response):
    with db() as c:
        user=c.execute('SELECT * FROM users WHERE name=?',(body.name.strip(),)).fetchone()
        if not user or not hmac.compare_digest(user['password'],password_hash(body.password,user['password'].split(':')[0])): raise HTTPException(401,'Invalid username or password')
        session(c,user['id'],response)
    return {'name':user['name'],'role':user['role']}

@api.post('/api/logout')
def logout(request: Request,response: Response):
    with db() as c: c.execute('DELETE FROM sessions WHERE token=?',(digest(request.cookies.get('robolab_session','')),))
    response.delete_cookie('robolab_session'); return {'ok':True}

@api.get('/api/me')
def me(user=Depends(current)): return user

@api.get('/api/progress')
def read_progress(user=Depends(current)):
    with db() as c: row=c.execute('SELECT payload FROM progress WHERE user_id=?',(user['id'],)).fetchone()
    return json.loads(row['payload']) if row else Progress().model_dump()

@api.put('/api/progress')
def save_progress(body: Progress,user=Depends(current)):
    with db() as c: c.execute('INSERT INTO progress VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET payload=excluded.payload',(user['id'],body.model_dump_json()))
    return body

@api.get('/api/classroom')
def classroom(user=Depends(current)):
    if user['role']!='teacher': raise HTTPException(403,'Administrator access only')
    with db() as c: rows=c.execute("SELECT u.name,p.payload FROM users u LEFT JOIN progress p ON u.id=p.user_id WHERE u.role='student' ORDER BY u.name").fetchall()
    return [{'name':r['name'], **(json.loads(r['payload']) if r['payload'] else Progress().model_dump())} for r in rows]

api.mount('/',StaticFiles(directory=ROOT/'static',html=True),name='web')
)
    kind: Literal['autonomous','program','benchmark','test']
    algorithm: Literal['astar','dijkstra','bfs','dfs','dsl','suite']
    scenario: Literal['warehouse','maze','open','blocked','all']
    status: Literal['reached','completed','no_route','stopped','failed','route_found','passed']
    steps: int | None = Field(default=None, ge=0, le=100000)
    collisions: int | None = Field(default=None, ge=0, le=100000)
    elapsed_ms: float | None = Field(default=None, ge=0, le=1e12)
    planned_steps: int | None = Field(default=None, ge=0, le=100)
    explored: int | None = Field(default=None, ge=0, le=100)
    efficiency: float | None = Field(default=None, ge=0, le=100)
    passed: int | None = Field(default=None, ge=0, le=100)
    total: int | None = Field(default=None, ge=0, le=100)

class Progress(BaseModel):
    records: list[TelemetryRecord] = Field(default_factory=list, max_length=200)
    # Legacy fields retained for compatibility with existing local data.
    lessons: list[str] = Field(default_factory=list, max_length=20)
    quiz: int = Field(default=0, ge=0, le=6)
    runs: int = Field(default=0, ge=0, le=100000)
    circuits: int = Field(default=0, ge=0, le=100000)
    flights: int = Field(default=0, ge=0, le=100000)

@api.middleware('http')
async def local_origin(request: Request, call_next):
    # Local deployment only; reject cross-origin mutations.
    if request.method not in ('GET','HEAD','OPTIONS'):
        origin = request.headers.get('origin')
        if origin and origin != str(request.base_url).rstrip('/'):
            return Response('Cross-origin request rejected', status_code=403)
    return await call_next(request)

def current(request: Request):
    token = request.cookies.get('robolab_session','')
    with db() as c:
        user = c.execute('SELECT u.id,u.name,u.role FROM users u JOIN sessions s ON u.id=s.user_id WHERE s.token=? AND s.expires>?', (digest(token), int(time.time()))).fetchone()
    if not user: raise HTTPException(401, 'Sign in required')
    return dict(user)

def session(c, uid, response):
    token = secrets.token_urlsafe(32)
    c.execute('DELETE FROM sessions WHERE expires <= ?', (int(time.time()),))
    c.execute('INSERT INTO sessions VALUES (?,?,?)',(digest(token),uid,int(time.time())+86400*7))
    response.set_cookie('robolab_session', token, httponly=True, samesite='strict', max_age=86400*7)

@api.post('/api/register')
def register(body: Credentials, response: Response):
    if body.role not in ('student','teacher'): raise HTTPException(400,'Invalid role')
    if body.role == 'teacher':
        key = os.getenv('ROBOLAB_TEACHER_KEY','')
        if not key or not hmac.compare_digest(body.teacher_key,key): raise HTTPException(403,'Teacher registration requires the server setup key')
    with db() as c:
        try: uid = c.execute('INSERT INTO users(name,password,role) VALUES (?,?,?)',(body.name.strip(),password_hash(body.password),body.role)).lastrowid
        except sqlite3.IntegrityError: raise HTTPException(409,'Username already exists')
        session(c,uid,response)
    return {'name':body.name.strip(),'role':body.role}

@api.post('/api/login')
def login(body: Credentials,response: Response):
    with db() as c:
        user=c.execute('SELECT * FROM users WHERE name=?',(body.name.strip(),)).fetchone()
        if not user or not hmac.compare_digest(user['password'],password_hash(body.password,user['password'].split(':')[0])): raise HTTPException(401,'Invalid username or password')
        session(c,user['id'],response)
    return {'name':user['name'],'role':user['role']}

@api.post('/api/logout')
def logout(request: Request,response: Response):
    with db() as c: c.execute('DELETE FROM sessions WHERE token=?',(digest(request.cookies.get('robolab_session','')),))
    response.delete_cookie('robolab_session'); return {'ok':True}

@api.get('/api/me')
def me(user=Depends(current)): return user

@api.get('/api/progress')
def read_progress(user=Depends(current)):
    with db() as c: row=c.execute('SELECT payload FROM progress WHERE user_id=?',(user['id'],)).fetchone()
    return json.loads(row['payload']) if row else Progress().model_dump()

@api.put('/api/progress')
def save_progress(body: Progress,user=Depends(current)):
    with db() as c: c.execute('INSERT INTO progress VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET payload=excluded.payload',(user['id'],body.model_dump_json()))
    return body

@api.get('/api/classroom')
def classroom(user=Depends(current)):
    if user['role']!='teacher': raise HTTPException(403,'Teacher access only')
    with db() as c: rows=c.execute("SELECT u.name,p.payload FROM users u LEFT JOIN progress p ON u.id=p.user_id WHERE u.role='student' ORDER BY u.name").fetchall()
    return [{'name':r['name'], **(json.loads(r['payload']) if r['payload'] else Progress().model_dump())} for r in rows]

api.mount('/',StaticFiles(directory=ROOT/'static',html=True),name='web')
