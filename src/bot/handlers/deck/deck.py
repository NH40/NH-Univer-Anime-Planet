from __future__ import annotations

import asyncio
import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from bot.cache.keys import action_lock
from bot.cache.lock import try_acquire
from bot.config.game import RELIC_CHALLENGE_DECISION_HOURS, TIER_CHANCE_PERCENT
from bot.config.settings import get_settings
from bot.constant.deck import (
    CB_DECK_ROLL_MANY_PREFIX,
    CB_DECK_CHANCES,
    CB_DECK_CHANCES_BACK,
    CB_DECK_CHANCES_TIER_PREFIX,
    CB_DECK_OPEN,
    CB_DECK_ROLL1,
    LOCK_ACTION_ROLL,
)
from bot.db.models.card import Card
from bot.db.models.universe import Universe
from bot.db.repositories.card import get_discovered_card_ids
from bot.db.repositories.universe import get_by_code as get_universe
from bot.db.repositories.user import get_by_id
from bot.keyboards.celestial import push_accept_decline_menu
from bot.keyboards.deck import chances_menu, chances_tier_menu, deck_menu, roll_result_menu
from bot.services import ticket
from bot.services.card import UniverseNotReadyError, get_tier_map
from bot.services.gacha import NoActiveSeasonError, NotEnoughTicketsError, UniverseDisabledError, roll_one
from bot.texts.celestial import (
    CELESTIAL_PUSH_NEW_CHALLENGE_OWNER,
    CELESTIAL_PUSH_NEW_CHALLENGER_SELF,
    CELESTIAL_PUSH_NEW_OWNER,
    DIVINE_PUSH_GLOBAL,
    DIVINE_PUSH_UNIVERSE,
)
from bot.texts.common import BTN_DECK, NEED_START
from bot.texts.deck import (
    CARD_CAPTION,
    CHANCES_CARD_LINE,
    CHANCES_HEADER,
    CHANCES_TIER_HEADER,
    CHANCES_UNDISCOVERED,
    DECK_SCREEN,
    NO_ACTIVE_SEASON,
    NO_DESCRIPTION,
    NO_UNIVERSE_SELECTED,
    UNIVERSE_DISABLED,
    NOT_ENOUGH_TICKETS,
    ROLL_DELIVERY_FAILED,
    TIER_EMOJI,
    TIER_NAMES,
    UNIVERSE_NOT_READY,
)
from bot.utils.card_media import cache_card_photo, get_card_photo
from bot.utils.formatting import description_block, esc
from bot.utils.mini_app import resolve_mini_app_base_url
from bot.utils.safe_edit import safe_edit_text

router = Router(name="deck")
log = logging.getLogger(__name__)


def _card_caption(card: Card, stars: int, universe_title: str, quantity: int) -> str:
    return CARD_CAPTION.format(
        external_id=esc(card.external_id),
        name=esc(card.name),
        universe=esc(universe_title),
        ubp=card.base_ubp,
        stars="🌟" * stars,
        quantity=quantity,
        tier_emoji=TIER_EMOJI.get(card.base_ubp, "🏳️"),
        tier_name=TIER_NAMES.get(card.base_ubp, card.base_ubp),
        description=description_block(card.description, fallback=NO_DESCRIPTION),
    )


async def _render_deck(session: AsyncSession, user_id: int, chat_type: str) -> tuple[str, object | None]:
    user = await get_by_id(session, user_id)
    if user is None:
        return NEED_START, None
    if user.universe_selected is None:
        return NO_UNIVERSE_SELECTED, None

    universe = await get_universe(session, user.universe_selected)
    ticket_status = await ticket.get_status(session, user_id)
    await session.commit()  # get_status могла применить лениво накопленный реген

    text = DECK_SCREEN.format(
        universe=esc(universe.title), tickets=ticket_status.count, cap=ticket_status.cap, dust=user.dust
    )
    settings = get_settings()
    mini_app_url = resolve_mini_app_base_url(settings.mini_app_url, chat_type)
    return text, deck_menu(mini_app_url=mini_app_url)


@router.message(Command("deck"))
@router.message(F.text == BTN_DECK)
async def show_deck(message: Message, session: AsyncSession) -> None:
    text, markup = await _render_deck(session, message.from_user.id, message.chat.type)
    await message.answer(text, reply_markup=markup)


@router.callback_query(F.data == CB_DECK_OPEN)
async def cb_open_deck(callback: CallbackQuery, session: AsyncSession) -> None:
    text, markup = await _render_deck(session, callback.from_user.id, callback.message.chat.type)
    await callback.answer()
    # Экран крутки/шансов — это фото с подписью, редактировать его в текстовое
    # сообщение нельзя (разные типы контента у Telegram) — поэтому всегда новое сообщение.
    await callback.message.answer(text, reply_markup=markup)


async def _get_ready_user(callback: CallbackQuery, session: AsyncSession):
    """Общая проверка перед круткой: игрок зарегистрирован и выбрал вселенную.
    Возвращает User либо None, если уже ответили пользователю и на этом выходим."""
    user = await get_by_id(session, callback.from_user.id)
    if user is None:
        await callback.answer()
        await callback.message.answer(NEED_START)
        return None
    if user.universe_selected is None:
        await callback.answer(NO_UNIVERSE_SELECTED, show_alert=True)
        return None
    return user


async def _notify_celestial_outcome(bot, session: AsyncSession, callback: CallbackQuery, result) -> None:
    """Небесные/божественные карты (см. CLAUDE.md, "Небесные карты") — сообщения ПОВЕРХ
    обычной подписи к фото, а не вместо неё: карта уже показана как обычно выше, здесь
    только объясняем особый статус/дополнительную награду."""
    if result.celestial_outcome == "owner":
        await callback.message.answer(CELESTIAL_PUSH_NEW_OWNER.format(name=esc(result.card.name)))
    elif result.celestial_outcome == "challenger":
        await callback.message.answer(
            CELESTIAL_PUSH_NEW_CHALLENGER_SELF.format(name=esc(result.card.name), hours=RELIC_CHALLENGE_DECISION_HOURS)
        )
        if result.celestial_current_owner_id is not None:
            text = CELESTIAL_PUSH_NEW_CHALLENGE_OWNER.format(name=esc(result.card.name), hours=RELIC_CHALLENGE_DECISION_HOURS)
            markup = push_accept_decline_menu(result.card.id)
            try:
                await bot.send_message(result.celestial_current_owner_id, text, reply_markup=markup)
            except TelegramAPIError:
                pass

    if result.universe_divine_card is not None:
        universe = await get_universe(session, result.universe_divine_card.universe_code)
        await callback.message.answer(
            DIVINE_PUSH_UNIVERSE.format(universe=esc(universe.title), name=esc(result.universe_divine_card.name))
        )
    if result.global_divine_card is not None:
        await callback.message.answer(DIVINE_PUSH_GLOBAL.format(name=esc(result.global_divine_card.name)))


@router.callback_query(F.data == CB_DECK_ROLL1)
async def cb_roll1(callback: CallbackQuery, session: AsyncSession, redis: Redis, bot) -> None:
    user_id = callback.from_user.id
    async with try_acquire(redis, action_lock(user_id, LOCK_ACTION_ROLL), ttl_ms=8000) as acquired:
        if not acquired:
            await callback.answer()
            return

        user = await _get_ready_user(callback, session)
        if user is None:
            return
        await callback.answer()

        try:
            result = await roll_one(session, redis, user_id=user_id, universe_code=user.universe_selected)
        except NoActiveSeasonError:
            await callback.message.answer(NO_ACTIVE_SEASON)
            return
        except UniverseDisabledError:
            await callback.message.answer(UNIVERSE_DISABLED.format(universe=esc(user.universe_selected)))
            return
        except UniverseNotReadyError as exc:
            await callback.message.answer(
                UNIVERSE_NOT_READY.format(
                    universe=esc(user.universe_selected), tiers=", ".join(map(str, exc.missing_tiers))
                )
            )
            return
        except NotEnoughTicketsError as exc:
            # Не хватило тикетов — ticket.spend() ничего не изменила (0 затронутых строк),
            # безопасно сразу перечитать статус тем же session для актуального капа игрока.
            status = await ticket.get_status(session, user_id)
            await session.commit()
            await callback.message.answer(NOT_ENOUGH_TICKETS.format(needed=exc.needed, cap=status.cap))
            return

        universe = await get_universe(session, user.universe_selected)
        caption = _card_caption(result.card, result.stars, universe.title, result.owned_quantity)

        # Тикет уже списан и карта уже в инвентаре (roll_one закоммитила транзакцию выше) —
        # с этой точки отправка фото это чисто доставка результата игроку, а не часть
        # игровой транзакции. При частых тапах (rate limit Telegram, первая отправка ещё
        # не закэшированной картинки) sendPhoto может упасть — раньше исключение здесь
        # улетало наружу необработанным, и игрок видел ощущение "тикет пропал, карты нет",
        # хотя на самом деле карта уже лежала в коллекции, просто сообщение не дошло (см.
        # CLAUDE.md, баг "недостижимые..." — тот же класс проблемы, другая причина). Один
        # повтор после TelegramRetryAfter, иначе — честный текстовый фоллбэк вместо тишины.
        sent = None
        for attempt in range(2):
            try:
                photo = await get_card_photo(redis, result.card)
                sent = await callback.message.answer_photo(photo, caption=caption, reply_markup=roll_result_menu())
                break
            except TelegramRetryAfter as exc:
                if attempt == 0:
                    await asyncio.sleep(exc.retry_after)
                    continue
                log.warning("roll photo delivery: retry_after exceeded for card_id=%s", result.card.id)
            except TelegramAPIError:
                log.exception("roll photo delivery failed for card_id=%s", result.card.id)
                break

        if sent is None:
            await callback.message.answer(ROLL_DELIVERY_FAILED, reply_markup=roll_result_menu())
            return

        await cache_card_photo(redis, result.card.id, sent)
        await _notify_celestial_outcome(bot, session, callback, result)


