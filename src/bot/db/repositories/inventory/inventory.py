from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import and_, case, exists, func, literal, or_, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.models.card import Card
from bot.db.models.inventory import UserCard


async def add_card(session: AsyncSession, *, user_id: int, card_id: int, stars: int, qty: int = 1) -> int:
    """Апсерт по (user_id, card_id, stars): новая строка с quantity=qty, либо
    quantity += qty если строка уже есть (в том числе если раньше распылили в 0 —
    строка не удаляется, см. `db.repositories.card.get_discovered_card_ids`). Не коммитит —
    вызывающий сервис коммитит один раз в конце композитной операции.

    Возвращает итоговое количество копий после апсерта — бесплатно, тем же RETURNING,
    без отдельного SELECT (нужно для "Количество" в подписи к выпавшей карте)."""
    stmt = (
        pg_insert(UserCard)
        .values(user_id=user_id, card_id=card_id, stars=stars, quantity=qty)
        .on_conflict_do_update(
            index_elements=[UserCard.user_id, UserCard.card_id, UserCard.stars],
            set_={"quantity": UserCard.quantity + qty},
        )
        .returning(UserCard.quantity)
    )
    result = await session.execute(stmt)
    return result.scalar_one()


@dataclass
class OwnedStack:
    card: Card
    stars: int
    quantity: int


async def list_owned_stacks_in_tier(
    session: AsyncSession, *, user_id: int, universe_code: str, base_ubp: int
) -> list[OwnedStack]:
    """Все стопки игрока (карта, звезда) с quantity > 0 в этом UBP-тире вселенной,
    отсортированные по id карты, затем по звезде. Одна и та же карта на разных звёздах
    (например, остались 1★ дубли и уже смёржена 2★) — это две отдельные стопки, каждая
    доступна для распыления/слияния независимо. Список принципиально небольшой (инвентарь
    одного игрока в одном тире), поэтому без пагинации на уровне SQL — см. правило 7,
    оно про большие общие списки, а не про срез одного игрока."""
    result = await session.execute(
        select(Card, UserCard.stars, UserCard.quantity)
        .join(UserCard, UserCard.card_id == Card.id)
        .where(
            Card.universe_code == universe_code,
            Card.base_ubp == base_ubp,
            UserCard.user_id == user_id,
            UserCard.quantity > 0,
        )
        .order_by(Card.external_id, UserCard.stars)
    )
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in result.all()]


async def list_owned_universes(session: AsyncSession, user_id: int) -> list[tuple[str, str]]:
    """(код, название) вселенных, где у игрока есть хотя бы одна карта (quantity > 0) —
    для Mini App (см. TODO, Этап 12): в отличие от `User.universe_selected` (одна текущая
    вселенная для крутки), коллекция может охватывать несколько вселенных сразу, если
    игрок переключался между ними. Джойним Universe сразу, а не отдельным запросом за
    названиями (правило 3) — локальный импорт из-за кросс-доменной модели."""
    from bot.db.models.universe import Universe

    result = await session.execute(
        select(Card.universe_code, Universe.title)
        .join(UserCard, UserCard.card_id == Card.id)
        .join(Universe, Universe.code == Card.universe_code)
        .where(UserCard.user_id == user_id, UserCard.quantity > 0, Universe.is_event.is_(False))
        .distinct()
        .order_by(Universe.title)
    )
    return [(code, title) for code, title in result.all()]


async def list_owned_stacks_in_universe(session: AsyncSession, *, user_id: int, universe_code: str) -> list[OwnedStack]:
    """Как list_owned_stacks_in_tier, но без фильтра по тиру — вся коллекция игрока в
    вселенной разом (для Mini App, где нет постраничной навигации бота по тирам)."""
    result = await session.execute(
        select(Card, UserCard.stars, UserCard.quantity)
        .join(UserCard, UserCard.card_id == Card.id)
        .where(Card.universe_code == universe_code, UserCard.user_id == user_id, UserCard.quantity > 0, Card.is_celestial.is_(False), Card.is_divine.is_(False))
        .order_by(Card.base_ubp.desc(), Card.external_id, UserCard.stars)
    )
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in result.all()]


