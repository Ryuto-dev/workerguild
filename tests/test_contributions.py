from pathlib import Path

from workerguild.contributions import create_worker, load_assets, save_asset
from workerguild.models import WorkerSpec
from workerguild.router import rank

CODE = """
import json, sys
p = json.loads(sys.stdin.read())
print(json.dumps({"ok": True, "output": {"content": p["input"]["content"].upper()}}))
"""


def mk_spec(wid, claimed, price=1_000_000):
    return WorkerSpec(
        worker_id=wid, version="0.1.0", display_name=wid, description="", capabilities=["text"],
        runtime="python", entry="run.py", price_gongfen=price, timeout_s=30,
        verify_file="verify.yaml", author="alice", dir=Path("."), claimed_success_rate=claimed,
    )


def test_create_worker_manifest(tmp_path):
    d = create_worker(
        tmp_path, worker_id="shouter", display_name="Shouter", description="upper-cases text",
        capabilities=["text", "formatting"], price_gongfen=1_000_000, timeout_s=30,
        author="alice", requires_model="", claimed_success_rate=0.9, code=CODE,
    )
    spec = WorkerSpec.from_yaml(d / "worker.yaml")
    assert spec.claimed_success_rate == 0.9
    assert spec.price_gongfen == 1_000_000
    assert spec.author == "alice"
    assert (d / "run.py").read_text(encoding="utf-8") == CODE
    assert "output_nonempty" in (d / "verify.yaml").read_text(encoding="utf-8")


def test_create_worker_validations(tmp_path):
    base = dict(worker_id="ok-id", display_name="", description="", capabilities=["t"],
                price_gongfen=1_000_000, timeout_s=30, author="a", code=CODE)
    try:
        create_worker(tmp_path, **{**base, "worker_id": "Bad ID"}); assert False
    except ValueError:
        pass
    try:
        create_worker(tmp_path, **{**base, "code": "   "}); assert False
    except ValueError:
        pass
    try:
        create_worker(tmp_path, **{**base, "claimed_success_rate": 1.5}); assert False
    except ValueError:
        pass
    create_worker(tmp_path, **base)
    try:  # 重复 ID
        create_worker(tmp_path, **base); assert False
    except ValueError:
        pass


def test_claimed_rate_ranks_as_prior():
    hi, lo = mk_spec("hi", 0.9), mk_spec("lo", 0.1)
    assert rank([lo, hi], {}, ["text"])[0].worker_id == "hi"
    # 有实绩后实绩主导：lo 跑了 100 单全成功
    stats = {"lo": {"runs": 100, "success": 100}, "hi": {"runs": 0, "success": 0}}
    assert rank([lo, hi], stats, ["text"])[0].worker_id == "lo"


def test_assets_json_roundtrip(tmp_path):
    save_asset(tmp_path, {"id": "my-skill", "type": "skill", "name": "My Skill"})
    data = load_assets(tmp_path)
    assert data[0]["id"] == "my-skill" and data[0]["type"] == "skill"
