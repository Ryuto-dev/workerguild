"""多用户 Web 表单（Claude 风格 UI + 中/英切换；原型级认证 + 同步执行，正式版为 P1）。

启动：uvicorn server.app:app --reload  ->  http://127.0.0.1:8000
- 注册即送 100 工人币（模拟期欢迎金，mint 记账可审计）
- 每个用户独立钱包与任务史；发布任务必须登录
- UI 全量双语（EN/zh），偏好存 localStorage，默认跟随浏览器语言
- 认证为原型级：PBKDF2 口令 + HttpOnly Cookie 会话（7 天）
"""
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import Cookie, FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from workerguild import units
from workerguild.auth import UserStore
from workerguild.pipeline import Market

app = FastAPI(title="WorkerGuild · 百工", version="0.4.0")
market = Market()
users = UserStore(market.data_dir / "users.sqlite")

WELCOME_BONUS_COINS = 100.0
COOKIE = "guild_session"


class AuthIn(BaseModel):
    username: str
    password: str


class SubmitIn(BaseModel):
    goal: str = ""
    content: str
    worker_id: Optional[str] = None


def current_user(guild_session: Optional[str] = Cookie(None)) -> str:
    username = users.user_for_token(guild_session)
    if not username:
        raise HTTPException(status_code=401, detail="请先登录 / Please sign in first")
    return username


@app.get("/api/workers")
def workers():
    return [
        {
            "worker_id": w.worker_id,
            "display_name": w.display_name,
            "price": units.fmt(w.price_gongfen),
            "capabilities": w.capabilities,
            "description": w.description,
        }
        for w in market.registry.workers.values()
    ]


@app.post("/api/auth/register")
def register(body: AuthIn, response: Response):
    try:
        users.register(body.username, body.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"{e} / {EN_ERRORS.get(str(e), 'Invalid input')}")
    market.ledger.fund(body.username, units.coins_to_gongfen(WELCOME_BONUS_COINS))
    token = users.create_session(body.username)
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=7 * 24 * 3600)
    return {"username": body.username, "welcome_bonus": units.fmt(units.coins_to_gongfen(WELCOME_BONUS_COINS))}


EN_ERRORS = {
    "用户名需 3-32 位字母/数字/下划线/连字符": "Username must be 3-32 chars (letters, digits, _ or -)",
    "密码至少 6 位": "Password must be at least 6 characters",
    "用户名已被注册": "Username already taken",
}


@app.post("/api/auth/login")
def login(body: AuthIn, response: Response):
    if not users.verify(body.username, body.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误 / Wrong username or password")
    token = users.create_session(body.username)
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=7 * 24 * 3600)
    return {"username": body.username}


@app.post("/api/auth/logout")
def logout(response: Response, guild_session: Optional[str] = Cookie(None)):
    if guild_session:
        users.drop_session(guild_session)
    response.delete_cookie(COOKIE)
    return {"ok": True}


@app.get("/api/me")
def me(guild_session: Optional[str] = Cookie(None)):
    username = users.user_for_token(guild_session)
    if not username:
        return {"username": None}
    return {
        "username": username,
        "balance": units.fmt(market.ledger.balance(username)),
        "tasks": [
            {
                "task_id": t["task_id"],
                "state": t["state"],
                "worker_id": t["worker_id"],
                "goal": t["goal"],
                "budget": units.fmt(t["budget_gongfen"]),
                "passed": (t["verify"] or {}).get("passed"),
            }
            for t in market.list_tasks(buyer=username)
        ],
    }


@app.post("/api/tasks")
def submit(body: SubmitIn, guild_session: Optional[str] = Cookie(None)):
    username = users.user_for_token(guild_session)
    if not username:
        raise HTTPException(status_code=401, detail="请先登录 / Please sign in first")
    worker_id = body.worker_id if body.worker_id not in (None, "", "auto") else None
    task = market.submit(goal=body.goal or "(未填写)", content=body.content, worker_id=worker_id, buyer=username)
    return {
        "task_id": task.task_id,
        "state": task.state,
        "worker_id": task.worker_id,
        "budget": units.fmt(task.budget_gongfen),
        "verify": task.verify_report,
        "output": (task.result or {}).get("output"),
        "error": (task.result or {}).get("error"),
        "balance": units.fmt(market.ledger.balance(username)),
    }


PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>WorkerGuild · 百工</title>
<style>
:root{
  --bg:#F5F4EE; --card:#FEFDFA; --ink:#26251F; --muted:#83817A;
  --line:#E6E3D9; --accent:#D97757; --accent-h:#C05E3D;
  --ok:#527149; --bad:#B0483D; --code-bg:#F0EEE6;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font:15px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;}
.wrap{max-width:820px;margin:0 auto;padding:40px 20px 80px}
h1{font:600 30px/1.2 Georgia,"Times New Roman","Songti SC",SimSun,serif;margin:0;letter-spacing:.2px}
.tag{color:var(--muted);font-size:14px;margin-top:6px}
header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:26px}
.lang{border:1px solid var(--line);background:var(--card);color:var(--muted);border-radius:999px;
  padding:6px 14px;font-size:13px;cursor:pointer}
.lang:hover{color:var(--ink)}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;
  box-shadow:0 1px 2px rgba(38,37,31,.04);padding:22px 24px;margin-bottom:18px}
.card h3{font:600 17px Georgia,"Songti SC",SimSun,serif;margin:0 0 12px}
label{display:block;font-size:13px;color:var(--muted);margin:14px 0 6px}
input,select,textarea{width:100%;padding:10px 12px;font:inherit;color:var(--ink);
  background:#fff;border:1px solid var(--line);border-radius:10px;outline:none}
input:focus,select:focus,textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(217,119,87,.15)}
textarea{height:200px;font:13px/1.55 Consolas,Menlo,monospace;resize:vertical}
button.primary{background:var(--accent);color:#fff;border:0;border-radius:10px;
  padding:11px 22px;font:600 14px inherit;cursor:pointer;margin-top:16px}
button.primary:hover{background:var(--accent-h)}
button.primary:disabled{background:#D8B6A5;cursor:default}
button.ghost{background:transparent;border:1px solid var(--line);color:var(--muted);
  border-radius:10px;padding:10px 18px;font:inherit;font-size:14px;cursor:pointer;margin-top:16px}
button.ghost:hover{color:var(--ink)}
.flow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;color:var(--muted);
  font-size:12.5px;margin:4px 0 18px}
