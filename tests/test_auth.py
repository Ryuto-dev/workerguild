from workerguild.auth import UserStore


def test_register_login_flow(tmp_path):
    u = UserStore(tmp_path / "users.sqlite")
    u.register("alice", "s3cret!")
    assert u.verify("alice", "s3cret!")
    assert not u.verify("alice", "wrong-password")
    assert not u.verify("ghost", "s3cret!")

    token = u.create_session("alice")
    assert u.user_for_token(token) == "alice"
    u.drop_session(token)
    assert u.user_for_token(token) is None


def test_register_validation(tmp_path):
    u = UserStore(tmp_path / "users.sqlite")
    for bad_name in ["a", "has space", "中文用户", "x" * 33]:
        try:
            u.register(bad_name, "longenough")
            assert False, f"应当拒绝用户名: {bad_name}"
        except ValueError:
            pass
    try:
        u.register("shortpw", "123")
        assert False, "应当拒绝过短密码"
    except ValueError:
        pass


def test_duplicate_username(tmp_path):
    u = UserStore(tmp_path / "users.sqlite")
    u.register("bob", "passwd12")
    try:
        u.register("bob", "other-passwd")
        assert False, "应当拒绝重复用户名"
    except ValueError:
        pass


def test_expired_or_fake_token(tmp_path):
    import time

    u = UserStore(tmp_path / "users.sqlite")
    u.register("carol", "passwd12")
    token = u.create_session("carol")
    # 手动把过期时间改成过去
    u.conn.execute("UPDATE sessions SET expires_at=? WHERE token=?", (time.time() - 1, token))
    u.conn.commit()
    assert u.user_for_token(token) is None
    assert u.user_for_token("not-a-real-token") is None
    assert u.user_for_token(None) is None


def test_passwords_are_salted_hashes(tmp_path):
    u = UserStore(tmp_path / "users.sqlite")
    u.register("dave", "passwd12")
    u.register("erin", "passwd12")  # 相同密码
    rows = u.conn.execute("SELECT pw_hash, salt FROM users WHERE username IN ('dave','erin')").fetchall()
    assert rows[0][0] != rows[1][0]  # 相同口令、不同盐 -> 不同散列
    assert "passwd12" not in rows[0][0]


def test_reserved_usernames_rejected(tmp_path):
    """账本内部账户名（escrow/platform/mint）不可注册，否则同名用户的钱包就是这些账户。"""
    u = UserStore(tmp_path / "users.sqlite")
    for name in ("platform", "escrow", "mint"):
        try:
            u.register(name, "passwd12")
            assert False, f"应当拒绝保留用户名: {name}"
        except ValueError:
            pass
    u.register("platform-worker", "passwd12")  # 仅精确匹配，前缀相同的名字不受影响


def test_honor_requires_explicit_binding(tmp_path):
    """荣誉币只认维护者的显式绑定：仅凭用户名与账本 holder 同名/同后缀不能冒领显示。"""
    u = UserStore(tmp_path / "users.sqlite")
    u.register("xiaofango", "passwd12")
    assert u.honor_holders("xiaofango") == []
    try:
        u.bind_honor("founder:xiaofango", "ghost-account")  # 账户不存在
        assert False, "不应绑定到不存在的账户"
    except ValueError:
        pass
    u.bind_honor("founder:xiaofango", "xiaofango")
    assert u.honor_holders("xiaofango") == ["founder:xiaofango"]
    u.register("impostor", "passwd12")
    assert u.honor_holders("impostor") == []
