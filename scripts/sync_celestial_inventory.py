"""Разово приводит инвентарь небесных карт к `celestial_ownerships`: 1 копия у текущего
владельца, 0 у всех остальных. Нужен один раз после деплоя фикса 2026-12-09 — до него
при потере карты (бой/отказ/таймаут) строка `user_cards` оставалась у проигравшего, а
победитель карту в инвентаре не получал. Дальше переход владения синхронизирует
инвентарь сам (`services/celestial._transfer_after_loss`), скрипт безопасно перезапускать.

Без --confirm считает изменения и откатывает транзакцию.

Запуск (внутри контейнера бота):
    python scripts/sync_celestial_inventory.py [--confirm]
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from bot.config.game import CELESTIAL_CARD_STARS  # noqa: E402
from bot.config.settings import get_settings  # noqa: E402
from bot.db.repositories.celestial import sync_celestial_holders  # noqa: E402
from bot.db.session import make_engine, make_session_factory  # noqa: E402

log = logging.getLogger("sync_celestial_inventory")


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--confirm", action="store_true", help="Без флага — только предпросмотр")
    args = parser.parse_args()

    engine = make_engine(get_settings())
    async with make_session_factory(engine)() as session:
        dropped, granted = await sync_celestial_holders(session, stars=CELESTIAL_CARD_STARS)
        log.info("Обнулено у бывших владельцев: %s, выдано/исправлено текущим: %s", dropped, granted)
        if args.confirm:
            await session.commit()
            log.info("Записано.")
        else:
            await session.rollback()
            log.info("Предпросмотр — ничего не изменено. Запустите с --confirm.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
