# ============================================================================
# Muallif / Kod egasi: @goldkarta (https://t.me/goldkarta)
# Manba: Ushbu loyiha kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# Author: @goldkarta — Written completely from scratch solely by @goldkarta.
# ============================================================================
"""Asinxron SQLite (WAL) ma'lumotlar bazasi qatlami."""
from __future__ import annotations

__author__ = "@goldkarta"
__source__ = "Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)"

import asyncio
import json
import time
from typing import Any

import aiosqlite

from config import DATA_DIR, DB_PATH, DEFAULT_GROUP_SETTINGS, PRO_TIERS, SHOP_ITEMS


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
class Database:
    def __init__(self, path=DB_PATH):
        self.path = path
        self._conn: aiosqlite.Connection | None = None
        self._lock = asyncio.Lock()
        self._touch_cache: dict[tuple[int, int], float] = {}

    async def connect(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute("PRAGMA synchronous=NORMAL;")
        await self._conn.execute("PRAGMA busy_timeout=5000;")
        await self._create_tables()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        assert self._conn is not None, "Database ulanmagan"
        return self._conn

    async def _create_tables(self) -> None:
        await self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT DEFAULT '',
                full_name TEXT DEFAULT '',
                pro_name TEXT DEFAULT '',
                pro_tier INTEGER DEFAULT 0,
                pro_until INTEGER DEFAULT 0,
                dollars INTEGER DEFAULT 0,
                diamonds INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                games INTEGER DEFAULT 0,
                daily_last INTEGER DEFAULT 0,
                leave_ban_until INTEGER DEFAULT 0,
                next_role TEXT DEFAULT '',
                created_at INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS inventory (
                user_id INTEGER NOT NULL,
                item_key TEXT NOT NULL,
                qty INTEGER DEFAULT 0,
                enabled INTEGER DEFAULT 1,
                PRIMARY KEY (user_id, item_key)
            );

            CREATE TABLE IF NOT EXISTS groups (
                chat_id INTEGER PRIMARY KEY,
                title TEXT DEFAULT '',
                username TEXT DEFAULT '',
                settings_json TEXT DEFAULT '{}',
                diamonds_donated INTEGER DEFAULT 0,
                games_played INTEGER DEFAULT 0,
                created_at INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS group_members (
                chat_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT DEFAULT '',
                full_name TEXT DEFAULT '',
                last_seen INTEGER DEFAULT 0,
                PRIMARY KEY (chat_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS couples (
                user1_id INTEGER PRIMARY KEY,
                user2_id INTEGER UNIQUE NOT NULL,
                created_at INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS giveaways (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                creator_id INTEGER NOT NULL,
                creator_name TEXT DEFAULT '',
                total_gems INTEGER NOT NULL,
                remaining_gems INTEGER NOT NULL,
                claimed_json TEXT DEFAULT '[]',
                created_at INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS promo_codes (
                code TEXT PRIMARY KEY,
                dollars INTEGER DEFAULT 0,
                diamonds INTEGER DEFAULT 0,
                max_uses INTEGER DEFAULT 50,
                used_json TEXT DEFAULT '[]',
                created_at INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS meta (
                k TEXT PRIMARY KEY,
                v TEXT DEFAULT ''
            );
            """
        )
        await self.conn.commit()

    # ── Meta / Cache ──────────────────────────────────────────────────────────
    async def get_meta(self, key: str, default: str = "") -> str:
        cur = await self.conn.execute("SELECT v FROM meta WHERE k = ?", (key,))
        row = await cur.fetchone()
        return row["v"] if row else default

    async def set_meta(self, key: str, value: str) -> None:
        await self.conn.execute(
            "INSERT INTO meta (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v",
            (key, str(value)),
        )
        await self.conn.commit()

    # ── Users ─────────────────────────────────────────────────────────────────
    async def ensure_user(self, user_id: int, full_name: str = "", username: str = "") -> dict[str, Any]:
        now = int(time.time())
        clean_name = (full_name or f"User {user_id}").strip()[:64]
        clean_un = (username or "").strip().lstrip("@")[:64]
        await self.conn.execute(
            """
            INSERT INTO users (user_id, username, full_name, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username = CASE WHEN excluded.username != '' THEN excluded.username ELSE users.username END,
                full_name = CASE WHEN excluded.full_name != '' THEN excluded.full_name ELSE users.full_name END
            """,
            (user_id, clean_un, clean_name, now),
        )
        await self.conn.commit()
        return await self.get_user(user_id)

    async def get_user(self, user_id: int) -> dict[str, Any]:
        cur = await self.conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        if not row:
            return await self.ensure_user(user_id)
        d = dict(row)
        # PRO muddati tugagan bo'lsa 0 qilib ko'rsatamiz
        if d["pro_tier"] > 0 and d["pro_until"] < int(time.time()):
            d["pro_tier"] = 0
        return d

    async def get_display_name(self, user_id: int, fallback: str = "") -> str:
        u = await self.get_user(user_id)
        base = u["pro_name"] if (u["pro_tier"] > 0 and u["pro_name"]) else (u["full_name"] or fallback or str(user_id))
        if u["pro_tier"] > 0:
            badge = PRO_TIERS.get(u["pro_tier"], {}).get("badge", "⭐")
            return f"{badge} {base} {badge}"
        return base

    async def add_balance(self, user_id: int, dollars: int = 0, diamonds: int = 0) -> None:
        await self.ensure_user(user_id)
        await self.conn.execute(
            "UPDATE users SET dollars = MAX(0, dollars + ?), diamonds = MAX(0, diamonds + ?) WHERE user_id = ?",
            (dollars, diamonds, user_id),
        )
        await self.conn.commit()

    async def deduct_balance(self, user_id: int, dollars: int = 0, diamonds: int = 0) -> bool:
        """Atomar tarzda balansdan yechadi (double-click poygasini oldini oladi)."""
        if dollars < 0 or diamonds < 0:
            return False
        async with self._lock:
            cur = await self.conn.execute(
                """
                UPDATE users
                SET dollars = dollars - ?, diamonds = diamonds - ?
                WHERE user_id = ? AND dollars >= ? AND diamonds >= ?
                """,
                (dollars, diamonds, user_id, dollars, diamonds),
            )
            await self.conn.commit()
            return cur.rowcount > 0

    async def record_game_result(self, user_id: int, won: bool, reward_dollars: int) -> None:
        await self.ensure_user(user_id)
        await self.conn.execute(
            "UPDATE users SET games = games + 1, wins = wins + ?, dollars = dollars + ? WHERE user_id = ?",
            (1 if won else 0, max(0, reward_dollars), user_id),
        )
        await self.conn.commit()

    async def reset_stats(self, user_id: int) -> None:
        await self.conn.execute("UPDATE users SET wins = 0, games = 0 WHERE user_id = ?", (user_id,))
        await self.conn.commit()

    async def set_leave_ban(self, user_id: int, minutes: int) -> None:
        if minutes <= 0:
            return
        until = int(time.time()) + minutes * 60
        await self.conn.execute("UPDATE users SET leave_ban_until = ? WHERE user_id = ?", (until, user_id))
        await self.conn.commit()

    async def set_pro(self, user_id: int, tier: int, days: int) -> None:
        now = int(time.time())
        u = await self.get_user(user_id)
        cur_until = int(u.get("pro_until") or 0)
        cur_tier = int(u.get("pro_tier") or 0) if cur_until > now else 0
        final_tier = max(cur_tier, tier)
        base = max(now, cur_until)
        until = base + days * 86400
        await self.conn.execute(
            "UPDATE users SET pro_tier = ?, pro_until = ? WHERE user_id = ?",
            (final_tier, until, user_id),
        )
        await self.conn.commit()

    async def set_pro_name(self, user_id: int, pro_name: str) -> None:
        await self.conn.execute("UPDATE users SET pro_name = ? WHERE user_id = ?", (pro_name[:32], user_id))
        await self.conn.commit()

    async def set_next_role(self, user_id: int, role_key: str) -> None:
        await self.conn.execute("UPDATE users SET next_role = ? WHERE user_id = ?", (role_key, user_id))
        await self.conn.commit()

    async def claim_daily(self, user_id: int, reward: int) -> tuple[bool, int]:
        async with self._lock:
            u = await self.get_user(user_id)
            now = int(time.time())
            wait = (u["daily_last"] + 86400) - now
            if wait > 0:
                return False, wait
            await self.conn.execute(
                "UPDATE users SET daily_last = ?, dollars = dollars + ? WHERE user_id = ?",
                (now, reward, user_id),
            )
            await self.conn.commit()
            return True, 0

    # ── Inventory & ON/OFF Toggles ────────────────────────────────────────────
    async def get_inventory(self, user_id: int) -> dict[str, dict[str, int]]:
        cur = await self.conn.execute(
            "SELECT item_key, qty, enabled FROM inventory WHERE user_id = ?", (user_id,)
        )
        rows = await cur.fetchall()
        inv: dict[str, dict[str, int]] = {}
        for k in SHOP_ITEMS:
            inv[k] = {"qty": 0, "enabled": 1}
        for r in rows:
            inv[r["item_key"]] = {"qty": int(r["qty"]), "enabled": int(r["enabled"])}
        return inv

    async def add_item(self, user_id: int, item_key: str, delta: int = 1) -> None:
        await self.conn.execute(
            """
            INSERT INTO inventory (user_id, item_key, qty, enabled)
            VALUES (?, ?, MAX(0, ?), 1)
            ON CONFLICT(user_id, item_key) DO UPDATE SET qty = MAX(0, inventory.qty + ?)
            """,
            (user_id, item_key, delta, delta),
        )
        await self.conn.commit()

    async def toggle_item(self, user_id: int, item_key: str) -> int:
        inv = await self.get_inventory(user_id)
        new_val = 0 if inv.get(item_key, {}).get("enabled", 1) else 1
        await self.conn.execute(
            """
            INSERT INTO inventory (user_id, item_key, qty, enabled)
            VALUES (?, ?, 0, ?)
            ON CONFLICT(user_id, item_key) DO UPDATE SET enabled = excluded.enabled
            """,
            (user_id, item_key, new_val),
        )
        await self.conn.commit()
        return new_val

    async def consume_active_item(self, user_id: int, item_key: str) -> bool:
        """Agar foydalanuvchida buyum >= 1 va ON bo'lsa, atomar 1 ta sarflaydi va True qaytaradi."""
        async with self._lock:
            cur = await self.conn.execute(
                "UPDATE inventory SET qty = qty - 1 WHERE user_id = ? AND item_key = ? AND qty > 0 AND enabled = 1",
                (user_id, item_key),
            )
            await self.conn.commit()
            return cur.rowcount > 0

    # ── Groups & Settings & Members (for /call) ───────────────────────────────
    async def ensure_group(self, chat_id: int, title: str = "", username: str = "") -> dict[str, Any]:
        now = int(time.time())
        await self.conn.execute(
            """
            INSERT INTO groups (chat_id, title, username, settings_json, created_at)
            VALUES (?, ?, ?, '{}', ?)
            ON CONFLICT(chat_id) DO UPDATE SET
                title = CASE WHEN excluded.title != '' THEN excluded.title ELSE groups.title END,
                username = CASE WHEN excluded.username != '' THEN excluded.username ELSE groups.username END
            """,
            (chat_id, (title or "")[:128], (username or "").lstrip("@")[:64], now),
        )
        await self.conn.commit()
        return await self.get_group(chat_id)

    async def get_group(self, chat_id: int) -> dict[str, Any]:
        cur = await self.conn.execute("SELECT * FROM groups WHERE chat_id = ?", (chat_id,))
        row = await cur.fetchone()
        if not row:
            return await self.ensure_group(chat_id)
        d = dict(row)
        raw_cfg = json.loads(d.get("settings_json") or "{}")
        merged = {**DEFAULT_GROUP_SETTINGS, **raw_cfg}
        d["settings"] = merged
        return d

    async def update_group_settings(self, chat_id: int, patch: dict[str, Any]) -> dict[str, Any]:
        g = await self.get_group(chat_id)
        cfg = {**g["settings"], **patch}
        await self.conn.execute(
            "UPDATE groups SET settings_json = ? WHERE chat_id = ?",
            (json.dumps(cfg, ensure_ascii=False), chat_id),
        )
        await self.conn.commit()
        return cfg

    async def inc_group_games(self, chat_id: int) -> None:
        await self.conn.execute("UPDATE groups SET games_played = games_played + 1 WHERE chat_id = ?", (chat_id,))
        await self.conn.commit()

    async def donate_group_diamonds(self, chat_id: int, amount: int) -> int:
        await self.ensure_group(chat_id)
        await self.conn.execute(
            "UPDATE groups SET diamonds_donated = diamonds_donated + ? WHERE chat_id = ?",
            (amount, chat_id),
        )
        await self.conn.commit()
        g = await self.get_group(chat_id)
        return int(g["diamonds_donated"])

    async def touch_group_member(self, chat_id: int, user_id: int, full_name: str, username: str = "") -> None:
        now_f = time.time()
        key = (chat_id, user_id)
        if now_f - self._touch_cache.get(key, 0.0) < 300.0:
            return
        if len(self._touch_cache) > 20_000:
            self._touch_cache.clear()
        self._touch_cache[key] = now_f
        await self.conn.execute(
            """
            INSERT INTO group_members (chat_id, user_id, username, full_name, last_seen)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name,
                last_seen = excluded.last_seen
            """,
            (chat_id, user_id, (username or "").lstrip("@"), (full_name or "")[:64], int(now_f)),
        )
        await self.conn.commit()

    async def get_recent_group_members(self, chat_id: int, limit: int = 25) -> list[dict[str, Any]]:
        cur = await self.conn.execute(
            "SELECT user_id, username, full_name FROM group_members WHERE chat_id = ? ORDER BY last_seen DESC LIMIT ?",
            (chat_id, limit),
        )
        return [dict(r) for r in await cur.fetchall()]

    # ── Couples (Para 💍) ────────────────────────────────────────────────────
    async def get_partner(self, user_id: int) -> int | None:
        cur = await self.conn.execute(
            "SELECT user1_id, user2_id FROM couples WHERE user1_id = ? OR user2_id = ?",
            (user_id, user_id),
        )
        row = await cur.fetchone()
        if not row:
            return None
        return row["user2_id"] if row["user1_id"] == user_id else row["user1_id"]

    async def set_couple(self, u1: int, u2: int) -> bool:
        if u1 == u2:
            return False
        if await self.get_partner(u1) or await self.get_partner(u2):
            return False
        a, b = (u1, u2) if u1 < u2 else (u2, u1)
        await self.conn.execute(
            "INSERT INTO couples (user1_id, user2_id, created_at) VALUES (?, ?, ?)",
            (a, b, int(time.time())),
        )
        await self.conn.commit()
        return True

    async def break_couple(self, user_id: int) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM couples WHERE user1_id = ? OR user2_id = ?", (user_id, user_id)
        )
        await self.conn.commit()
        return cur.rowcount > 0

    # ── Giveaways (💎 ulashish) ───────────────────────────────────────────────
    async def create_giveaway(self, chat_id: int, creator_id: int, creator_name: str, amount: int) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO giveaways (chat_id, creator_id, creator_name, total_gems, remaining_gems, claimed_json, created_at)
            VALUES (?, ?, ?, ?, ?, '[]', ?)
            """,
            (chat_id, creator_id, creator_name[:64], amount, amount, int(time.time())),
        )
        await self.conn.commit()
        return int(cur.lastrowid)

    async def claim_giveaway(self, giveaway_id: int, user_id: int, user_name: str) -> tuple[bool, str, dict | None]:
        async with self._lock:
            cur = await self.conn.execute("SELECT * FROM giveaways WHERE id = ?", (giveaway_id,))
            row = await cur.fetchone()
            if not row:
                return False, "Sovg'a topilmadi.", None
            g = dict(row)
            claimed: list[dict] = json.loads(g["claimed_json"] or "[]")
            if g["remaining_gems"] <= 0:
                return False, "Barcha olmoslar olib bo'lindi!", g
            if any(x["uid"] == user_id for x in claimed):
                return False, "Siz bu sovg'adan allaqachon olgansiz!", g
            if g["creator_id"] == user_id:
                return False, "O'zingiz ulashgan olmosni ololmaysiz :)", g
            claimed.append({"uid": user_id, "name": user_name[:32]})
            rem = g["remaining_gems"] - 1
            await self.conn.execute(
                "UPDATE giveaways SET remaining_gems = ?, claimed_json = ? WHERE id = ?",
                (rem, json.dumps(claimed, ensure_ascii=False), giveaway_id),
            )
            await self.conn.commit()
        await self.add_balance(user_id, diamonds=1)
        g["remaining_gems"] = rem
        g["claimed"] = claimed
        return True, "Siz 1 💎 olmos oldingiz!", g

    # ── Promo Codes ───────────────────────────────────────────────────────────
    async def create_promo(self, code: str, dollars: int, diamonds: int, max_uses: int = 100) -> None:
        await self.conn.execute(
            """
            INSERT INTO promo_codes (code, dollars, diamonds, max_uses, used_json, created_at)
            VALUES (?, ?, ?, ?, '[]', ?)
            ON CONFLICT(code) DO UPDATE SET dollars=excluded.dollars, diamonds=excluded.diamonds, max_uses=excluded.max_uses
            """,
            (code.upper(), dollars, diamonds, max_uses, int(time.time())),
        )
        await self.conn.commit()

    async def redeem_promo(self, code: str, user_id: int) -> tuple[bool, str]:
        async with self._lock:
            cur = await self.conn.execute("SELECT * FROM promo_codes WHERE code = ?", (code.upper(),))
            row = await cur.fetchone()
            if not row:
                return False, "❌ Bunday promokod topilmadi."
            used: list[int] = json.loads(row["used_json"] or "[]")
            if user_id in used:
                return False, "⚠️ Siz bu promokodni allaqachon ishlatgansiz."
            if len(used) >= row["max_uses"]:
                return False, "⚠️ Bu promokodning foydalanish limiti tugagan."
            used.append(user_id)
            await self.conn.execute(
                "UPDATE promo_codes SET used_json = ? WHERE code = ?",
                (json.dumps(used), code.upper()),
            )
            await self.conn.commit()
        await self.add_balance(user_id, dollars=row["dollars"], diamonds=row["diamonds"])
        return True, f"🎉 Promokod faollashtirildi!\n➕ +{row['dollars']} 💵 | +{row['diamonds']} 💎"

    # ── Leaderboards & Admin Analytics ────────────────────────────────────────
    async def top_players(self, limit: int = 15) -> list[dict[str, Any]]:
        cur = await self.conn.execute(
            "SELECT user_id, full_name, pro_name, pro_tier, pro_until, wins, games, dollars, diamonds FROM users ORDER BY wins DESC, dollars DESC LIMIT ?",
            (limit,),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def top_groups(self, limit: int = 15) -> list[dict[str, Any]]:
        cur = await self.conn.execute(
            "SELECT chat_id, title, username, diamonds_donated, games_played FROM groups ORDER BY diamonds_donated DESC, games_played DESC LIMIT ?",
            (limit,),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def stats_summary(self) -> dict[str, int]:
        u_cnt = (await (await self.conn.execute("SELECT COUNT(*) FROM users")).fetchone())[0]
        g_cnt = (await (await self.conn.execute("SELECT COUNT(*) FROM groups")).fetchone())[0]
        games = (await (await self.conn.execute("SELECT COALESCE(SUM(games_played),0) FROM groups")).fetchone())[0]
        return {"users": u_cnt, "groups": g_cnt, "games": games}

    async def all_user_ids(self) -> list[int]:
        cur = await self.conn.execute("SELECT user_id FROM users")
        return [r[0] for r in await cur.fetchall()]


db = Database()

# ============================================================================
# © @goldkarta — Ushbu modul kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# ============================================================================