async def _get_ready_tier_map(callback: CallbackQuery, session: AsyncSession, universe: Universe) -> dict[int, list[Card]] | None:
    try:
        return await get_tier_map(session, universe.code)
    except UniverseNotReadyError as exc:
        await callback.message.answer(
            UNIVERSE_NOT_READY.format(universe=esc(universe.title), tiers=", ".join(map(str, exc.missing_tiers)))
        )
        return None


async def _render_chances_overview(callback: CallbackQuery, session: AsyncSession, universe_code: str) -> tuple[str, object] | None:
    universe = await get_universe(session, universe_code)
    tier_map = await _get_ready_tier_map(callback, session, universe)
    if tier_map is None:
        return None
    return CHANCES_HEADER.format(universe=esc(universe.title)), chances_menu(tier_map)


@router.callback_query(F.data == CB_DECK_CHANCES)
async def cb_chances(callback: CallbackQuery, session: AsyncSession) -> None:
    user = await get_by_id(session, callback.from_user.id)
    if user is None or user.universe_selected is None:
        await callback.answer(NO_UNIVERSE_SELECTED, show_alert=True)
        return
    await callback.answer()

    rendered = await _render_chances_overview(callback, session, user.universe_selected)
    if rendered is None:
        return
    text, markup = rendered
    # Вход из "Колоды" — новое сообщение (тот же паттерн, что и у результатов крутки),
    # родительский экран "Колода" остаётся видимым выше.
    await callback.message.answer(text, reply_markup=markup)


@router.callback_query(F.data == CB_DECK_CHANCES_BACK)
async def cb_chances_back(callback: CallbackQuery, session: AsyncSession) -> None:
    user = await get_by_id(session, callback.from_user.id)
    if user is None or user.universe_selected is None:
        await callback.answer(NO_UNIVERSE_SELECTED, show_alert=True)
        return
    await callback.answer()

    rendered = await _render_chances_overview(callback, session, user.universe_selected)
    if rendered is None:
        return
    text, markup = rendered
    # Назад из детального экрана тира — редактируем ТО ЖЕ сообщение, а не плодим новое.
    await safe_edit_text(callback.message, text, reply_markup=markup)


@router.callback_query(F.data.startswith(CB_DECK_CHANCES_TIER_PREFIX))
async def cb_chances_tier(callback: CallbackQuery, session: AsyncSession) -> None:
    tier = int(callback.data[len(CB_DECK_CHANCES_TIER_PREFIX) :])

    user = await get_by_id(session, callback.from_user.id)
    if user is None or user.universe_selected is None:
        await callback.answer(NO_UNIVERSE_SELECTED, show_alert=True)
        return
    await callback.answer()

    universe = await get_universe(session, user.universe_selected)
    tier_map = await _get_ready_tier_map(callback, session, universe)
    if tier_map is None or tier not in tier_map:
        return

    discovered = await get_discovered_card_ids(session, callback.from_user.id, user.universe_selected)

    header = CHANCES_TIER_HEADER.format(
        emoji=TIER_EMOJI[tier], name=TIER_NAMES[tier], chance=TIER_CHANCE_PERCENT[tier], count=len(tier_map[tier])
    )
    lines = "".join(
        CHANCES_CARD_LINE.format(i=i, name=esc(card.name) if card.id in discovered else CHANCES_UNDISCOVERED)
        for i, card in enumerate(sorted(tier_map[tier], key=lambda c: c.external_id), start=1)
    )
    await safe_edit_text(callback.message, header + lines, reply_markup=chances_tier_menu())



