"""«Игрок — спонсор»: состоит ли он сейчас в чате, который BTF отметил как «Спонсоры».

Спрашиваем сам BTF (`GET {SPONSOR_CHECK_URL}/{user_id}`, заголовок X-Internal-Token) по общей
docker-сети `edge`: BTF уже сидит в том чате и смотрит членство у Telegram на каждый запрос —
новый участник чата сразу спонсор, вышедший сразу нет. Боту UAP в том чате быть не нужно.
Тот же модуль — в LBP (`services/sponsor`).
"""
from __future__ import annotations

import logging

import aiohttp

from bot.config.settings import get_settings

log = logging.getLogger(__name__)
_TIMEOUT = aiohttp.ClientTimeout(total=5)


class SponsorCheckUnavailableError(Exception):
    """BTF не ответил или проверка не настроена (нет SPONSOR_API_TOKEN)."""


async def is_sponsor(user_id: int) -> bool:
    settings = get_settings()
    if not settings.sponsor_api_token or not settings.sponsor_check_url:
        raise SponsorCheckUnavailableError
    url = f"{settings.sponsor_check_url.rstrip('/')}/{int(user_id)}"
    try:
        async with aiohttp.ClientSession(timeout=_TIMEOUT) as http:
            async with http.get(url, headers={"X-Internal-Token": settings.sponsor_api_token}) as resp:
                if resp.status != 200:
                    log.warning("Sponsor check HTTP %s for %s", resp.status, user_id)
                    raise SponsorCheckUnavailableError
                return bool((await resp.json()).get("sponsor"))
    except (aiohttp.ClientError, TimeoutError) as exc:
        log.warning("Sponsor check failed for %s: %s", user_id, exc)
        raise SponsorCheckUnavailableError from exc
