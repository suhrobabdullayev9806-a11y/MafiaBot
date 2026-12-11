# ============================================================================
# Muallif / Kod egasi: @goldkarta (https://t.me/goldkarta)
# Manba: Ushbu loyiha kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# Author: @goldkarta — Written completely from scratch solely by @goldkarta.
# ============================================================================
"""Max-Premium O'zbek Mafia Bot — Asosiy kirish nuqtasi."""
from __future__ import annotations

__author__ = "@goldkarta"
__source__ = "Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)"

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeAllGroupChats, BotCommandScopeAllPrivateChats

from config import BOT_TOKEN
from db import db
from game.manager import manager
from handlers import (
    admin_router,
    callbacks_router,
    group_router,
    private_router,
    settings_router,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("mafiabot")


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
async def setup_bot_commands(bot: Bot) -> None:
    private_cmds = [
        BotCommand(command="start", description="🎭 Botni boshlash"),
        BotCommand(command="profile", description="👤 Shaxsiy kabinet va ON/OFF himoyalar"),
        BotCommand(command="dokon", description="🛒 Buff va himoyalar do'koni"),
        BotCommand(command="roles", description="🎭 Barcha 27 ta rol tavsifi"),
        BotCommand(command="daily", description="🎁 Kunlik bepul bonus"),
        BotCommand(command="pro", description="👑 PRO obuna darajalari"),
        BotCommand(command="name", description="🏷 PRO maxsus nik o'rnatish"),
        BotCommand(command="promo", description="🎟 Promokod kiritish"),
        BotCommand(command="leave", description="🚪 O'yindan chiqish"),
        BotCommand(command="help", description="📘 Yordam va qoidalar"),
    ]
    group_cmds = [
        BotCommand(command="game", description="🎲 Yangi Mafia o'yinini boshlash"),
        BotCommand(command="go", description="⚡ O'yinni darhol boshlash"),
        BotCommand(command="extend", description="⏳ Ro'yxat vaqtini +30s cho'zish"),
        BotCommand(command="next", description="🔔 Keyingi o'yinga yozilish"),
        BotCommand(command="call", description="📣 Guruh a'zolarini o'yinga chaqirish"),
        BotCommand(command="settings", description="⚙️ Guruh sozlamalari (Admin)"),
        BotCommand(command="top", description="🏆 Eng kuchli o'yinchilar"),
        BotCommand(command="top_groups", description="🏆 Top guruhlar reytingi"),
        BotCommand(command="give", description="🎁 Guruhga 💎 olmos ulashish"),
        BotCommand(command="donate", description="💎 Guruh reytingiga olmos yuborish"),
        BotCommand(command="couple", description="💍 Juft (Para) bo'lish"),
        BotCommand(command="leave", description="🚪 O'yindan chiqish"),
        BotCommand(command="stop", description="🛑 O'yinni to'xtatish (Admin)"),
    ]
    await bot.set_my_commands(private_cmds, scope=BotCommandScopeAllPrivateChats())
    await bot.set_my_commands(group_cmds, scope=BotCommandScopeAllGroupChats())


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
async def main() -> None:
    if not BOT_TOKEN:
        log.error("BOT_TOKEN topilmadi! .env faylini tekshiring.")
        sys.exit(1)

    await db.connect()
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    me = await bot.get_me()
    manager.set_bot_username(me.username or "")
    await setup_bot_commands(bot)
    log.info("Bot ishga tushdi: @%s (id=%s) | Muallif: @goldkarta (0 dan yolg'iz o'zi yozgan)", me.username, me.id)

    dp = Dispatcher()
    # Routerlar tartibi muhim: callbacks va settings/admin/private oldin, group_chat_guard eng oxirida!
    dp.include_router(callbacks_router)
    dp.include_router(admin_router)
    dp.include_router(settings_router)
    dp.include_router(private_router)
    dp.include_router(group_router)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

# ============================================================================
# © @goldkarta — Ushbu modul kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# ============================================================================