async def list_owned_stacks_in_event_universes(session: AsyncSession, user_id: int) -> list[OwnedStack]:
    """Как list_owned_stacks_in_universe, но сразу по ВСЕМ вселенным с `is_event=True` —
    единая категория "Ивенты" в коллекции (бот и Mini App, см. CLAUDE.md, "Ивенты").
    Ивент-карты остаются в коллекции навсегда, даже если сам ивент уже выключен, и могут
    быть из разных ивентов — поэтому агрегация по флагу, а не по одному конкретному коду
    вселенной. Локальный импорт Universe — та же причина, что у list_owned_universes выше."""
    from bot.db.models.universe import Universe

    result = await session.execute(
        select(Card, UserCard.stars, UserCard.quantity)
        .join(UserCard, UserCard.card_id == Card.id)
        .join(Universe, Universe.code == Card.universe_code)
        .where(Universe.is_event.is_(True), UserCard.user_id == user_id, UserCard.quantity > 0)
        .order_by(Card.external_id, UserCard.stars)
    )
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in result.all()]


async def list_owned_stacks_in_universe_page(
    session: AsyncSession,
    *,
    user_id: int,
    universe_code: str,
    offset: int,
    limit: int,
    relic_stars: int,
    search: str | None = None,
    tier: int | None = None,
) -> tuple[list[OwnedStack], bool]:
    """Постраничная версия list_owned_stacks_in_universe — для Mini App (см. CLAUDE.md,
    "Долгая загрузка карт"): игрок листает вниз, каждая порция — отдельный запрос, а не вся
    коллекция сразу. `LIMIT limit+1` вместо отдельного COUNT-запроса — если пришло на одну
    строку больше запрошенного, значит есть ещё, лишняя строка обрезается и превращается в
    has_more=True (правило 3 — минимум запросов). search/tier — тот же фильтр, что раньше
    делал фронтенд на уже загруженном массиве, теперь на стороне SQL, иначе поиск видел бы
    только то, что успело подгрузиться.

    В отличие от непостраничной версии, включает реликвии вселенной (сначала божественные,
    потом небесные, потом обычные тиры) — см. `_owned_with_relics_stmt`."""
    stmt, stars_col = _owned_with_relics_stmt(user_id=user_id, universe_code=universe_code, relic_stars=relic_stars)
    if search:
        stmt = stmt.where(Card.name.ilike(f"%{search}%"))
    if tier is not None:
        stmt = stmt.where(Card.base_ubp == tier)
    stmt = stmt.order_by(
        Card.is_divine.desc(), Card.is_celestial.desc(), Card.base_ubp.desc(), Card.external_id, stars_col
    ).offset(offset).limit(limit + 1)

    result = await session.execute(stmt)
    rows = result.all()
    has_more = len(rows) > limit
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in rows[:limit]], has_more


def _owned_with_relics_stmt(*, user_id: int, universe_code: str, relic_stars: int):
    """Стопки игрока во вселенной ВМЕСТЕ с реликвиями (см. CLAUDE.md, "Реликвии в коллекции").

    Небесная карта берётся НЕ из `user_cards`, а из `celestial_ownerships` (текущий владелец):
    при потере карты (бой/отказ/таймаут) строка инвентаря не переезжает — у старого
    владельца она остаётся, у нового её нет. Поэтому для небесных инвентарь не джойнится
    вовсе, звёзды/количество — константы (`relic_stars`, 1 копия). Божественные — обычные
    строки инвентаря (выдаются навсегда, не переходят). `relic_stars` — параметром, а не
    импортом из config: репозитории конфиг сами не читают.

    Возвращает (statement, выражение звёзд) — второе нужно вызывающему для ORDER BY."""
    from bot.db.models.celestial_ownership import CelestialOwnership

    owns_celestial = exists().where(CelestialOwnership.card_id == Card.id, CelestialOwnership.owner_id == user_id)
    stars_col = case((Card.is_celestial, literal(relic_stars)), else_=UserCard.stars)
    qty_col = case((Card.is_celestial, literal(1)), else_=UserCard.quantity)
    stmt = (
        select(Card, stars_col, qty_col)
        .outerjoin(
            UserCard,
            (UserCard.card_id == Card.id) & (UserCard.user_id == user_id) & Card.is_celestial.is_(False),
        )
        .where(
            Card.universe_code == universe_code,
            or_(and_(Card.is_celestial, owns_celestial), and_(Card.is_celestial.is_(False), UserCard.quantity > 0)),
        )
    )
    return stmt, stars_col


async def list_owned_relic_stacks(
    session: AsyncSession, *, user_id: int, universe_code: str, divine: bool, relic_stars: int
) -> list[OwnedStack]:
    """Реликвии игрока во вселенной для бота: `divine=True` — божественные, иначе небесные
    (текущее владение, см. `_owned_with_relics_stmt`)."""
    stmt, stars_col = _owned_with_relics_stmt(user_id=user_id, universe_code=universe_code, relic_stars=relic_stars)
    kind = Card.is_divine if divine else Card.is_celestial
    stmt = stmt.where(kind.is_(True)).order_by(Card.base_ubp.desc(), Card.external_id, stars_col)
    result = await session.execute(stmt)
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in result.all()]


async def list_owned_stacks_in_event_universes_page(
    session: AsyncSession,
    *,
    user_id: int,
    offset: int,
    limit: int,
    search: str | None = None,
    tier: int | None = None,
) -> tuple[list[OwnedStack], bool]:
    """Постраничная версия list_owned_stacks_in_event_universes — см.
    list_owned_stacks_in_universe_page, тот же LIMIT limit+1 приём."""
    from bot.db.models.universe import Universe

    stmt = (
        select(Card, UserCard.stars, UserCard.quantity)
        .join(UserCard, UserCard.card_id == Card.id)
        .join(Universe, Universe.code == Card.universe_code)
        .where(Universe.is_event.is_(True), UserCard.user_id == user_id, UserCard.quantity > 0)
    )
    if search:
        stmt = stmt.where(Card.name.ilike(f"%{search}%"))
    if tier is not None:
        stmt = stmt.where(Card.base_ubp == tier)
    stmt = stmt.order_by(Card.external_id, UserCard.stars).offset(offset).limit(limit + 1)

    result = await session.execute(stmt)
    rows = result.all()
    has_more = len(rows) > limit
    return [OwnedStack(card=card, stars=stars, quantity=qty) for card, stars, qty in rows[:limit]], has_more


@dataclass
class UniverseProgress:
    code: str
    title: str
    owned: int
    total: int

    @property
    def percent(self) -> int:
        return round(100 * self.owned / self.total) if self.total else 0


async def get_universe_progress(session: AsyncSession, user_id: int) -> list[UniverseProgress]:
    """Живая агрегация (не денормализованная колонка — тот же принцип, что и UBP клана,
    см. CLAUDE.md): для каждой вселенной — сколько УНИКАЛЬНЫХ персонажей у игрока есть
    хотя бы 1 копия, из скольких существует всего. LEFT JOIN, чтобы вселенные без единой
    карты игрока тоже попали в список (owned=0), а не выпали из GROUP BY."""
    from bot.db.models.universe import Universe

    owned_card_id = case((UserCard.quantity > 0, Card.id), else_=None)
    result = await session.execute(
        select(
            Universe.code,
            Universe.title,
            func.count(func.distinct(owned_card_id)),
            func.count(func.distinct(Card.id)),
        )
        .select_from(Universe)
        .join(Card, (Card.universe_code == Universe.code) & Card.is_celestial.is_(False) & Card.is_divine.is_(False))
        .outerjoin(UserCard, (UserCard.card_id == Card.id) & (UserCard.user_id == user_id))
        .group_by(Universe.code, Universe.title)
        .order_by(Universe.title)
    )
    return [
        UniverseProgress(code=code, title=title, owned=owned, total=total)
        for code, title, owned, total in result.all()
    ]


async def decrement_by(session: AsyncSession, *, user_id: int, card_id: int, stars: int, amount: int) -> bool:
    """Атомарно списывает `amount` из стопки, только если хватает. True — списали,
    False — не хватило (ничего не изменилось). Не коммитит."""
    result = await session.execute(
        text(
            """
            UPDATE user_cards
            SET quantity = quantity - :amount
            WHERE user_id = :user_id AND card_id = :card_id AND stars = :stars AND quantity >= :amount
            RETURNING quantity
            """
        ),
        {"user_id": user_id, "card_id": card_id, "stars": stars, "amount": amount},
    )
    return result.scalar_one_or_none() is not None


_DECREMENT_TO_TARGET_SQL = text(
    """
    WITH cur AS (
        SELECT quantity FROM user_cards
        WHERE user_id = :user_id AND card_id = :card_id AND stars = :stars
        FOR UPDATE
    )
    UPDATE user_cards
    SET quantity = :target
    FROM cur
    WHERE user_cards.user_id = :user_id AND user_cards.card_id = :card_id AND user_cards.stars = :stars
      AND cur.quantity > :target
    RETURNING cur.quantity - :target
    """
)


