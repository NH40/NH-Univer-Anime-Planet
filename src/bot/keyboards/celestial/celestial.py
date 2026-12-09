from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.config.game import RELIC_GAME_EMOJI
from bot.constant.celestial import (
    CB_CELESTIAL_ACCEPT_PREFIX,
    CB_CELESTIAL_CARD_PREFIX,
    CB_CELESTIAL_DECLINE_CONFIRM_PREFIX,
    CB_CELESTIAL_DECLINE_PREFIX,
    CB_CELESTIAL_OPEN,
    CB_CELESTIAL_THROW_PREFIX,
    CB_CELESTIAL_UNIVERSE_PREFIX,
)
from bot.constant.deck import CB_DECK_OPEN
from bot.db.repositories.celestial import CelestialCardStatus
from bot.texts.celestial import (
    BTN_CELESTIAL_ACCEPT,
    BTN_CELESTIAL_DECLINE,
    BTN_CELESTIAL_THROW,
    CELESTIAL_LIST_BUTTON_CONTESTED,
    CELESTIAL_LIST_BUTTON_FREE,
    CELESTIAL_LIST_BUTTON_MINE,
    CELESTIAL_LIST_BUTTON_OWNED,
    CELESTIAL_UNIVERSE_BUTTON,
    GAME_NAMES,
)
from bot.texts.common import BTN_BACK


def _card_label(status: CelestialCardStatus, viewer_id: int) -> str:
    ownership = status.ownership
    fmt = dict(external_id=status.card.external_id, name=status.card.name)
    if ownership is None:
        return CELESTIAL_LIST_BUTTON_FREE.format(**fmt)
    if ownership.challenger_id is not None:
        return CELESTIAL_LIST_BUTTON_CONTESTED.format(**fmt)
    if ownership.owner_id == viewer_id:
        return CELESTIAL_LIST_BUTTON_MINE.format(**fmt)
    return CELESTIAL_LIST_BUTTON_OWNED.format(**fmt)


def celestial_universe_menu(universes: list[tuple[str, str, int, int]]) -> InlineKeyboardMarkup:
    """Экран выбора вселенной. `universes` — (universe_code, title, owned, total): сколько
    небесных карт вселенной уже кем-то заняты из общего числа."""
    rows = [
        [
            InlineKeyboardButton(
                text=CELESTIAL_UNIVERSE_BUTTON.format(title=title, owned=owned, total=total),
                callback_data=f"{CB_CELESTIAL_UNIVERSE_PREFIX}{code}",
            )
        ]
        for code, title, owned, total in universes
    ]
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_DECK_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def celestial_list_menu(statuses: list[CelestialCardStatus], *, viewer_id: int) -> InlineKeyboardMarkup:
    """Небесные карты ОДНОЙ вселенной по 2 в строке — открыть карту (принять бой/бросить)."""
    buttons = [
        InlineKeyboardButton(text=_card_label(status, viewer_id), callback_data=f"{CB_CELESTIAL_CARD_PREFIX}{status.card.id}")
        for status in statuses
    ]
    rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_CELESTIAL_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def celestial_detail_menu(
    status: CelestialCardStatus, *, viewer_id: int, current_game: str | None, can_throw: bool
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    ownership = status.ownership
    card_id = status.card.id

    if status.battle is not None and can_throw and current_game is not None:
        emoji = RELIC_GAME_EMOJI.get(current_game, "🎲")
        name = GAME_NAMES.get(current_game, current_game)
        rows.append(
            [
                InlineKeyboardButton(
                    text=BTN_CELESTIAL_THROW.format(emoji=emoji, game=name),
                    callback_data=f"{CB_CELESTIAL_THROW_PREFIX}{card_id}",
                )
            ]
        )
    elif (
        status.battle is None
        and ownership is not None
        and ownership.challenger_id is not None
        and ownership.owner_id == viewer_id
    ):
        rows.append([InlineKeyboardButton(text=BTN_CELESTIAL_ACCEPT, callback_data=f"{CB_CELESTIAL_ACCEPT_PREFIX}{card_id}")])
        rows.append([InlineKeyboardButton(text=BTN_CELESTIAL_DECLINE, callback_data=f"{CB_CELESTIAL_DECLINE_PREFIX}{card_id}")])

    rows.append(
        [InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_CELESTIAL_UNIVERSE_PREFIX}{status.card.universe_code}")]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def decline_confirm_menu(card_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⚠️ Да, отказаться", callback_data=f"{CB_CELESTIAL_DECLINE_CONFIRM_PREFIX}{card_id}"
                )
            ],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_CELESTIAL_CARD_PREFIX}{card_id}")],
        ]
    )


def push_accept_decline_menu(card_id: int) -> InlineKeyboardMarkup:
    """Клавиатура ПРЯМО ПОД пуш-уведомлением владельцу о новом претенденте (см.
    CLAUDE.md) — принять можно сразу; отказ всё равно ведёт через подтверждение
    (decline_confirm_menu), необратимое действие не должно уходить в один клик из пуша."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CELESTIAL_ACCEPT, callback_data=f"{CB_CELESTIAL_ACCEPT_PREFIX}{card_id}")],
            [InlineKeyboardButton(text=BTN_CELESTIAL_DECLINE, callback_data=f"{CB_CELESTIAL_DECLINE_PREFIX}{card_id}")],
        ]
    )


def push_throw_menu(card_id: int, *, game: str) -> InlineKeyboardMarkup:
    emoji = RELIC_GAME_EMOJI.get(game, "🎲")
    name = GAME_NAMES.get(game, game)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=BTN_CELESTIAL_THROW.format(emoji=emoji, game=name),
                    callback_data=f"{CB_CELESTIAL_THROW_PREFIX}{card_id}",
                )
            ]
        ]
    )
