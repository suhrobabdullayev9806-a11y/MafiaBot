# ============================================================================
# Muallif / Kod egasi: @goldkarta (https://t.me/goldkarta)
# Manba: Ushbu loyiha kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# Author: @goldkarta — Written completely from scratch solely by @goldkarta.
# ============================================================================
"""Telegram handler routerlari."""
from .admin import router as admin_router
from .callbacks import router as callbacks_router
from .group import router as group_router
from .private import router as private_router
from .settings import router as settings_router

__all__ = [
    "private_router",
    "group_router",
    "callbacks_router",
    "settings_router",
    "admin_router",
]

__author__ = "@goldkarta"
__source__ = "Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)"

# ============================================================================
# © @goldkarta — Ushbu modul kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# ============================================================================
