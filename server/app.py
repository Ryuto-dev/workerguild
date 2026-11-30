"""Web 表单（v0 同步执行；异步队列 P1）。

启动：uvicorn server.app:app --reload  ->  http://127.0.0.1:8000
"""
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from workerguild import units
from workerguild.pipeline import Market

app = FastAPI(title="WorkerGuild · 百工", version="0.1.0")
market = Market()


class SubmitIn(BaseModel):
    goal: str = ""
    content: str
    worker_id: Optional[str] = None


def _ensure_buyer():
    if market.ledger.balance("buyer_demo") == 0:
        market.ledger.fund("buyer_demo", units.coins_to_gongfen(100))  # 模拟期：演示账户自动充值 100 工人币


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


@app.post("/api/tasks")
def submit(body: SubmitIn):
    _ensure_buyer()
    worker_id = body.worker_id if body.worker_id not in (None, "", "auto") else None
    task = market.submit(goal=body.goal or "(未填写)", content=body.content, worker_id=worker_id)
    return {
        "task_id": task.task_id,
        "state": task.state,
        "worker_id": task.worker_id,
        "budget": units.fmt(task.budget_gongfen),
        "verify": task.verify_report,
        "output": (task.result or {}).get("output"),
        "error": (task.result or {}).get("error"),
        "balance": units.fmt(market.ledger.balance("buyer_demo")),
    }


PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>WorkerGuild · 百工</title>
<style>
 body{font-family:system-ui,"Microsoft YaHei",sans-serif;max-width:880px;margin:32px auto;padding:0 16px;background:#faf9f6;color:#222}
 h1{font-size:22px} .sub{color:#777;font-size:13px;margin-bottom:20px}
 label{font-size:13px;color:#555;display:block;margin:14px 0 4px}
 textarea,select{width:100%;box-sizing:border-box;font-size:14px;padding:8px;border:1px solid #ccc;border-radius:6px}
 textarea{height:200px;font-family:Consolas,monospace}
 button{margin-top:16px;background:#b45309;color:#fff;border:0;border-radius:6px;padding:10px 22px;font-size:14px;cursor:pointer}
 button:disabled{background:#ccc}
 pre{background:#1e1e1e;color:#d4d4d4;padding:14px;border-radius:8px;font-size:12.5px;overflow:auto;white-space:pre-wrap}
 .ok{color:#15803d;font-weight:600}.bad{color:#b91c1c;font-weight:600}
</style></head><body>
<h1>WorkerGuild · 百工 <span style="font-size:13px;color:#999">v0 主线原型</span></h1>
<div class="sub">发布任务 → 平台托管 → 派给工人 → 确定性验收 → 通过结算 / 不通过退款。模拟期：演示账户自动充值 100 工人币。</div>
<label>任务目标</label><input id="goal" style="width:100%;padding:8px;border:1px solid #ccc;border-radius:6px" placeholder="例如：帮我清理这份 Markdown">
<label>指派工人（auto = 按成功率与价格自动派单）</label><select id="worker"><option value="auto">auto（自动派单）</option></select>
<label>任务内容（Markdown 文本）</label><textarea id="content"># 标题  
##  小节
这里有两個空格结尾的行   
* 星号列表
+ 加号列表
</textarea>
<button onclick="go()">托管并派单</button>
<pre id="out">等待提交…</pre>
<script>
fetch('/api/workers').then(r=>r.json()).then(ws=>ws.forEach(w=>{
  const o=document.createElement('option');o.value=w.worker_id;
  o.textContent=`${w.display_name}（${w.price} · ${w.description.slice(0,18)}…）`;document.getElementById('worker').appendChild(o);
}));
async function go(){
  const out=document.getElementById('out');const b=document.querySelector('button');b.disabled=true;out.textContent='执行中…';
  const r=await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({goal:document.getElementById('goal').value,content:document.getElementById('content').value,worker_id:document.getElementById('worker').value})});
  const d=await r.json();b.disabled=false;
  out.innerHTML=(d.state==='SETTLED'?'<span class="ok">✅ 验收通过，已结算</span>':'<span class="bad">❌ 未通过，已退款</span>')
    +'\\n任务: '+(d.task_id||'')+'  工人: '+(d.worker_id||'')+'  托管: '+(d.budget||'')+'  余额: '+(d.balance||'')
    +'\\n验收: '+JSON.stringify(d.verify,null,2)
    +(d.error?'\\n错误: '+d.error:'\\n产出:\\n'+(typeof d.output==='string'?d.output:JSON.stringify(d.output,null,2)));
}
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE
