# ============================================================================
# Muallif / Kod egasi: @goldkarta (https://t.me/goldkarta)
# Manba: Ushbu loyiha kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# Author: @goldkarta — Written completely from scratch solely by @goldkarta.
# ============================================================================
"""Bot egasi (Owner) uchun /admin boshqaruv paneli: analitika, 2X Event, balans berish, promokod, rassilka."""
from __future__ import annotations

__author__ = "@goldkarta"
__source__ = "Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)"

import asyncio

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import OWNER_IDS
from db import db
from game.manager import manager
from utils.tg_safe import safe_edit, safe_send
from utils.ui import E, ibtn

router = Router(name="admin")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
def is_owner(user_id: int | None) -> bool:
    return bool(user_id and user_id in OWNER_IDS)


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
async def build_admin_panel() -> tuple[str, InlineKeyboardMarkup]:
    st = await db.stats_summary()
    ev2x = (await db.get_meta("event_2x", "0")) == "1"
    active = len(manager.active_games)
    text = (
        f"{E('crown')} <b>MAFIA BOT ADMIN PANELI</b>\n"
        f"<blockquote>"
        f"{E('user')} Foydalanuvchilar: <b>{st['users']:,}</b>\n"
        f"{E('groups')} Guruhlar: <b>{st['groups']:,}</b>\n"
        f"{E('dice')} O'tkazilgan o'yinlar: <b>{st['games']:,}</b>\n"
        f"{E('ok')} Hozir faol o'yinlar: <b>{active}</b>\n"
        f"{E('fire')} 2X Event Mode: <b>{'🟢 YOQILGAN' if ev2x else '⚪️ O‘chirilgan'}</b>"
        f"</blockquote>\n"
        "<b>Buyruqlar:</b>\n"
        "• <code>/grant USER_ID DOLLAR OLMOS</code>\n"
        "• <code>/newpromo KOD DOLLAR OLMOS LIMIT</code>\n"
        "• <code>/setgif night</code> yoki <code>/setgif day</code> (GIF ga reply qilib)\n"
        "• <code>/broadcast Xabar matni</code>"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                ibtn("🔄 Yangilash", callback_data="adm:refresh", style="primary"),
                ibtn(f"2X Event: {'ON' if ev2x else 'OFF'}", callback_data="adm:2x", style="success" if ev2x else "danger", icon="fire"),
            ]
        ]
    )
    return text, kb


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.message(Command("setgif"))
async def cmd_setgif(message: Message, command: CommandObject) -> None:
    """Owner istalgan GIF ga reply qilib /setgif night | /setgif day | /setgif reset orqali almashtira oladi."""
    if not message.from_user or not is_owner(message.from_user.id):
        return
    mode = (command.args or "").strip().lower()
    if mode == "reset":
        await db.set_meta("custom_night_gif", "")
        await db.set_meta("custom_day_gif", "")
        await message.reply("✅ Standart 5 ta Tun + 5 ta Kun GIF aylanishiga qaytarildi!")
        return
    if mode not in ("night", "day", "tun", "kun"):
        await message.reply("Foydalanish: GIF ga reply qilib <code>/setgif night</code>, <code>/setgif day</code> yoki <code>/setgif reset</code> yozing.", parse_mode="HTML")
        return
    rep = message.reply_to_message
    fid = None
    if rep:
        if rep.animation:
            fid = rep.animation.file_id
        elif rep.video:
            fid = rep.video.file_id
        elif rep.document:
            fid = rep.document.file_id
    if not fid:
        await message.reply("⚠️ Iltimos, avval GIF (animation) ga reply qilib yuboring!")
        return
    key = "custom_night_gif" if mode in ("night", "tun") else "custom_day_gif"
    await db.set_meta(key, fid)
    await message.reply(f"✅ <b>{'🌃 Tun' if 'night' in key else '☀️ Kun'}</b> GIF'i muvaffaqiyatli saqlandi!", parse_mode="HTML")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.message(Command("admin"))
async def cmd_admin(message: Message, bot: Bot) -> None:
    if not message.from_user or not is_owner(message.from_user.id):
        return
    text, kb = await build_admin_panel()
    await safe_send(bot, message.chat.id, text, reply_markup=kb)


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.callback_query(F.data.startswith("adm:"))
async def cb_admin(cq: CallbackQuery, bot: Bot) -> None:
    if not is_owner(cq.from_user.id):
        await cq.answer("Ruxsat yo'q", show_alert=True)
        return
    act = (cq.data or "").split(":")[1]
    if act == "2x":
        cur = (await db.get_meta("event_2x", "0")) == "1"
        await db.set_meta("event_2x", "0" if cur else "1")
    text, kb = await build_admin_panel()
    if cq.message:
        await safe_edit(bot, cq.message.chat.id, cq.message.message_id, text, reply_markup=kb)
    await cq.answer("Yangilandi ✅")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.message(Command("grant"))
async def cmd_grant(message: Message, command: CommandObject) -> None:
    if not message.from_user or not is_owner(message.from_user.id):
        return
    parts = (command.args or "").split()
    if len(parts) < 3:
        await message.reply("Foydalanish: <code>/grant USER_ID DOLLAR OLMOS</code>", parse_mode="HTML")
        return
    try:
        uid, dol, dia = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        await message.reply("❌ Raqamlar noto'g'ri.")
        return
    await db.add_balance(uid, dollars=dol, diamonds=dia)
    await message.reply(f"✅ <code>{uid}</code> ga <b>+{dol} 💵</b> va <b>+{dia} 💎</b> berildi.", parse_mode="HTML")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.message(Command("newpromo"))
async def cmd_newpromo(message: Message, command: CommandObject) -> None:
    if not message.from_user or not is_owner(message.from_user.id):
        return
    parts = (command.args or "").split()
    if len(parts) < 4:
        await message.reply("Foydalanish: <code>/newpromo KOD DOLLAR OLMOS LIMIT</code>", parse_mode="HTML")
        return
    try:
        code, dol, dia, lim = parts[0].upper(), int(parts[1]), int(parts[2]), int(parts[3])
    except ValueError:
        await message.reply("❌ Parametrlar noto'g'ri.")
        return
    await db.create_promo(code, dol, dia, lim)
    await message.reply(f"✅ Promokod yaratildi: <code>{code}</code> (+{dol} 💵, +{dia} 💎, limit: {lim})", parse_mode="HTML")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, command: CommandObject, bot: Bot) -> None:
    if not message.from_user or not is_owner(message.from_user.id):
        return
    text = (command.args or "").strip()
    if not text:
        await message.reply("Foydalanish: <code>/broadcast Xabar matni</code>", parse_mode="HTML")
        return
    uids = await db.all_user_ids()
    status_msg = await message.reply(f"📣 Rassilka boshlandi ({len(uids)} kishi)...")
    ok_cnt = 0
    for uid in uids:
        m = await safe_send(bot, uid, text)
        if m:
            ok_cnt += 1
        await asyncio.sleep(0.05)
    await status_msg.edit_text(f"✅ Rassilka tugadi: <b>{ok_cnt}/{len(uids)}</b> kishiga yetkazildi.", parse_mode="HTML")

# ============================================================================
# © @goldkarta — Ushbu modul kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# ============================================================================
