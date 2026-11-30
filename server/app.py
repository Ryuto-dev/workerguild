"""多用户 Web 表单（原型级认证 + 同步执行；正式身份服务与异步队列为 P1）。

启动：uvicorn server.app:app --reload  ->  http://127.0.0.1:8000
- 注册即送 100 工人币（模拟期欢迎金，mint 记账可审计）
- 每个用户独立钱包与任务史；发布任务必须登录
- 认证为原型级：PBKDF2 口令 + HttpOnly Cookie 会话（7 天），无邮箱验证/找回密码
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

app = FastAPI(title="WorkerGuild · 百工", version="0.3.0")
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
        raise HTTPException(status_code=401, detail="请先登录 / 注册")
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
        raise HTTPException(status_code=400, detail=str(e))
    market.ledger.fund(body.username, units.coins_to_gongfen(WELCOME_BONUS_COINS))
    token = users.create_session(body.username)
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", max_age=7 * 24 * 3600)
    return {"username": body.username, "welcome_bonus": units.fmt(units.coins_to_gongfen(WELCOME_BONUS_COINS))}


@app.post("/api/auth/login")
def login(body: AuthIn, response: Response):
    if not users.verify(body.username, body.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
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
        raise HTTPException(status_code=401, detail="请先登录 / 注册")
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
 body{font-family:system-ui,"Microsoft YaHei",sans-serif;max-width:880px;margin:32px auto;padding:0 16px;background:#faf9f6;color:#222}
 h1{font-size:22px} .sub{color:#777;font-size:13px;margin-bottom:16px}
 label{font-size:13px;color:#555;display:block;margin:14px 0 4px}
 textarea,select,input{width:100%;box-sizing:border-box;font-size:14px;padding:8px;border:1px solid #ccc;border-radius:6px}
 textarea{height:190px;font-family:Consolas,monospace}
 button{margin-top:12px;background:#b45309;color:#fff;border:0;border-radius:6px;padding:9px 20px;font-size:14px;cursor:pointer}
 button.ghost{background:#eee;color:#555;padding:6px 14px;font-size:13px}
 button:disabled{background:#ccc}
 .bar{display:flex;justify-content:space-between;align-items:center;background:#fff;border:1px solid #eee;border-radius:8px;padding:10px 14px;margin-bottom:14px;font-size:14px}
 pre{background:#1e1e1e;color:#d4d4d4;padding:14px;border-radius:8px;font-size:12.5px;overflow:auto;white-space:pre-wrap}
 .ok{color:#15803d;font-weight:600}.bad{color:#b91c1c;font-weight:600}
 table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}
 td,th{padding:6px 8px;border-bottom:1px solid #eee;text-align:left}
 #auth{display:flex;gap:10px;flex-wrap:wrap} #auth input{width:140px}
 #taskbox,#authbox,#userbar{display:none}
</style></head><body>
<h1>WorkerGuild · 百工 <span style="font-size:13px;color:#999">多用户原型</span></h1>
<div class="sub">发布任务 → 平台托管 → 派给工人 → 确定性验收 → 通过结算 / 不通过退款。注册即送 100 工人币（模拟期）。</div>

<div class="bar" id="userbar"><span id="who"></span><span><button class="ghost" onclick="logout()">退出</button></span></div>
<div class="bar" id="authbox">
  <form id="auth" onsubmit="return false">
    <input id="u" placeholder="用户名（3-32 位）"><input id="p" type="password" placeholder="密码（≥6 位）">
    <button onclick="doAuth('login')">登录</button>
    <button class="ghost" onclick="doAuth('register')">注册（送 100 币）</button>
  </form>
</div>

<div id="taskbox">
<label>任务目标</label><input id="goal" placeholder="例如：帮我清理这份 Markdown">
<label>指派工人（auto = 按成功率与价格自动派单）</label><select id="worker"><option value="auto">auto（自动派单）</option></select>
<label>任务内容（Markdown 文本）</label><textarea id="content"># 标题  
##  小节
这里行尾有两个空格   
* 星号列表
+ 加号列表
</textarea>
<button onclick="go()">托管并派单</button>
<h3 style="font-size:15px">我的任务</h3>
<table id="history"></table>
<pre id="out">等待提交…</pre>
</div>
<script>
async function loadMe(){
  const d=await (await fetch('/api/me')).json();
  const logged=!!d.username;
  document.getElementById('userbar').style.display=logged?'flex':'none';
  document.getElementById('authbox').style.display=logged?'none':'flex';
  document.getElementById('taskbox').style.display=logged?'block':'none';
  if(logged){
    document.getElementById('who').innerHTML='<b>'+d.username+'</b> · 余额 <b>'+d.balance+'</b>';
    const h=document.getElementById('history');
    h.innerHTML='<tr><th>任务</th><th>工人</th><th>结果</th><th>金额</th></tr>'+
      d.tasks.map(t=>'<tr><td>'+t.task_id+'</td><td>'+t.worker_id+'</td><td class="'+(t.passed?'ok':'bad')+'">'+(t.passed?'✅ 已结算':'❌ 已退款')+'</td><td>'+t.budget+'</td></tr>').join('');
  }
}
async function doAuth(kind){
  const r=await fetch('/api/auth/'+kind,{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({username:u.value,password:p.value})});
  const d=await r.json(); if(!r.ok){alert(d.detail||'失败');return;} loadMe();
}
async function logout(){await fetch('/api/auth/logout',{method:'POST'});loadMe();}
fetch('/api/workers').then(r=>r.json()).then(ws=>ws.forEach(w=>{
  const o=document.createElement('option');o.value=w.worker_id;
  o.textContent=`${w.display_name}（${w.price}）`;document.getElementById('worker').appendChild(o);
}));
async function go(){
  const out=document.getElementById('out');const b=document.querySelector('#taskbox button');b.disabled=true;out.textContent='执行中…';
  const r=await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({goal:document.getElementById('goal').value,content:document.getElementById('content').value,worker_id:document.getElementById('worker').value})});
  const d=await r.json();b.disabled=false;
  if(!r.ok){out.textContent='❌ '+(d.detail||'提交失败');return;}
  out.innerHTML=(d.state==='SETTLED'?'<span class="ok">✅ 验收通过，已结算</span>':'<span class="bad">❌ 未通过，已退款</span>')
    +'\\n任务: '+(d.task_id||'')+'  工人: '+(d.worker_id||'')+'  托管: '+(d.budget||'')+'  余额: '+(d.balance||'')
    +'\\n验收: '+JSON.stringify(d.verify,null,2)
    +(d.error?'\\n错误: '+d.error:'\\n产出:\\n'+(typeof d.output==='string'?d.output:JSON.stringify(d.output,null,2)));
  loadMe();
}
loadMe();
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE
