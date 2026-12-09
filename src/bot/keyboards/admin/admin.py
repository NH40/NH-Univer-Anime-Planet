from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.constant.admin import (
    CB_ADMIN_UNIVERSE_TOGGLE_PREFIX,
    CB_ADMIN_UNIVERSES,
    CB_ADMIN_BROADCAST_CONFIRM,
    CB_ADMIN_BROADCAST_START,
    CB_ADMIN_DELETE_ACCOUNT_CONFIRM_PREFIX,
    CB_ADMIN_DELETE_ACCOUNT_START,
    CB_ADMIN_EVENT_TOGGLE_PREFIX,
    CB_ADMIN_EVENTS,
    CB_ADMIN_FIND_PLAYER_START,
    CB_ADMIN_GIVE_CARD_ALL_CONFIRM,
    CB_ADMIN_GIVE_CARD_ALL_START,
    CB_ADMIN_GIVE_CARD_CARD_PREFIX,
    CB_ADMIN_GIVE_CARD_PAGE_PREFIX,
    CB_ADMIN_GIVE_CARD_UNIVERSE_PREFIX,
    CB_ADMIN_MANAGE_ADMINS,
    CB_ADMIN_MANAGE_FIND_PLAYER,
    CB_ADMIN_MASS_GRANT,
    CB_ADMIN_MASS_GRANT_CONFIRM,
    CB_ADMIN_MASS_GRANT_COINS,
    CB_ADMIN_MASS_GRANT_DUST,
    CB_ADMIN_MASS_GRANT_TICKETS,
    CB_ADMIN_OPEN,
    CB_ADMIN_PLAYER_BAN_TOGGLE_PREFIX,
    CB_ADMIN_PLAYER_GIVE_BATTLE_PASS_PREFIX,
    CB_ADMIN_PLAYER_GIVE_CARD_PREFIX,
    CB_ADMIN_PLAYER_GIVE_COINS_PREFIX,
    CB_ADMIN_PLAYER_GIVE_DUST_PREFIX,
    CB_ADMIN_PLAYER_GIVE_SUBSCRIPTION_PREFIX,
    CB_ADMIN_PLAYER_GIVE_TICKET_CAP_PERMANENT_PREFIX,
    CB_ADMIN_PLAYER_GIVE_TICKET_CAP_SEASONAL_PREFIX,
    CB_ADMIN_PLAYER_VIEW_PREFIX,
    CB_ADMIN_PROMO,
    CB_ADMIN_PROMO_CREATE,
    CB_ADMIN_PROMO_DELETE_CONFIRM_PREFIX,
    CB_ADMIN_PROMO_DELETE_PREFIX,
    CB_ADMIN_PROMO_DETAIL_PREFIX,
    CB_ADMIN_PROMO_TOGGLE_PREFIX,
    CB_ADMIN_REFERRAL,
    CB_ADMIN_REFERRAL_CREATE,
    CB_ADMIN_REFERRAL_DETAIL_PREFIX,
    CB_ADMIN_SEASON,
    CB_ADMIN_SEASON_BUMP_VERSION,
    CB_ADMIN_SEASON_NEW,
    CB_ADMIN_SEASON_NEW_CONFIRM,
    CB_ADMIN_STATS,
    CB_ADMIN_TECH_MODE_TOGGLE,
    CB_ADMIN_TOGGLE_ADMIN_PREFIX,
    CB_ADMIN_WIPE_CONFIRM,
    CB_ADMIN_WIPE_START,
)
from bot.texts.admin import (
    BTN_ADMIN_UNIVERSES,
    BTN_UNIVERSE_ACTIVATE_PREFIX,
    BTN_UNIVERSE_DEACTIVATE_PREFIX,
    BTN_ADMIN_BROADCAST,
    BTN_ADMIN_DELETE_ACCOUNT,
    BTN_ADMIN_EVENTS,
    BTN_ADMIN_FIND_PLAYER,
    BTN_ADMIN_MANAGE_ADMINS,
    BTN_ADMIN_MASS_GRANT,
    BTN_ADMIN_PAGE_NEXT,
    BTN_ADMIN_PAGE_PREV,
    BTN_ADMIN_PROMO,
    BTN_ADMIN_REFERRAL,
    BTN_ADMIN_SEASON,
    BTN_ADMIN_STATS,
    BTN_ADMIN_TECH_MODE,
    BTN_ADMIN_WIPE,
    BTN_BAN,
    BTN_CONFIRM,
    BTN_EVENT_ACTIVATE_PREFIX,
    BTN_EVENT_DEACTIVATE_PREFIX,
    BTN_FIND_ANOTHER,
    BTN_GIVE_BATTLE_PASS,
    BTN_GIVE_CARD,
    BTN_GIVE_CARD_ALL,
    BTN_GIVE_COINS,
    BTN_GIVE_DUST,
    BTN_GIVE_SUBSCRIPTION,
    BTN_GIVE_TICKET_CAP_PERMANENT,
    BTN_GIVE_TICKET_CAP_SEASONAL,
    BTN_GRANT_ADMIN,
    BTN_MANAGE_FIND_PLAYER,
    BTN_MASS_GRANT_COINS,
    BTN_MASS_GRANT_DUST,
    BTN_MASS_GRANT_TICKETS,
    BTN_PROMO_ACTIVATE,
    BTN_PROMO_CREATE,
    BTN_PROMO_DEACTIVATE,
    BTN_PROMO_DELETE,
    BTN_REFERRAL_CREATE,
    BTN_REVOKE_ADMIN,
    BTN_SEASON_BUMP_VERSION,
    BTN_SEASON_NEW,
    BTN_UNBAN,
)
from bot.services.event import EventStatus
from bot.texts.common import BTN_BACK
from bot.texts.settings import STATUS_OFF, STATUS_ON


def admin_menu(*, tech_mode_enabled: bool, is_super_admin: bool = False) -> InlineKeyboardMarkup:
    status = STATUS_ON if tech_mode_enabled else STATUS_OFF
    rows = [
        # Техрежим — отдельной строкой на всю ширину: единственная кнопка с динамическим
        # статусом в тексте, остальные — по 2 в строке для компактности.
        [InlineKeyboardButton(text=BTN_ADMIN_TECH_MODE.format(status=status), callback_data=CB_ADMIN_TECH_MODE_TOGGLE)],
        [
            InlineKeyboardButton(text=BTN_ADMIN_STATS, callback_data=CB_ADMIN_STATS),
            InlineKeyboardButton(text=BTN_ADMIN_FIND_PLAYER, callback_data=CB_ADMIN_FIND_PLAYER_START),
        ],
        [
            InlineKeyboardButton(text=BTN_ADMIN_SEASON, callback_data=CB_ADMIN_SEASON),
            InlineKeyboardButton(text=BTN_ADMIN_PROMO, callback_data=CB_ADMIN_PROMO),
        ],
        [
            InlineKeyboardButton(text=BTN_ADMIN_REFERRAL, callback_data=CB_ADMIN_REFERRAL),
            InlineKeyboardButton(text=BTN_ADMIN_BROADCAST, callback_data=CB_ADMIN_BROADCAST_START),
        ],
        [
            InlineKeyboardButton(text=BTN_ADMIN_MASS_GRANT, callback_data=CB_ADMIN_MASS_GRANT),
            InlineKeyboardButton(text=BTN_ADMIN_DELETE_ACCOUNT, callback_data=CB_ADMIN_DELETE_ACCOUNT_START),
        ],
        # Ивенты — контентная функция, не деструктивная, доступна ЛЮБОМУ админу, не
        # только супер-админу (в отличие от блока ниже).
        [
            InlineKeyboardButton(text=BTN_ADMIN_EVENTS, callback_data=CB_ADMIN_EVENTS),
            InlineKeyboardButton(text=BTN_ADMIN_UNIVERSES, callback_data=CB_ADMIN_UNIVERSES),
        ],
    ]
    if is_super_admin:
        # Управление правами и полный сброс БД доступны ТОЛЬКО супер-админам (ADMIN_IDS из
        # .env) — обычные доп.админы (User.is_admin) даже не видят эти кнопки, тот же принцип
        # "не палить лишнее", что у всего /admin (см. CLAUDE.md, "Админ-панель").
        rows.append([InlineKeyboardButton(text=BTN_ADMIN_MANAGE_ADMINS, callback_data=CB_ADMIN_MANAGE_ADMINS)])
        rows.append([InlineKeyboardButton(text=BTN_ADMIN_WIPE, callback_data=CB_ADMIN_WIPE_START)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_admin_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)]])


def manage_admins_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_MANAGE_FIND_PLAYER, callback_data=CB_ADMIN_MANAGE_FIND_PLAYER)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def manage_admin_card_menu(*, user_id: int, is_admin: bool) -> InlineKeyboardMarkup:
    toggle_button = InlineKeyboardButton(
        text=BTN_REVOKE_ADMIN if is_admin else BTN_GRANT_ADMIN,
        callback_data=f"{CB_ADMIN_TOGGLE_ADMIN_PREFIX}{user_id}",
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [toggle_button],
            [InlineKeyboardButton(text=BTN_MANAGE_FIND_PLAYER, callback_data=CB_ADMIN_MANAGE_FIND_PLAYER)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_MANAGE_ADMINS)],
        ]
    )


def player_card_menu(*, user_id: int, is_banned: bool) -> InlineKeyboardMarkup:
    ban_button = InlineKeyboardButton(
        text=BTN_UNBAN if is_banned else BTN_BAN, callback_data=f"{CB_ADMIN_PLAYER_BAN_TOGGLE_PREFIX}{user_id}"
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_GIVE_DUST, callback_data=f"{CB_ADMIN_PLAYER_GIVE_DUST_PREFIX}{user_id}")],
            [InlineKeyboardButton(text=BTN_GIVE_COINS, callback_data=f"{CB_ADMIN_PLAYER_GIVE_COINS_PREFIX}{user_id}")],
            [InlineKeyboardButton(text=BTN_GIVE_CARD, callback_data=f"{CB_ADMIN_PLAYER_GIVE_CARD_PREFIX}{user_id}")],
            [
                InlineKeyboardButton(
                    text=BTN_GIVE_TICKET_CAP_SEASONAL,
                    callback_data=f"{CB_ADMIN_PLAYER_GIVE_TICKET_CAP_SEASONAL_PREFIX}{user_id}",
                ),
                InlineKeyboardButton(
                    text=BTN_GIVE_TICKET_CAP_PERMANENT,
                    callback_data=f"{CB_ADMIN_PLAYER_GIVE_TICKET_CAP_PERMANENT_PREFIX}{user_id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=BTN_GIVE_BATTLE_PASS, callback_data=f"{CB_ADMIN_PLAYER_GIVE_BATTLE_PASS_PREFIX}{user_id}"
                ),
                InlineKeyboardButton(
                    text=BTN_GIVE_SUBSCRIPTION, callback_data=f"{CB_ADMIN_PLAYER_GIVE_SUBSCRIPTION_PREFIX}{user_id}"
                ),
            ],
            [ban_button],
            [InlineKeyboardButton(text=BTN_FIND_ANOTHER, callback_data=CB_ADMIN_FIND_PLAYER_START)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def give_card_universe_menu(universes: list, *, user_id: int) -> InlineKeyboardMarkup:
    """Шаг 1 выдачи карточки — выбор вселенной (см. CLAUDE.md, "Управление карточками:
    выбор кнопками"). `universes` — list[Universe], тип не аннотирован явно, чтобы не тащить
    модель в keyboards-слой лишним импортом (тот же принцип, что у events_menu)."""
    rows = [
        [InlineKeyboardButton(text=u.title, callback_data=f"{CB_ADMIN_GIVE_CARD_UNIVERSE_PREFIX}{u.code}")]
        for u in universes
    ]
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_ADMIN_PLAYER_VIEW_PREFIX}{user_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def give_card_card_menu(cards: list, *, page: int, total_pages: int, user_id: int) -> InlineKeyboardMarkup:
    """Шаг 2 — выбор конкретной карты по имени (уже отфильтрованной по вселенной и
    постранично нарезанной вызывающим кодом, см. handlers/admin/admin.py). `cards` —
    list[Card], аннотация та же причина, что у give_card_universe_menu выше."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{card.name} ({card.base_ubp} UBP)", callback_data=f"{CB_ADMIN_GIVE_CARD_CARD_PREFIX}{card.id}"
            )
        ]
        for card in cards
    ]

    nav_row = []
    if page > 1:
        nav_row.append(
            InlineKeyboardButton(text=BTN_ADMIN_PAGE_PREV, callback_data=f"{CB_ADMIN_GIVE_CARD_PAGE_PREFIX}{page - 1}")
        )
    if page < total_pages:
        nav_row.append(
            InlineKeyboardButton(text=BTN_ADMIN_PAGE_NEXT, callback_data=f"{CB_ADMIN_GIVE_CARD_PAGE_PREFIX}{page + 1}")
        )
    if nav_row:
        rows.append(nav_row)

    # Выдать всю коллекцию ВЫБРАННОЙ вселенной разом — 1 копия/1★ каждой обычной карты
    # (см. CLAUDE.md, "Выдача коллекции карт"). target_user_id/give_card_universe уже в
    # FSM-данных состояния, поэтому колбэк без параметра.
    rows.append([InlineKeyboardButton(text=BTN_GIVE_CARD_ALL, callback_data=CB_ADMIN_GIVE_CARD_ALL_START)])

    # Назад — к списку вселенных (тот же экран, что открывает "🃏 Выдать карточку" в первый
    # раз, переиспользуем без отдельной константы).
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_ADMIN_PLAYER_GIVE_CARD_PREFIX}{user_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def give_card_all_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=CB_ADMIN_GIVE_CARD_ALL_CONFIRM)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_ADMIN_GIVE_CARD_PAGE_PREFIX}1")],
        ]
    )


def season_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_SEASON_NEW, callback_data=CB_ADMIN_SEASON_NEW)],
            [InlineKeyboardButton(text=BTN_SEASON_BUMP_VERSION, callback_data=CB_ADMIN_SEASON_BUMP_VERSION)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def season_new_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=CB_ADMIN_SEASON_NEW_CONFIRM)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_SEASON)],
        ]
    )


def promo_menu(codes: list[tuple[str, str]] | None = None) -> InlineKeyboardMarkup:
    """Тап по коду открывает детальную карточку (см. CLAUDE.md — тот же паттерн "список ->
    карточка одного элемента", что и реферальные кампании). `codes` — (code, label), label —
    уже готовая строка статуса (иконка+код+награда, см. handlers/admin/promo.py:
    _button_label), не голый код — список должен быть узнаваем без похода в детальный экран."""
    rows = [
        [InlineKeyboardButton(text=label, callback_data=f"{CB_ADMIN_PROMO_DETAIL_PREFIX}{code}")]
        for code, label in (codes or [])
    ]
    rows.append([InlineKeyboardButton(text=BTN_PROMO_CREATE, callback_data=CB_ADMIN_PROMO_CREATE)])
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def promo_create_prompt_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_PROMO)]])


def promo_detail_menu(*, code: str, is_active: bool) -> InlineKeyboardMarkup:
    toggle_btn = (
        InlineKeyboardButton(text=BTN_PROMO_DEACTIVATE, callback_data=f"{CB_ADMIN_PROMO_TOGGLE_PREFIX}{code}")
        if is_active
        else InlineKeyboardButton(text=BTN_PROMO_ACTIVATE, callback_data=f"{CB_ADMIN_PROMO_TOGGLE_PREFIX}{code}")
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [toggle_btn],
            [InlineKeyboardButton(text=BTN_PROMO_DELETE, callback_data=f"{CB_ADMIN_PROMO_DELETE_PREFIX}{code}")],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_PROMO)],
        ]
    )


def promo_delete_confirm_menu(code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=f"{CB_ADMIN_PROMO_DELETE_CONFIRM_PREFIX}{code}")],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=f"{CB_ADMIN_PROMO_DETAIL_PREFIX}{code}")],
        ]
    )


def referral_menu(codes: list[str]) -> InlineKeyboardMarkup:
    """Кнопка на каждую именную кампанию (по названию) — тап открывает детальную
    статистику (см. handlers/admin/referral: cb_referral_detail), а не сваливает все
    цифры сразу одним текстом."""
    rows = [
        [InlineKeyboardButton(text=code, callback_data=f"{CB_ADMIN_REFERRAL_DETAIL_PREFIX}{code}")]
        for code in codes
    ]
    rows.append([InlineKeyboardButton(text=BTN_REFERRAL_CREATE, callback_data=CB_ADMIN_REFERRAL_CREATE)])
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def referral_detail_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_REFERRAL)]]
    )


def broadcast_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=CB_ADMIN_BROADCAST_CONFIRM)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def mass_grant_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_MASS_GRANT_DUST, callback_data=CB_ADMIN_MASS_GRANT_DUST)],
            [InlineKeyboardButton(text=BTN_MASS_GRANT_COINS, callback_data=CB_ADMIN_MASS_GRANT_COINS)],
            [InlineKeyboardButton(text=BTN_MASS_GRANT_TICKETS, callback_data=CB_ADMIN_MASS_GRANT_TICKETS)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def mass_grant_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=CB_ADMIN_MASS_GRANT_CONFIRM)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_MASS_GRANT)],
        ]
    )


def delete_account_confirm_menu(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=f"{CB_ADMIN_DELETE_ACCOUNT_CONFIRM_PREFIX}{user_id}")],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )


def events_menu(statuses: list[EventStatus]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"{BTN_EVENT_DEACTIVATE_PREFIX if s.is_active else BTN_EVENT_ACTIVATE_PREFIX}{s.title}",
                callback_data=f"{CB_ADMIN_EVENT_TOGGLE_PREFIX}{s.code}",
            )
        ]
        for s in statuses
    ]
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def universes_menu(items: list[tuple[str, str, bool]]) -> InlineKeyboardMarkup:
    """items — (код, название, включена): по кнопке-переключателю на вселенную."""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{BTN_UNIVERSE_DEACTIVATE_PREFIX if active else BTN_UNIVERSE_ACTIVATE_PREFIX}{title}",
                callback_data=f"{CB_ADMIN_UNIVERSE_TOGGLE_PREFIX}{code}",
            )
        ]
        for code, title, active in items
    ]
    rows.append([InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def wipe_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_CONFIRM, callback_data=CB_ADMIN_WIPE_CONFIRM)],
            [InlineKeyboardButton(text=BTN_BACK, callback_data=CB_ADMIN_OPEN)],
        ]
    )
