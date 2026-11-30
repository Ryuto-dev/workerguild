"""多用户 Web 表单——法国大革命风格（Révolution）· 中/英/法三语。

设计语言：羊皮纸底、镌刻衬线（Didot/宋体）、三色徽记、条款（Article）式排版、
罗马数字、纯色平涂（无渐变、无冷灰、无 emoji 图标）。主徽标 brand/napoleon.svg
（拿破仑骑马，致敬大卫《拿破仑翻越阿尔卑斯山》）。

启动：uvicorn server.app:app --reload  ->  http://127.0.0.1:8000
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

app = FastAPI(title="WorkerGuild · 百工", version="0.5.0")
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
        en = EN_ERRORS.get(str(e), "Invalid input")
        raise HTTPException(status_code=400, detail=f"{e} / {en}")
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
<title>WorkerGuild · 百工 — Liberté des tâches</title>
<style>
:root{
  --paper:#F2EBDA; --card:#FAF6EA; --ink:#221F1A; --muted:#6E675A;
  --line:#D9CFB4; --line-soft:#E4DCC6;
  --bleu:#1F3A93; --bleu-h:#182E75; --bleu-tint:#E3E7F2;
  --rouge:#A6212E; --rouge-tint:#F0DEDA; --gold:#8C7340; --gold-2:#C9A75A;
  --serif:"Didot","Bodoni MT","Playfair Display",Georgia,"Times New Roman",serif;
  --sans:"Didot","Bodoni MT","Playfair Display",Georgia,serif;
  --mono:Consolas,Menlo,"Songti SC",monospace;
}
html[lang^="zh"]{ --serif:"Songti SC","STSong","SimSun","Playfair Display",Georgia,serif; --sans:var(--serif); }
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 var(--sans)}
.wrap{max-width:840px;margin:0 auto;padding:34px 20px 70px}

header{display:flex;justify-content:space-between;align-items:center;gap:14px}
.brand{display:flex;align-items:center;gap:16px}
.brand img{width:64px;height:64px}
h1{font:500 27px/1.15 var(--serif);margin:0;letter-spacing:.5px}
.motto{color:var(--gold);font-size:12.5px;letter-spacing:1.4px;text-transform:uppercase;margin-top:5px}
.head-r{display:flex;align-items:center;gap:12px}
.head-r img{width:40px;height:26px;border:1px solid var(--line)}
.langs{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--card)}
.langs button{border:0;background:transparent;color:var(--muted);padding:6px 13px;
  font:500 12.5px var(--sans);cursor:pointer;letter-spacing:.5px}
.langs button.on{background:var(--bleu);color:#F7F2E2}

.tricolore{display:flex;height:5px;border-radius:3px;overflow:hidden;margin:20px 0 22px}
.tricolore span{flex:1}
.tricolore .b{background:var(--bleu)} .tricolore .w{background:#F7F2E2;border-top:1px solid var(--line);border-bottom:1px solid var(--line)} .tricolore .r{background:var(--rouge)}

.flow{display:flex;flex-wrap:wrap;gap:7px;align-items:center;color:var(--muted);font-size:12.5px;margin:0 0 20px}
.flow .pill{border:1px solid var(--line);border-radius:999px;padding:3px 12px;background:var(--card)}
.flow .arr{color:var(--gold)}

.card{background:var(--card);border:1px solid var(--line);border-radius:12px;
  box-shadow:0 4px 24px rgba(34,31,26,.05);padding:22px 24px 24px;margin-bottom:18px}
.eyebrow{color:var(--gold);font-size:11.5px;font-weight:500;letter-spacing:1.6px;text-transform:uppercase;margin-bottom:4px}
.card h3{font:500 19px/1.3 var(--serif);margin:0 0 10px}
label{display:block;font-size:12.5px;color:var(--muted);letter-spacing:.4px;margin:14px 0 6px;text-transform:uppercase}
input,select,textarea{width:100%;padding:10px 12px;font:15px var(--serif);color:var(--ink);
  background:#FFFEF8;border:1px solid var(--line);border-radius:8px;outline:none}
input:focus,select:focus,textarea:focus{border-color:var(--bleu);box-shadow:0 0 0 3px var(--bleu-tint)}
textarea{height:200px;font:13px/1.55 var(--mono);resize:vertical}

button.primary{background:var(--bleu);color:#F7F2E2;border:0;border-radius:8px;
  padding:11px 24px;font:500 14px var(--sans);letter-spacing:.6px;cursor:pointer;margin-top:16px}
button.primary:hover{background:var(--bleu-h)}
button.primary:disabled{background:#9AA3BF;cursor:default}
button.ghost{background:transparent;border:1px solid var(--line);color:var(--ink);
  border-radius:8px;padding:10px 18px;font:15px var(--sans);cursor:pointer;margin-top:16px}
button.ghost:hover{border-color:var(--gold)}
button.rouge{background:var(--rouge);color:#F7F2E2;border:0;border-radius:8px;
  padding:10px 18px;font:500 13.5px var(--sans);letter-spacing:.5px;cursor:pointer;margin-top:16px}
button.rouge:hover{background:#8C1B26}

.bar{display:flex;justify-content:space-between;align-items:center}
.hello{font:500 16px var(--serif)}
.hello .bal{color:var(--muted);font-size:13.5px;margin-left:10px}
table{width:100%;border-collapse:collapse;font-size:13.5px;font-family:var(--serif)}
td,th{padding:9px 8px;border-bottom:1px solid var(--line-soft);text-align:left}
th{color:var(--gold);font-weight:500;font-size:11.5px;text-transform:uppercase;letter-spacing:1.2px}
.badge{display:inline-flex;align-items:center;gap:5px;border-radius:999px;padding:2.5px 11px;font-size:12px;letter-spacing:.3px}
.badge svg{display:block}
.badge.ok{background:var(--bleu-tint);color:var(--bleu)}
.badge.bad{background:var(--rouge-tint);color:var(--rouge)}
pre{background:#FFFEF8;border:1px solid var(--line);border-radius:10px;color:var(--ink);
  padding:16px;font:12.5px/1.6 var(--mono);overflow:auto;white-space:pre-wrap;margin:0}
.muted{color:var(--muted);font-size:13px}
.empty{color:var(--muted);font-size:13.5px;padding:10px 0;font-style:normal}
#authbox .row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
#authbox input{width:190px}
.authflex{display:flex;gap:20px;align-items:center;flex-wrap:wrap}
.medal{width:118px;height:118px;border-radius:50%;object-fit:cover;border:3px solid var(--gold);
  box-shadow:0 3px 14px rgba(34,31,26,.18);flex:none;background:#E8E8E4}
footer{color:var(--gold);font-size:11.5px;letter-spacing:1.2px;text-align:center;margin-top:34px;text-transform:uppercase}
#userbar,#authbox{display:none}
#taskbox{display:none}
</style></head><body><div class="wrap">

<header>
  <div class="brand">
    <img src="/brand/napoleon.svg" alt="WorkerGuild">
    <div>
      <h1>WorkerGuild <span style="font-weight:400">· 百工</span></h1>
      <div class="motto" data-i18n="motto"></div>
    </div>
  </div>
  <div class="head-r">
    <img src="/brand/flag.svg" alt="drapeau">
    <div class="langs">
      <button id="lg-zh" onclick="setLang('zh')">中文</button>
      <button id="lg-en" onclick="setLang('en')">EN</button>
      <button id="lg-fr" onclick="setLang('fr')">FR</button>
    </div>
  </div>
</header>

<div class="tricolore"><span class="b"></span><span class="w"></span><span class="r"></span></div>
<div class="flow" id="flowbar"></div>

<div class="card" id="userbar">
  <div class="bar">
    <div class="hello"><span id="who"></span><span class="bal" id="bal"></span></div>
    <button class="ghost" style="margin-top:0" onclick="logout()" data-i18n="logout"></button>
  </div>
</div>

<div class="card" id="authbox">
  <div class="eyebrow" data-i18n="e1"></div>
  <h3 data-i18n="authTitle"></h3>
  <div class="authflex">
    <img class="medal" id="medal" src="/brand/paintings/gallery-art-square.jpg" alt="WorkerGuild gallery art">
    <div style="flex:1;min-width:220px">
      <div class="row">
        <input id="u" data-i18n-ph="phUser">
        <input id="p" type="password" data-i18n-ph="phPass">
        <button class="ghost" style="margin-top:0" onclick="doAuth('login')" data-i18n="login"></button>
        <button class="rouge" style="margin-top:0" onclick="doAuth('register')" data-i18n="register"></button>
      </div>
      <div class="muted" style="margin-top:10px" data-i18n="authHint"></div>
    </div>
  </div>
</div>

<div id="taskbox">
  <div class="card">
    <div class="eyebrow" data-i18n="e2"></div>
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
    <button class="primary" id="goBtn" onclick="go()" data-i18n="submit"></button>
  </div>

  <div class="card">
    <div class="eyebrow" data-i18n="e3"></div>
    <h3 data-i18n="myTasks"></h3>
    <div id="history"></div>
  </div>

  <div class="card">
    <div class="eyebrow" data-i18n="e4"></div>
    <h3 data-i18n="result"></h3>
    <pre id="out"></pre>
  </div>
</div>

<div class="tricolore" style="margin-top:8px"><span class="b"></span><span class="w"></span><span class="r"></span></div>
<footer data-i18n="footer"></footer>
</div>

<script>
const I18N = {
  zh: {
    motto:"任务自由 · 工人平等 · 行会博爱",
    flow:["发布","托管","派单","确定性验收","结算 / 退款"],
    e1:"第一条", authTitle:"公民登记 · 登录或注册",
    phUser:"公民名（3-32 位）", phPass:"口令（≥6 位）",
    login:"登录", register:"登记入会 · 赠 100 币",
    authHint:"模拟期：登记即赠 100 工人币演示金；每位公民独立钱包，账目互不可见。",
    logout:"退出",
    hello:"公民 ", balance:"余额",
    e2:"第二条", newTask:"发布任务",
    lbGoal:"任务目标", phGoal:"例如：帮我清理这份 Markdown",
    lbWorker:"指派工人", autoOpt:"auto · 依成功率与价格自动派单",
    lbContent:"任务内容（Markdown 文本）",
    submit:"托管并派单",
    e3:"第三条", myTasks:"我的任务",
    thTask:"任务", thWorker:"工人", thResult:"结果", thAmount:"金额",
    settled:"已结算", refunded:"已退款",
    empty:"尚无任务——发起第一件。",
    e4:"第四条", result:"执行结果",
    waiting:"等待提交…", running:"执行中…",
    failSubmit:"提交失败",
    verify:"验收", output:"产出", error:"错误",
    kTask:"任务", kWorker:"工人", kEscrow:"托管", kBal:"余额",
    stateSettled:"验收通过，已结算", stateRefunded:"未通过，已退款",
    footer:"任务自由 · 工人平等 · 行会博爱 —— 共和二百三十五年 · 模拟期原型",
  },
  en: {
    motto:"Liberty of tasks · Equality of workers · Fraternity of the guild",
    flow:["Submit","Escrow","Dispatch","Verify","Settle / Refund"],
    e1:"Article I", authTitle:"Citizen registry — sign in or enroll",
    phUser:"Citizen name (3-32 chars)", phPass:"Password (≥6)",
    login:"Sign in", register:"Enroll · +100 coins",
    authHint:"Simulation: enrollment grants 100 demo WorkerCoins; each citizen holds an isolated wallet.",
    logout:"Sign out",
    hello:"Citizen ", balance:"Balance",
    e2:"Article II", newTask:"New task",
    lbGoal:"Task goal", phGoal:"e.g. Clean up this Markdown",
    lbWorker:"Assign worker", autoOpt:"auto · dispatch by success rate & price",
    lbContent:"Task content (Markdown)",
    submit:"Escrow & dispatch",
    e3:"Article III", myTasks:"My tasks",
    thTask:"Task", thWorker:"Worker", thResult:"Result", thAmount:"Amount",
    settled:"Settled", refunded:"Refunded",
    empty:"No tasks yet — launch the first one.",
    e4:"Article IV", result:"Result",
    waiting:"Awaiting submission…", running:"Executing…",
    failSubmit:"Submission failed",
    verify:"Verification", output:"Output", error:"Error",
    kTask:"Task", kWorker:"Worker", kEscrow:"Escrowed", kBal:"Balance",
    stateSettled:"Verified — settled", stateRefunded:"Failed — refunded",
    footer:"Liberty of tasks · Equality of workers · Fraternity of the guild — Year CCXXXV · simulation prototype",
  },
  fr: {
    motto:"Liberté des tâches · Égalité des ouvriers · Fraternité de la guilde",
    flow:["Soumettre","Séquestrer","Déléguer","Vérifier","Régler / Rembourser"],
    e1:"Article premier", authTitle:"Registre des citoyens — connexion ou inscription",
    phUser:"Nom du citoyen (3-32)", phPass:"Mot de passe (≥6)",
    login:"Se connecter", register:"S'inscrire · +100 pièces",
    authHint:"Période de simulation : l'inscription offre 100 WorkerCoins de démonstration ; portefeuille isolé par citoyen.",
    logout:"Se déconnecter",
    hello:"Citoyen ", balance:"Solde",
    e2:"Article II", newTask:"Nouvelle tâche",
    lbGoal:"Objectif de la tâche", phGoal:"ex. Nettoyer ce Markdown",
    lbWorker:"Ouvrier assigné", autoOpt:"auto · dispatch au mérite (réussite & prix)",
    lbContent:"Contenu de la tâche (Markdown)",
    submit:"Séquestrer & déléguer",
    e3:"Article III", myTasks:"Mes tâches",
    thTask:"Tâche", thWorker:"Ouvrier", thResult:"Résultat", thAmount:"Montant",
    settled:"Réglée", refunded:"Remboursée",
    empty:"Aucune tâche — lancez la première !",
    e4:"Article IV", result:"Résultat",
    waiting:"En attente…", running:"Exécution…",
    failSubmit:"Échec de la soumission",
    verify:"Vérification", output:"Production", error:"Erreur",
    kTask:"Tâche", kWorker:"Ouvrier", kEscrow:"Séquestre", kBal:"Solde",
    stateSettled:"Vérifiée — réglée", stateRefunded:"Échouée — remboursée",
    footer:"Liberté des tâches · Égalité des ouvriers · Fraternité de la guilde — L'An CCXXXV · prototype de simulation",
  }
};
const OKICON='<svg width="11" height="11" viewBox="0 0 12 12"><path d="M2 6l3 3 5-7" stroke="currentColor" stroke-width="1.8" fill="none"/></svg>';
const NOICON='<svg width="10" height="10" viewBox="0 0 12 12"><path d="M2.5 2.5l7 7M9.5 2.5l-7 7" stroke="currentColor" stroke-width="1.8"/></svg>';

let LANG = localStorage.getItem('guild_lang');
if (!['zh','en','fr'].includes(LANG)) LANG = (navigator.language||'').startsWith('zh') ? 'zh' : (navigator.language||'').startsWith('fr') ? 'fr' : 'en';
const t = k => I18N[LANG][k];

function applyI18n(){
  document.documentElement.lang = LANG === 'zh' ? 'zh-CN' : LANG;
  ['zh','en','fr'].forEach(l => document.getElementById('lg-'+l).classList.toggle('on', l===LANG));
  document.querySelectorAll('[data-i18n]').forEach(el => el.textContent = t(el.dataset.i18n));
  document.querySelectorAll('[data-i18n-ph]').forEach(el => el.placeholder = t(el.dataset.i18nPh));
  document.getElementById('flowbar').innerHTML =
    t('flow').map(s => `<span class="pill">${s}</span>`).join('<span class="arr">→</span>');
}
function setLang(l){ LANG=l; localStorage.setItem('guild_lang', LANG); applyI18n(); loadMe(); document.getElementById('out').textContent = t('waiting'); }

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
        <td><span class="badge ${x.passed ? 'ok' : 'bad'}">${x.passed ? OKICON : NOICON} ${x.passed ? t('settled') : t('refunded')}</span></td>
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
  if(!r.ok){ out.textContent=(d.detail||t('failSubmit')); return; }
  out.innerHTML=(d.state==='SETTLED'?'<span class="badge ok">'+OKICON+' '+t('stateSettled')+'</span>'
      :'<span class="badge bad">'+NOICON+' '+t('stateRefunded')+'</span>')
    +`\\n${t('kTask')}: ${d.task_id}   ${t('kWorker')}: ${d.worker_id}   ${t('kEscrow')}: ${d.budget}   ${t('kBal')}: ${d.balance}`
    +`\\n${t('verify')}: `+JSON.stringify(d.verify,null,2)
    +(d.error?`\\n${t('error')}: ${d.error}`
      :`\\n${t('output')}:\\n`+(typeof d.output==='string'?d.output:JSON.stringify(d.output,null,2)));
  loadMe();
}
applyI18n(); loadMe();
document.getElementById('out').textContent = t('waiting');
// 馆藏轮换：登录徽章画每次访问随机展示
const GALLERY = ['/brand/paintings/gallery-art-square.jpg', '/brand/paintings/gallery-2-square.jpg'];
document.getElementById('medal').src = GALLERY[Math.floor(Math.random() * GALLERY.length)];
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE


from fastapi.staticfiles import StaticFiles  # noqa: E402

_brand_dir = Path(__file__).resolve().parent.parent / "brand"
app.mount("/brand", StaticFiles(directory=str(_brand_dir)), name="brand")
