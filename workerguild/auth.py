"""用户与会话存储（原型级）。

- 用户：用户名 + PBKDF2 口令散列（stdlib，无额外依赖）；
- 会话：随机 token 存 SQLite，HttpOnly Cookie 携带，默认 7 天过期；
- 荣誉币绑定：网页钱包里的荣誉币只认维护者的显式绑定，不按用户名推断
  （否则任何人注册一个同名账户就能冒领显示）。

非生产级声明：无邮箱验证、无找回密码、无限流——P1 接正式身份服务（框架 §7 IDT）。
"""
import hashlib
import re
import secrets
import sqlite3
import threading
import time
from typing import List, Optional, Tuple

USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
RESERVED_USERNAMES = {"escrow", "platform", "mint"}  # 账本内部账户（见 ledger.py），不可注册
SESSION_TTL_S = 7 * 24 * 3600
PBKDF2_ITERS = 120_000

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  username TEXT PRIMARY KEY,
  pw_hash TEXT NOT NULL,
  salt TEXT NOT NULL,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  username TEXT NOT NULL,
  expires_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS honor_bindings (
  holder TEXT PRIMARY KEY,
  username TEXT NOT NULL
);
"""


def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERS).hex()


class UserStore:
    def __init__(self, path):
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    # ---- 用户 ---------------------------------------------------------------
    def register(self, username: str, password: str) -> None:
        if not USERNAME_RE.match(username or ""):
            raise ValueError("用户名需 3-32 位字母/数字/下划线/连字符")
        if username in RESERVED_USERNAMES:
            raise ValueError("该用户名为系统保留名")
        if len(password or "") < 6:
            raise ValueError("密码至少 6 位")
        salt = secrets.token_bytes(16)
        with self._lock:
            try:
                self.conn.execute(
                    "INSERT INTO users VALUES(?,?,?,?)",
                    (username, _hash(password, salt), salt.hex(), time.time()),
                )
                self.conn.commit()
            except sqlite3.IntegrityError:
                raise ValueError("用户名已被注册")

    def verify(self, username: str, password: str) -> bool:
        row = self.conn.execute("SELECT pw_hash, salt FROM users WHERE username=?", (username,)).fetchone()
        if not row:
            return False
        return secrets.compare_digest(row[0], _hash(password, bytes.fromhex(row[1])))

    # ---- 会话 ---------------------------------------------------------------
    def create_session(self, username: str) -> str:
        token = secrets.token_urlsafe(32)
        with self._lock:
            self.conn.execute(
                "INSERT INTO sessions VALUES(?,?,?)",
                (token, username, time.time() + SESSION_TTL_S),
            )
            self.conn.commit()
        return token

    def user_for_token(self, token: Optional[str]) -> Optional[str]:
        if not token:
            return None
        row = self.conn.execute("SELECT username, expires_at FROM sessions WHERE token=?", (token,)).fetchone()
        if not row or row[1] < time.time():
            return None
        return row[0]

    def drop_session(self, token: str) -> None:
        with self._lock:
            self.conn.execute("DELETE FROM sessions WHERE token=?", (token,))
            self.conn.commit()

    # ---- 荣誉币绑定（维护者操作：scripts/bind_honor.py） -------------------------
    def bind_honor(self, holder: str, username: str) -> None:
        """把荣誉账本里的一个 holder 绑定到一个已存在的平台账户。"""
        with self._lock:
            if not self.conn.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
                raise ValueError("平台账户不存在")
            try:
                self.conn.execute("INSERT INTO honor_bindings(holder, username) VALUES(?,?)", (holder, username))
                self.conn.commit()
            except sqlite3.IntegrityError:
                raise ValueError("该 holder 已有绑定")

    def honor_holders(self, username: str) -> List[str]:
        return [r[0] for r in self.conn.execute("SELECT holder FROM honor_bindings WHERE username=?", (username,))]

    def list_honor_bindings(self) -> List[Tuple[str, str]]:
        return self.conn.execute("SELECT holder, username FROM honor_bindings ORDER BY holder").fetchall()