# --- массовое открытие (2026-10-20) ---

@router.callback_query(F.data.startswith(CB_DECK_ROLL_MANY_PREFIX))
async def cb_roll_many(callback: CallbackQuery, session: AsyncSession, redis: Redis, bot) -> None:
    from collections import Counter

    from bot.config.game import MASS_ROLL_COUNTS, MASS_ROLL_MAX
    from bot.constant.deck import MASS_ROLL_ALL
    from bot.services.gacha import roll_many
    from bot.texts.deck import (
        MASS_CELESTIAL_LINE, MASS_DIVINE_LINE, MASS_RESULT, MASS_STOPPED, MASS_TIER_LINE, TIER_EMOJI, TIER_NAMES,
    )
    from bot.utils.formatting import format_number

    user_id = callback.from_user.id
    raw = callback.data.removeprefix(CB_DECK_ROLL_MANY_PREFIX)
    async with try_acquire(redis, action_lock(user_id, LOCK_ACTION_ROLL), ttl_ms=90_000) as acquired:
        if not acquired:
            await callback.answer()
            return
        user = await _get_ready_user(callback, session)
        if user is None:
            return
        if raw == MASS_ROLL_ALL:
            count = min(await ticket.get_balance(session, user_id), MASS_ROLL_MAX)
            await session.commit()
        elif raw.isdigit() and int(raw) in MASS_ROLL_COUNTS:
            count = int(raw)
        else:
            await callback.answer()
            return
        await callback.answer()
        try:
            results = await roll_many(session, redis, user_id=user_id, universe_code=user.universe_selected, count=max(1, count))
        except NoActiveSeasonError:
            await callback.message.answer(NO_ACTIVE_SEASON)
            return
        except UniverseDisabledError:
            await callback.message.answer(UNIVERSE_DISABLED.format(universe=esc(user.universe_selected)))
            return
        except UniverseNotReadyError as exc:
            await callback.message.answer(UNIVERSE_NOT_READY.format(universe=esc(user.universe_selected), tiers=", ".join(map(str, exc.missing_tiers))))
            return
        except NotEnoughTicketsError as exc:
            status = await ticket.get_status(session, user_id)
            await session.commit()
            await callback.message.answer(NOT_ENOUGH_TICKETS.format(needed=exc.needed, cap=status.cap))
            return

        tiers = Counter(r.card.base_ubp for r in results if not r.card.is_celestial and not r.card.is_divine)
        tier_lines = "\n".join(
            MASS_TIER_LINE.format(emoji=TIER_EMOJI.get(t, "•"), name=TIER_NAMES.get(t, t), count=n) for t, n in sorted(tiers.items(), reverse=True)
        )
        best = max(results, key=lambda r: r.card.base_ubp)
        extra = "".join(MASS_CELESTIAL_LINE.format(name=esc(r.card.name)) for r in results if r.card.is_celestial)
        extra += "".join(
            MASS_DIVINE_LINE.format(name=esc(d.name)) for r in results for d in (r.universe_divine_card, r.global_divine_card) if d is not None
        )
        if len(results) < count:
            extra += MASS_STOPPED
        balance = await ticket.get_balance(session, user_id)
        await session.commit()
        caption = MASS_RESULT.format(
            count=len(results), tiers=tier_lines, new=sum(1 for r in results if r.owned_quantity == 1),
            ubp=format_number(sum(r.card.base_ubp for r in results)), tickets=format_number(balance),
            best=esc(best.card.name), extra=extra,
        )
        try:
            photo = await get_card_photo(redis, best.card)
            sent = await callback.message.answer_photo(photo, caption=caption, reply_markup=roll_result_menu())
            await cache_card_photo(redis, best.card.id, sent)
        except TelegramAPIError:
            log.exception("mass roll photo delivery failed")
            await callback.message.answer(caption, reply_markup=roll_result_menu())
        for r in results:
            if r.celestial_outcome or r.universe_divine_card or r.global_divine_card:
                await _notify_celestial_outcome(bot, session, callback, r)
