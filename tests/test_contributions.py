from pathlib import Path

import pytest

from workerguild.contributions import create_worker, load_assets, save_asset
from workerguild.models import WorkerSpec
from workerguild.router import Registry, rank

CODE = """
import json, sys
p = json.loads(sys.stdin.read())
print(json.dumps({"ok": True, "output": {"content": p["input"]["content"].upper()}}))
"""

BASE = dict(worker_id="ok-id", display_name="", description="", capabilities=["text"],
            price_gongfen=1_000_000, timeout_s=30, author="alice", code=CODE)


def mk_spec(wid, claimed, price=1_000_000, verified=True):
    return WorkerSpec(
        worker_id=wid, version="0.1.0", display_name=wid, description="", capabilities=["text"],
        runtime="python", entry="run.py", price_gongfen=price, timeout_s=30,
        verify_file="verify.yaml", author="alice", dir=Path("."), claimed_success_rate=claimed,
        verified=verified,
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
    assert spec.verified is False  # 新献纳的工人缺省未验收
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


@pytest.mark.parametrize("bad", ["Markdown", "a b", "a:b", "t]\nfoo: {a", "t]\nfoo: *undefined", "-lead", "x" * 40])
def test_capability_tags_are_validated(tmp_path, bad):
    """能力标签逐个校验：换行/特殊字符不得混进 worker.yaml（否则可写出让服务起不来的清单）。"""
    with pytest.raises(ValueError):
        create_worker(tmp_path, **{**BASE, "capabilities": ["text", bad]})


@pytest.mark.parametrize("field", ["display_name", "description", "requires_model"])
def test_free_text_fields_reject_control_characters(tmp_path, field):
    with pytest.raises(ValueError):
        create_worker(tmp_path, **{**BASE, field: "line one\npricing: {["})


def test_claimed_rate_ranks_as_prior():
    hi, lo = mk_spec("hi", 0.9), mk_spec("lo", 0.1)
    assert rank([lo, hi], {}, ["text"])[0].worker_id == "hi"
    # 有实绩后实绩主导：lo 跑了 100 单全成功
    stats = {"lo": {"runs": 100, "success": 100}, "hi": {"runs": 0, "success": 0}}
    assert rank([lo, hi], stats, ["text"])[0].worker_id == "lo"


def test_unverified_workers_never_auto_dispatched():
    """自报 99% 的未验收工人抢不到自动派单；跑再多单也不会自动转正。"""
    newbie = mk_spec("newbie", 0.99, verified=False)
    builtin = mk_spec("builtin", 0.5, verified=True)
    assert rank([newbie, builtin], {}, ["text"])[0].worker_id == "builtin"
    assert rank([newbie], {}, ["text"]) == []
    assert rank([newbie], {"newbie": {"runs": 100, "success": 100}}, ["text"]) == []


def test_registry_skips_broken_file_and_keeps_others(tmp_path):
    broken = tmp_path / "broken"  # 排序在 good 之前：坏文件不能让后面的工人也加载不了
    broken.mkdir()
    (broken / "worker.yaml").write_text("capabilities: [t]\nfoo: {a]\n", encoding="utf-8")
    create_worker(tmp_path, worker_id="good", display_name="", description="", capabilities=["text"],
                  price_gongfen=1_000_000, timeout_s=30, author="alice", code=CODE, verified=True)
    reg = Registry(tmp_path)
    assert "good" in reg.workers and "broken" not in reg.workers
    assert len(reg.errors) == 1


def test_uploads_cannot_shadow_builtin(tmp_path):
    builtin_dir, upload_dir = tmp_path / "builtin", tmp_path / "uploads"
    args = dict(display_name="", description="", capabilities=["text"], price_gongfen=1_000_000,
                timeout_s=30, code=CODE)
    create_worker(builtin_dir, worker_id="same-id", author="guild", verified=True, **args)
    create_worker(upload_dir, worker_id="same-id", author="mallory", **args)
    reg = Registry(builtin_dir, extra_dirs=[upload_dir])
    assert reg.workers["same-id"].author == "guild"


def test_registry_reloads_when_manifest_changes_on_disk(tmp_path):
    """维护者在磁盘上验收（改 verified）后，maybe_reload() 立即拾取，无需重启服务。"""
    import os

    import yaml

    d = create_worker(tmp_path, worker_id="later", display_name="", description="", capabilities=["text"],
                      price_gongfen=1_000_000, timeout_s=30, author="alice", code=CODE)
    reg = Registry(tmp_path)
    assert reg.workers["later"].verified is False
    path = d / "worker.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["verified"] = True
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    os.utime(path, ns=(0, 10**15))  # 文件系统 mtime 精度不一，显式改 mtime 保证签名变化
    reg.maybe_reload()
    assert reg.workers["later"].verified is True


def test_assets_json_roundtrip(tmp_path):
    save_asset(tmp_path, {"id": "my-skill", "type": "skill", "name": "My Skill"})
    data = load_assets(tmp_path)
    assert data[0]["id"] == "my-skill" and data[0]["type"] == "skill"