async def decrement_to(
    session: AsyncSession, *, user_id: int, card_id: int, stars: int, target: int
) -> int | None:
    """Атомарно опускает quantity до `target` (не поднимает). Возвращает, сколько именно
    списали, либо None, если сейчас уже <= target (списывать нечего). Используется
    распылением, где нужно точное количество списанного, чтобы начислить пыль. Не коммитит."""
    result = await session.execute(
        _DECREMENT_TO_TARGET_SQL,
        {"user_id": user_id, "card_id": card_id, "stars": stars, "target": target},
    )
    return result.scalar_one_or_none()


_GRANT_UNIVERSE_COLLECTION_SQL = text(
    """
    INSERT INTO user_cards (user_id, card_id, stars, quantity)
    SELECT :user_id, c.id, 1, 1
    FROM cards c
    WHERE c.universe_code = :universe_code AND NOT c.is_celestial AND NOT c.is_divine
    ON CONFLICT (user_id, card_id, stars) DO NOTHING
    RETURNING card_id
    """
)


async def grant_universe_collection(session: AsyncSession, *, user_id: int, universe_code: str) -> int:
    """Выдаёт по 1 копии 1★ КАЖДОЙ обычной карты вселенной разом — один INSERT...SELECT,
    без Python-цикла по картам (правило 3, см. CLAUDE.md, "Выдача коллекции карт"). Карты,
    которые у игрока уже есть на 1★ (в любом количестве, включая 0 после распыления —
    строка не удаляется, см. add_card), пропускаются через ON CONFLICT DO NOTHING: довыдаёт
    только недостающее, не стакает поверх уже имеющегося. Небесные/божественные карты
    исключены явно — уникальное владение (см. "Небесные карты"), массово не выдаются. Не
    коммитит. Возвращает число реально добавленных карт (0, если выдавать было нечего)."""
    result = await session.execute(_GRANT_UNIVERSE_COLLECTION_SQL, {"user_id": user_id, "universe_code": universe_code})
    return len(result.all())


_DISTILL_ALL_OWNED_SQL = text(
    """
    WITH locked AS (
        -- Небесные/божественные карты (см. CLAUDE.md, "Небесные карты") исключены явно —
        -- они не участвуют в обычной экономике пыли (services/dust.RelicCardError для
        -- точечных вызовов; здесь балк-путь, поэтому фильтр прямо в SQL, не в Python).
        SELECT uc.user_id, uc.card_id, uc.stars, uc.quantity
        FROM user_cards uc
        JOIN cards c ON c.id = uc.card_id
        WHERE uc.user_id = :user_id AND uc.quantity > :target
          AND NOT c.is_celestial AND NOT c.is_divine
        FOR UPDATE OF uc
    ), updated AS (
        UPDATE user_cards uc
        SET quantity = :target
        FROM locked l
        WHERE uc.user_id = l.user_id AND uc.card_id = l.card_id AND uc.stars = l.stars
        RETURNING uc.card_id, uc.stars, (l.quantity - :target) AS dusted_qty
    )
    SELECT COALESCE(
        SUM(updated.dusted_qty * (c.base_ubp / :divisor) * POWER(:copies, updated.stars - 1))::bigint,
        0
    )
    FROM updated
    JOIN cards c ON c.id = updated.card_id
    """
)


async def distill_all_owned(session: AsyncSession, *, user_id: int, target: int, divisor: int, copies: int) -> int:
    """Балк-распыление ВСЕЙ коллекции игрока (все вселенные + ивент-карты) одним атомарным
    запросом — без Python-цикла по стопкам (правило 3, см. CLAUDE.md). `target` — 1
    (оставить дубликаты по 1 копии) или 0 (распылить под ноль). `divisor`/`copies` —
    DUST_DIVISOR/MERGE_COPIES_REQUIRED из config.game, переданные вызывающим сервисом
    (репозиторий формулу пыли не знает, как и остальные repositories/*). Не коммитит.
    Возвращает суммарную начисленную пыль (0, если распылять было нечего — не ошибка)."""
    result = await session.execute(
        _DISTILL_ALL_OWNED_SQL,
        {"user_id": user_id, "target": target, "divisor": divisor, "copies": copies},
    )
    return result.scalar_one()
