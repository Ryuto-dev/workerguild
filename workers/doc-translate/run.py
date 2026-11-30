import json
import os
import sys
import urllib.request


def translate(content: str, direction: str, glossary: dict):
    """调用 OpenAI 兼容接口；未配置 Key 时返回错误（演示退款路径）。"""
    key = os.environ.get("GUILD_LLM_API_KEY", "")
    base = os.environ.get("GUILD_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("GUILD_LLM_MODEL", "gpt-4o-mini")
    if not key:
        return None, "未配置 GUILD_LLM_API_KEY（这是可选的 LLM 工人；本次演示将走验收失败->退款流程）"

    target = "英文" if direction == "zh2en" else "中文"
    gloss_line = ""
    if glossary:
        gloss_line = "术语表（必须严格遵守）：" + "；".join(f"{k}={v}" for k, v in glossary.items())
    sysmsg = (
        f"你是专业文档翻译。把用户提供的 Markdown 文本翻译为{target}。"
        f"保留 Markdown 结构与换行，只输出译文，不要解释。{gloss_line}"
    )

    body = json.dumps(
        {"model": model, "messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": content}]}
    ).encode()
    req = urllib.request.Request(
        base + "/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=150) as r:
            data = json.loads(r.read().decode())
        return data["choices"][0]["message"]["content"].strip(), None
    except Exception as e:
        return None, f"调用 LLM 失败: {e}"


def main():
    payload = json.loads(sys.stdin.read())
    inp = payload["input"]
    opts = inp.get("options") or {}
    out, err = translate(inp["content"], opts.get("direction", "zh2en"), opts.get("glossary") or {})
    if err:
        print(json.dumps({"ok": False, "error": err}, ensure_ascii=False))
        return
    print(json.dumps({"ok": True, "output": {"content": out}, "metrics": {"direction": opts.get("direction", "zh2en")}}, ensure_ascii=False))


main()
