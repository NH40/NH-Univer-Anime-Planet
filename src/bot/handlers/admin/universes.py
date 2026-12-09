"""/admin → «🌍 Вселенные»: включить/выключить вселенную для крутки.

Новая вселенная после `seed_cards.py` появляется выключенной (см. scripts/seed_cards.py) —
админ включает её, когда готов анонс. Рассылку о запуске здесь намеренно НЕ шлём (в отличие от
ивентов): анонс админ оформляет сам — рассылкой или постом.
"""
from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.constant.admin import CB_ADMIN_UNIVERSE_TOGGLE_PREFIX, CB_ADMIN_UNIVERSES
from bot.db.repositories.universe import card_counts, list_regular, set_active
from bot.keyboards.admin import universes_menu
from bot.texts.admin import (
    EVENT_ACTIVE_ICON,
    EVENT_INACTIVE_ICON,
    UNIVERSE_STATUS_LINE,
    UNIVERSE_TOGGLED_OFF,
    UNIVERSE_TOGGLED_ON,
    UNIVERSES_HEADER,
)
from bot.utils.safe_edit import safe_edit_text

router = Router(name="admin_universes")


async def _render(callback: CallbackQuery, session: AsyncSession) -> None:
    universes = await list_regular(session)
    counts = await card_counts(session)
    body = "".join(
        UNIVERSE_STATUS_LINE.format(icon=EVENT_ACTIVE_ICON if u.is_active else EVENT_INACTIVE_ICON, title=u.title,
                                    cards=counts.get(u.code, 0))
        for u in universes
    )
    await safe_edit_text(callback.message, UNIVERSES_HEADER + body,
                         reply_markup=universes_menu([(u.code, u.title, u.is_active) for u in universes]))


@router.callback_query(F.data == CB_ADMIN_UNIVERSES)
async def cb_universes_open(callback: CallbackQuery, session: AsyncSession) -> None:
    await callback.answer()
    await _render(callback, session)


@router.callback_query(F.data.startswith(CB_ADMIN_UNIVERSE_TOGGLE_PREFIX))
async def cb_universe_toggle(callback: CallbackQuery, session: AsyncSession) -> None:
    code = callback.data[len(CB_ADMIN_UNIVERSE_TOGGLE_PREFIX):]
    current = next((u for u in await list_regular(session) if u.code == code), None)
    if current is None:
        await callback.answer()
        return
    new_value = not current.is_active
    title = current.title
    await set_active(session, code, new_value)
    await callback.answer((UNIVERSE_TOGGLED_ON if new_value else UNIVERSE_TOGGLED_OFF).format(title=title), show_alert=True)
    await _render(callback, session)