.flow .pill{border:1px solid var(--line);border-radius:999px;padding:3px 11px;background:#fff}
.flow .arr{color:#C9C6BB}
.bar{display:flex;justify-content:space-between;align-items:center}
.hello{font-size:15px}
.hello b{font-weight:600}
.hello .bal{color:var(--muted);font-size:13.5px;margin-left:10px}
table{width:100%;border-collapse:collapse;font-size:13.5px}
td,th{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left}
th{color:var(--muted);font-weight:500;font-size:12.5px;text-transform:uppercase;letter-spacing:.4px}
.badge{display:inline-block;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:500}
.badge.ok{background:#E7EDE4;color:var(--ok)}
.badge.bad{background:#F4E1DC;color:var(--bad)}
pre{background:var(--code-bg);border:1px solid var(--line);border-radius:12px;color:var(--ink);
  padding:16px;font:12.5px/1.6 Consolas,Menlo,monospace;overflow:auto;white-space:pre-wrap;margin:0}
.muted{color:var(--muted);font-size:13px}
footer{color:#A5A297;font-size:12px;text-align:center;margin-top:30px}
#authbox .row{display:flex;gap:10px;flex-wrap:wrap}
#authbox input{width:180px}
.empty{color:var(--muted);font-size:13.5px;padding:10px 0}
</style></head><body><div class="wrap">

<header>
  <div>
    <h1>WorkerGuild <span style="font-weight:400">· 百工</span></h1>
    <div class="tag" data-i18n="tagline"></div>
  </div>
  <button class="lang" id="langBtn" onclick="toggleLang()"></button>
</header>

<div class="flow" id="flowbar"></div>

<div class="card" id="userbar" style="display:none">
  <div class="bar">
    <div class="hello"><b id="who"></b><span class="bal" id="bal"></span></div>
    <button class="ghost" style="margin-top:0" onclick="logout()" data-i18n="logout"></button>
  </div>
</div>

<div class="card" id="authbox">
  <h3 data-i18n="authTitle"></h3>
  <div class="row">
    <input id="u" data-i18n-ph="phUser">
    <input id="p" type="password" data-i18n-ph="phPass">
    <button class="primary" style="margin-top:0" onclick="doAuth('login')" data-i18n="login"></button>
    <button class="ghost" style="margin-top:0" onclick="doAuth('register')" data-i18n="register"></button>
  </div>
  <div class="muted" style="margin-top:10px" data-i18n="authHint"></div>
</div>

<div id="taskbox" style="display:none">
  <div class="card">
    <h3 data-i18n="newTask"></h3>
    <label data-i18n="lbGoal"></label>
    <input id="goal" data-i18n-ph="phGoal">
    <label data-i18n="lbWorker"></label>
    <select id="worker"><option value="auto" data-i18n="autoOpt"></option></select>
    <label data-i18n="lbContent"></label>
    <textarea id="content"># Demo Doc
##  Section
Trailing spaces right here
* star bullet
+ plus bullet
</textarea>
    <button class="primary" onclick="go()" id="goBtn" data-i18n="submit"></button>
  </div>

  <div class="card">
    <h3 data-i18n="myTasks"></h3>
    <div id="history"></div>
  </div>

  <div class="card">
    <h3 data-i18n="result"></h3>
    <pre id="out"></pre>
  </div>
</div>

<footer data-i18n="footer"></footer>
</div>

<script>
const I18N = {
  zh: {
    tagline:"卖任务，不卖 token——为结果兜底的 AI 工人行会。",
    flow:["发布","托管","派单","确定性验收","结算 / 退款"],
    authTitle:"登录或注册",
    phUser:"用户名（3-32 位）", phPass:"密码（≥6 位）",
    login:"登录", register:"注册 · 送 100 币",
    authHint:"模拟期：注册即送 100 工人币演示金；每人独立钱包，数据互不可见。",
    logout:"退出",
    hello:"你好，", balance:"余额",
    newTask:"发布任务",
    lbGoal:"任务目标", phGoal:"例如：帮我清理这份 Markdown",
    lbWorker:"指派工人", autoOpt:"auto · 自动派单（按成功率与价格）",
    lbContent:"任务内容（Markdown 文本）",
    submit:"托管并派单",
    myTasks:"我的任务",
    thTask:"任务", thWorker:"工人", thResult:"结果", thAmount:"金额",
    settled:"✓ 已结算", refunded:"✗ 已退款",
    empty:"还没有任务，发一个试试。",
    result:"执行结果",
    waiting:"等待提交…", running:"执行中…",
    failSubmit:"提交失败",
    verify:"验收", output:"产出", error:"错误",
    kTask:"任务", kWorker:"工人", kEscrow:"托管", kBal:"余额",
    stateSettled:"验收通过，已结算", stateRefunded:"未通过，已退款",
  },
  en: {
    tagline:"Buy tasks, not tokens — a guild of AI workers that stand behind results.",
    flow:["Submit","Escrow","Dispatch","Deterministic verify","Settle / Refund"],
    authTitle:"Sign in or register",
    phUser:"Username (3-32 chars)", phPass:"Password (≥6)",
    login:"Sign in", register:"Register · +100 coins",
    authHint:"Simulation period: registration grants 100 demo WorkerCoins; each user has an isolated wallet.",
    logout:"Sign out",
    hello:"Hello, ", balance:"Balance",
    newTask:"New task",
    lbGoal:"Task goal", phGoal:"e.g. Clean up this Markdown",
    lbWorker:"Assign worker", autoOpt:"auto · dispatch by success rate & price",
    lbContent:"Task content (Markdown)",
    submit:"Escrow & dispatch",
    myTasks:"My tasks",
    thTask:"Task", thWorker:"Worker", thResult:"Result", thAmount:"Amount",
    settled:"✓ Settled", refunded:"✗ Refunded",
    empty:"No tasks yet — submit one!",
    result:"Result",
    waiting:"Waiting for submission…", running:"Running…",
    failSubmit:"Submission failed",
    verify:"Verification", output:"Output", error:"Error",
    kTask:"Task", kWorker:"Worker", kEscrow:"Escrowed", kBal:"Balance",
    stateSettled:"Verified — settled", stateRefunded:"Failed — refunded",
  }
};
let LANG = localStorage.getItem('guild_lang') || (navigator.language && navigator.language.startsWith('zh') ? 'zh' : 'en');
const t = k => I18N[LANG][k];

function applyI18n(){
  document.documentElement.lang = LANG === 'zh' ? 'zh-CN' : 'en';
  document.getElementById('langBtn').textContent = LANG === 'zh' ? 'English' : '中文';
  document.querySelectorAll('[data-i18n]').forEach(el => el.textContent = t(el.dataset.i18n));
  document.querySelectorAll('[data-i18n-ph]').forEach(el => el.placeholder = t(el.dataset.i18nPh));
  document.getElementById('flowbar').innerHTML =
    t('flow').map((s,i) => `<span class="pill">${s}</span>`).join('<span class="arr">→</span>');
}
function toggleLang(){ LANG = LANG === 'zh' ? 'en' : 'zh'; localStorage.setItem('guild_lang', LANG); applyI18n(); loadMe(); }

async function loadMe(){
  const d = await (await fetch('/api/me')).json();
  const logged = !!d.username;
  document.getElementById('userbar').style.display = logged ? 'block' : 'none';
  document.getElementById('authbox').style.display = logged ? 'none' : 'block';
  document.getElementById('taskbox').style.display = logged ? 'block' : 'none';
  if(!logged) return;
  document.getElementById('who').textContent = t('hello') + d.username;
  document.getElementById('bal').textContent = '· ' + t('balance') + ' ' + d.balance;
  const h = document.getElementById('history');
  h.innerHTML = d.tasks.length
    ? `<table><tr><th>${t('thTask')}</th><th>${t('thWorker')}</th><th>${t('thResult')}</th><th>${t('thAmount')}</th></tr>` +
      d.tasks.map(x => `<tr><td>${x.task_id}</td><td>${x.worker_id}</td>
        <td><span class="badge ${x.passed ? 'ok' : 'bad'}">${x.passed ? t('settled') : t('refunded')}</span></td>
        <td>${x.budget}</td></tr>`).join('') + '</table>'
    : `<div class="empty">${t('empty')}</div>`;
}
async function doAuth(kind){
  const r = await fetch('/api/auth/' + kind, {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({username:u.value, password:p.value})});
  const d = await r.json(); if(!r.ok){ alert(d.detail || t('failSubmit')); return; }
  p.value=''; loadMe();
}
async function logout(){ await fetch('/api/auth/logout', {method:'POST'}); loadMe(); }

fetch('/api/workers').then(r=>r.json()).then(ws=>ws.forEach(w=>{
  const o=document.createElement('option'); o.value=w.worker_id;
  o.textContent=`${w.display_name} · ${w.price}`; document.getElementById('worker').appendChild(o);
}));

async function go(){
  const out=document.getElementById('out'), b=document.getElementById('goBtn');
  b.disabled=true; out.textContent=t('running');
  const r=await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({goal:document.getElementById('goal').value,
      content:document.getElementById('content').value,
      worker_id:document.getElementById('worker').value})});
  const d=await r.json(); b.disabled=false;
  if(!r.ok){ out.textContent='❌ '+(d.detail||t('failSubmit')); return; }
  out.innerHTML=(d.state==='SETTLED'?'<span class="badge ok">'+t('stateSettled')+'</span>'
      :'<span class="badge bad">'+t('stateRefunded')+'</span>')
    +`\\n${t('kTask')}: ${d.task_id}   ${t('kWorker')}: ${d.worker_id}   ${t('kEscrow')}: ${d.budget}   ${t('kBal')}: ${d.balance}`
    +`\\n${t('verify')}: `+JSON.stringify(d.verify,null,2)
    +(d.error?`\\n${t('error')}: ${d.error}`
      :`\\n${t('output')}:\\n`+(typeof d.output==='string'?d.output:JSON.stringify(d.output,null,2)));
  loadMe();
}
applyI18n(); loadMe();
document.getElementById('out').textContent = t('waiting');
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE
