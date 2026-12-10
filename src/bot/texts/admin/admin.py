from __future__ import annotations

ADMIN_MENU = "🛠 <b>Админ-панель</b>"
BTN_ADMIN_TECH_MODE = "🛠 Техрежим: {status}"
BTN_ADMIN_STATS = "📊 Статистика"
BTN_ADMIN_FIND_PLAYER = "🔍 Найти игрока"
BTN_ADMIN_SEASON = "🗓 Сезон"
BTN_ADMIN_PROMO = "🎟 Промокоды"
BTN_ADMIN_REFERRAL = "🔗 Рефералы"
BTN_ADMIN_BROADCAST = "📣 Рассылка"
BTN_ADMIN_MASS_GRANT = "🎁 Выдать всем"
BTN_ADMIN_DELETE_ACCOUNT = "🗑 Удалить аккаунт"
BTN_ADMIN_MANAGE_ADMINS = "👑 Админы"
BTN_ADMIN_WIPE = "💣 Обнулить БД"
BTN_ADMIN_EVENTS = "🎉 Ивенты"
BTN_ADMIN_UNIVERSES = "🌍 Вселенные"

TECH_MODE_ENABLED = "🛠 Техрежим включён."
TECH_MODE_DISABLED = "✅ Техрежим выключен."

STATS_SCREEN = (
    "📊 <b>Статистика</b>\n\n"
    "👥 Игроков всего: <b>{total_users}</b>\n"
    "🟢 Онлайн (24ч): <b>{online_users}</b>\n\n"
    "💎 Донатов: <b>{payments_count}</b> шт. на <b>{payments_rub}</b>₽\n\n"
    "🖥 CPU: {cpu_percent:.0f}%\n"
    "🧠 RAM: {ram_used_mb}/{ram_total_mb} МБ ({ram_percent:.0f}%)\n"
    "💾 Диск: {disk_used_gb:.1f}/{disk_total_gb:.1f} ГБ ({disk_percent:.0f}%)"
)

FIND_PLAYER_PROMPT = "Введите username (с @ или без) или id игрока."
FIND_PLAYER_NOT_FOUND = "Игрок не найден."
ACTION_CANCELLED = "Отменено."

PLAYER_CARD = (
    "👤 <b>{name}</b> (id <code>{id}</code>{username})\n\n"
    "UBP сезона: {ubp_season}\n"
    "UBP всего: {ubp_total}\n"
    "Пыль: {dust}\n"
    "Коины: {coins}\n"
    "Клан: {clan}\n"
    "Статус: {status}"
)
STATUS_BANNED = "⛔️ Забанен"
STATUS_ACTIVE = "Активен"
NO_CLAN = "—"

BTN_GIVE_DUST = "✨ Выдать пыль"
BTN_GIVE_COINS = "💎 Выдать коины"
BTN_GIVE_CARD = "🃏 Выдать карточку"
BTN_GIVE_CARD_ALL = "🃏 Выдать всю вселенную"
BTN_GIVE_TICKET_CAP_SEASONAL = "🗓 Выдать сезон. слот капа"
BTN_GIVE_TICKET_CAP_PERMANENT = "♾ Выдать перм. слот капа"
BTN_GIVE_BATTLE_PASS = "🎫 Выдать Battle Pass"
BTN_GIVE_SUBSCRIPTION = "⭐ Выдать подписку"
BTN_BAN = "⛔️ Забанить"
BTN_UNBAN = "✅ Разбанить"
BTN_FIND_ANOTHER = "🔍 Другой игрок"
BTN_ADMIN_PAGE_PREV = "◀️"
BTN_ADMIN_PAGE_NEXT = "▶️"

GIVE_DUST_PROMPT = "Сколько пыли выдать?"
GIVE_COINS_PROMPT = "Сколько коинов выдать?"
GIVE_TICKET_CAP_SEASONAL_PROMPT = "Сколько сезонных слотов капа выдать?"
GIVE_TICKET_CAP_PERMANENT_PROMPT = "Сколько перманентных слотов капа выдать?"
GIVE_TICKET_CAP_NO_SEASON = "Сейчас нет активного сезона — сезонный слот выдавать не за что."
GIVE_SUBSCRIPTION_PROMPT = "На сколько дней выдать подписку?"
GIVE_SUBSCRIPTION_DONE = "✅ Подписка игроку {name} продлена на {days} дней, до {until}."
GIVE_BATTLE_PASS_DONE = "✅ Battle Pass (премиум-ветка) выдан игроку {name}."
GIVE_BATTLE_PASS_ALREADY = "У игрока уже есть премиум-ветка Battle Pass в этом сезоне."
GIVE_BATTLE_PASS_NO_SEASON = "Сейчас нет активного сезона — Battle Pass выдавать не за что."

# Выдача карточки — вселенная и карта выбираются кнопками (см. handlers/admin/admin.py),
# текстом вводятся только звёзды и количество на последнем шаге.
GIVE_CARD_PICK_UNIVERSE = "🃏 Выберите вселенную:"
GIVE_CARD_PICK_CARD = "🃏 {universe} — выберите карту (стр. {page}/{total_pages}):"
GIVE_CARD_PROMPT = (
    "🃏 «{card_name}»\n\n"
    "Введите звёзды и количество через пробел, например: <code>1 3</code>.\n"
    "Отрицательное количество — забрать."
)
GIVE_AMOUNT_INVALID = "Нужно целое число больше 0."
GIVE_CARD_INVALID = "Формат: звёзды количество — оба целые числа, звёзды > 0, количество ≠ 0."
GIVE_CARD_NOT_FOUND = "Карта с таким id не найдена."
GIVE_CARD_NOT_ENOUGH = "У игрока нет столько копий этой карты на этой звезде — нечего забирать."

GIVE_DUST_DONE = "✅ Выдано {amount} пыли игроку {name}."
GIVE_COINS_DONE = "✅ Выдано {amount} коинов игроку {name}."
GIVE_TICKET_CAP_SEASONAL_DONE = "✅ Выдано {amount} сезонных слотов капа игроку {name}. Новый бонус: +{bonus}."
GIVE_TICKET_CAP_PERMANENT_DONE = "✅ Выдано {amount} перманентных слотов капа игроку {name}. Новый бонус: +{bonus}."
GIVE_CARD_DONE = "✅ Выдана карта «{card_name}» {stars}★ x{qty} игроку {name}."
GIVE_CARD_REVOKED = "✅ Забрана карта «{card_name}» {stars}★ x{qty} у игрока {name}."

# --- Выдать всю коллекцию вселенной разом (2026-09-21) — 1 копия/1★ каждой обычной карты,
# небесные/божественные исключены (уникальное владение, не выдаются массово, см. CLAUDE.md,
# "Небесные карты"). Карты, которые у игрока уже есть на 1★ (в любом количестве, включая 0
# после распыления), пропускаются — довыдаёт только недостающее, не стакает поверх имеющегося.
GIVE_CARD_ALL_CONFIRM = "🃏 Выдать по 1 копии 1★ КАЖДОЙ обычной карты вселенной «{universe}» игроку {name}?"
GIVE_CARD_ALL_DONE = "✅ Выдано {count} новых карт (1★, по 1 копии) из вселенной «{universe}» игроку {name}."
GIVE_CARD_ALL_EMPTY = "У игрока уже есть все карты этой вселенной на 1★ — выдавать нечего."
BAN_DONE = "⛔️ {name} забанен."
UNBAN_DONE = "✅ {name} разбанен."

# --- Сезон ---
SEASON_SCREEN = (
    "🗓 <b>Сезон</b>\n\n"
    "Текущая версия: <b>{version}</b>\n"
    "Начат: {started_at}"
)
SEASON_NONE = "🗓 <b>Сезон</b>\n\nАктивного сезона нет."
BTN_SEASON_NEW = "🔄 Новый сезон (сброс UBP)"
BTN_SEASON_BUMP_VERSION = "🔢 Сменить версию (без сброса)"
SEASON_NEW_PROMPT = (
    "Введите версию НОВОГО сезона (например 1.1, до 16 символов). "
    "Обнулит UBP сезона всем игрокам и раздаст награды топ-10."
)
SEASON_BUMP_PROMPT = "Введите новую версию (например 1.0.1) — сезон НЕ обнулится."
SEASON_VERSION_INVALID = "Версия должна быть непустой строкой до 16 символов."
SEASON_NEW_CONFIRM = (
    "Точно начать новый сезон «{version}»? UBP сезона обнулится у ВСЕХ игроков, топ-10 "
    "КАЖДОЙ вселенной получит награду."
)
BTN_CONFIRM = "✅ Подтвердить"
SEASON_NEW_DONE = "✅ Новый сезон «{version}» начат. Наград выдано: {count}."
SEASON_BUMP_DONE = "✅ Версия обновлена: {version}."

# Уведомления игрокам о смене сезона (см. handlers/admin/season.py) — объявление всем +
# отдельное персональное уведомление топ-10 КАЖДОЙ вселенной с их местом и наградой (см.
# CLAUDE.md, "Топ по вселенной" — общего топа по всем вселенным разом больше нет).
SEASON_CHANGE_BROADCAST = (
    "🏆 Сезон завершён! Начался новый сезон «{version}» — UBP сезона обнулён у всех, "
    "круткам открыт свежий старт. Топ-10 каждой вселенной получил награду."
)
SEASON_TOP_REWARD_NOTIFY = (
    "🏆 Сезон завершён! В топе вселенной «{universe}» ты занял {place} место с {ubp_season} "
    "UBP и получил {coins} коинов.\n\nНачался новый сезон «{version}» — удачи!"
)

# --- Промокоды ---
PROMO_SCREEN = "🎟 <b>Промокоды</b> — всего: {count}\n\n{lines}"
PROMO_SCREEN_EMPTY = "Пока ни одного не создано."
PROMO_LINE_ACTIVE = "✅"
PROMO_LINE_INACTIVE = "❌"
PROMO_LINE_USES = " ({used}/{max_uses})"
BTN_PROMO_CREATE = "➕ Создать промокод"
PROMO_CREATE_PROMPT = (
    "Введите промокод одной строкой:\n"
    "<code>КОД [sponsor] [uses|time|users] МАКС_ИСП/ЧАСОВ/USERNAME НАГРАДА1:КОЛ НАГРАДА2:КОЛ ...</code>\n\n"
    "<code>sponsor</code> — необязательно: только спонсоры (участники спонсорского чата BTF).\n"
    "Типы: <code>uses</code> — лимит активаций, <code>time</code> — часов действия, "
    "<code>users</code> — список username через запятую (без пробелов).\n"
    "Награды (можно несколько, через пробел): <code>tickets</code> 🎫, <code>coins</code> 💎, "
    "<code>dust</code> ✨. Количество может быть отрицательным — спишет (не уйдёт ниже 0).\n\n"
    "Примеры:\n"
    "<code>WELCOME uses 50 coins:1000 tickets:5</code>\n"
    "  → 50 использований, коины + тикеты\n"
    "<code>EVENT2026 time 24 dust:200 coins:500</code>\n"
    "  → действует 24 часа, пыль + коины\n"
    "<code>PENALTY uses 999 tickets:-500</code>\n"
    "  → отнять 500 тикетов (не уйдёт ниже 0)\n"
    "<code>VIP150 sponsor uses 999 coins:5000</code>\n"
    "  → только для спонсоров"
)
PROMO_CREATE_INVALID = "Не разобрал формат — см. подсказку выше."
PROMO_CREATE_TAKEN = "Такой код уже существует."
PROMO_CREATE_DONE = "✅ Промокод «{code}» создан."

# --- Детальный экран промокода (тап по коду из списка) — активировать/деактивировать/
# удалить, тот же паттерн "список -> карточка одного элемента", что у реферальных кампаний.
PROMO_DETAIL = (
    "🎟 <b>Промокод <code>{code}</code></b>\n\n"
    "Статус: {status}\n"
    "Награда: {reward}\n"
    "{uses_line}"
    "{sponsor_line}"
)
PROMO_DETAIL_SPONSOR_LINE = "💎 Только спонсоры (участники спонсорского чата)\n"
PROMO_DETAIL_STATUS_ACTIVE = "✅ Активен"
PROMO_DETAIL_STATUS_INACTIVE = "❌ Неактивен"
PROMO_DETAIL_USES_LINE = "Использований: {used}/{max_uses}\n"
BTN_PROMO_DEACTIVATE = "❌ Деактивировать"
BTN_PROMO_ACTIVATE = "✅ Активировать"
BTN_PROMO_DELETE = "🗑 Удалить"
PROMO_DEACTIVATE_DONE = "❌ Промокод «{code}» деактивирован."
PROMO_ACTIVATE_DONE = "✅ Промокод «{code}» снова активен."
PROMO_DELETE_CONFIRM = "⚠️ Точно удалить промокод «{code}»? Это необратимо — история активаций тоже удалится."
PROMO_DELETE_DONE = "🗑 Промокод «{code}» удалён."

# --- Активация промокода (игрок) ---
PROMO_REDEEM_PROMPT = "Введите промокод."
PROMO_NOT_FOUND = "Промокод не найден."
PROMO_DEACTIVATED = "Этот промокод деактивирован администратором."
PROMO_EXPIRED = "Срок действия промокода истёк."
PROMO_NOT_ALLOWED = "Этот промокод не для вас."
PROMO_SPONSOR_ONLY = "💎 Этот промокод — только для спонсоров: участников нашего спонсорского чата."
PROMO_SPONSOR_CHECK_FAILED = "⏳ Не получилось проверить спонсорство. Попробуйте через минуту."
PROMO_USES_EXHAUSTED = "Промокод исчерпан."
PROMO_ALREADY_REDEEMED = "Вы уже активировали этот промокод."
PROMO_REDEEM_DONE = "✅ Промокод активирован! Получено: {dust} пыли, {coins} коинов, {tickets} тикетов."

# --- Рефералы: список кампаний -> кнопка с названием -> детальная статистика ---
REFERRAL_SCREEN = "🔗 <b>Реферальные ссылки</b>"
REFERRAL_CHOOSE = "Выбери кампанию:"
REFERRAL_EMPTY = "Ссылок пока нет."
BTN_REFERRAL_CREATE = "➕ Создать ссылку"
REFERRAL_CREATE_PROMPT = "Введите название кампании (латиница/цифры/подчёркивания, до 32 симв.)."
REFERRAL_CREATE_INVALID = "Только латиница, цифры и подчёркивания, до 32 символов."
REFERRAL_CREATE_TAKEN = "Кампания с таким названием уже существует."
REFERRAL_CREATE_DONE = "✅ Ссылка создана:\n{url}"

REFERRAL_DETAIL_SCREEN = (
    "🔗 <b>Кампания «{code}»</b>\n\n"
    "<code>{url}</code>\n\n"
    "<b>Перешло:</b> {visited}\n"
    "<b>Играет:</b> {playing}\n"
    "<b>Подписок куплено:</b> {subscriptions_bought}\n"
    "<b>Battle Pass куплено:</b> {battle_passes_bought}\n\n"
    "💰 <b>Донат:</b> {donated_coins}₽"
)
REFERRAL_DETAIL_NOT_FOUND = "Кампания не найдена — возможно, экран устарел."

# --- Рассылка ---
BROADCAST_PROMPT = "Введите текст рассылки (уйдёт всем игрокам)."
BROADCAST_CONFIRM = "Разослать это сообщение ВСЕМ игрокам ({count} чел.)?\n\n---\n{text}"
BROADCAST_STARTED = "📣 Рассылка начата в фоне: {count} получателей."
BROADCAST_DONE = "📣 Рассылка «{preview}» завершена: доставлено {sent}, не доставлено {failed}."

# --- Массовые выдачи ---
MASS_GRANT_SCREEN = "🎁 <b>Выдать всем игрокам</b>"
BTN_MASS_GRANT_DUST = "✨ Пыль"
BTN_MASS_GRANT_COINS = "💎 Коины"
BTN_MASS_GRANT_TICKETS = "🎫 Тикеты"
MASS_GRANT_AMOUNT_PROMPT = "Сколько {currency} выдать КАЖДОМУ игроку?"
MASS_GRANT_CONFIRM = "Выдать {amount} {currency} ВСЕМ игрокам ({count} чел.)?"
MASS_GRANT_DONE = "✅ Выдано {amount} {currency} игрокам: {count} чел."
CURRENCY_DUST = "пыли"
CURRENCY_COINS = "коинов"
CURRENCY_TICKETS = "тикетов"

# --- Удаление аккаунта ---
DELETE_ACCOUNT_PROMPT = "Введите username или id игрока для полного удаления."
DELETE_ACCOUNT_CONFIRM = (
    "⚠️ Точно ПОЛНОСТЬЮ удалить аккаунт {name} (id {id})? Это необратимо и сотрёт все "
    "данные игрока (карточки, прогресс, кланы, платежи, транзакции)."
)
DELETE_ACCOUNT_OWNER_BLOCKED = (
    "{name} — владелец клана «{clan_name}». Сначала передайте клан другому участнику "
    "или распустите клан (если он там один)."
)
DELETE_ACCOUNT_DONE = "🗑 Аккаунт {name} (id {id}) удалён."

# --- Управление админами (только для супер-админов из ADMIN_IDS) ---
MANAGE_ADMINS_HEADER = "👑 <b>Администраторы</b>\n\nСупер-админы (ADMIN_IDS в .env) сюда не входят.\n\n"
MANAGE_ADMINS_LINE = "• {name} (id <code>{id}</code>{username})\n"
MANAGE_ADMINS_EMPTY = "Пока нет ни одного дополнительного админа."
BTN_MANAGE_FIND_PLAYER = "🔍 Найти игрока"
MANAGE_FIND_PLAYER_PROMPT = "Введите username (с @ или без) или id игрока."

MANAGE_ADMIN_CARD = "👤 <b>{name}</b> (id <code>{id}</code>{username})\n\n<b>Права админа:</b> {status}"
BTN_GRANT_ADMIN = "👑 Выдать админку"
BTN_REVOKE_ADMIN = "❌ Забрать админку"

ADMIN_GRANTED = "✅ {name} теперь администратор."
ADMIN_REVOKED = "❌ У {name} забраны права администратора."
NOTIFY_ADMIN_GRANTED = "👑 Вам выданы права администратора. Откройте /admin."
NOTIFY_ADMIN_REVOKED = "❌ У вас отозваны права администратора."
NOT_SUPER_ADMIN = "Эта функция доступна только главному администратору."

# --- Полное удаление БД (только для супер-админов из ADMIN_IDS) ---
WIPE_CONFIRM_PROMPT = (
    "💣 <b>Полный сброс базы данных</b>\n\n"
    "Это удалит ВСЕ данные ВСЕХ игроков без возможности восстановления: карточки, "
    "прогресс, кланы, платежи, транзакции — всё. Бот перезапустится с чистого листа.\n\n"
    "Нажмите «Подтвердить» ещё раз в течение 30 секунд, чтобы выполнить сброс."
)
WIPE_CONFIRM_EXPIRED = "Время подтверждения истекло. Начните заново."
WIPE_DONE = "💣 База данных полностью очищена. Бот работает с чистого листа."
WIPE_DONE_BROADCAST = "💣 База данных полностью очищена администратором @{name}."

# --- Ивенты (доступно любому админу) ---
EVENTS_HEADER = (
    "🎉 <b>Ивенты</b>\n\n"
    "Активен максимум один ивент одновременно. Пока ивент активен — у каждой крутки есть "
    "{chance:.2f}% шанс получить ивент-карту (7000 UBP) вместо обычной.\n\n"
)
EVENT_STATUS_LINE = "{icon} {title}\n"
EVENT_ACTIVE_ICON = "🟢"
EVENT_INACTIVE_ICON = "⚪"
BTN_EVENT_ACTIVATE_PREFIX = "▶️ Включить: "
BTN_EVENT_DEACTIVATE_PREFIX = "⏹ Выключить: "
EVENT_TOGGLED_ON = "✅ Ивент «{title}» включён."
EVENT_TOGGLED_OFF = "❌ Ивент «{title}» выключен."
UNIVERSES_HEADER = (
    "🌍 <b>Вселенные</b>\n\n"
    "Выключенную вселенную нельзя выбрать для крутки, её карты не выпадают. Карты, которые у игроков "
    "уже есть, остаются в коллекции.\n"
    "Новая вселенная после загрузки карт выключена — включи, когда будешь готов к анонсу "
    "(рассылку сделай сам через «📢 Рассылка» или пост).\n\n"
)
UNIVERSE_STATUS_LINE = "{icon} <b>{title}</b> — {cards} карт\n"
BTN_UNIVERSE_ACTIVATE_PREFIX = "▶️ Включить: "
BTN_UNIVERSE_DEACTIVATE_PREFIX = "⏹ Выключить: "
UNIVERSE_TOGGLED_ON = "✅ «{title}» включена — её уже можно выбрать и крутить."
UNIVERSE_TOGGLED_OFF = "❌ «{title}» выключена."
EVENT_START_BROADCAST = "🎉 Стартовал ивент «{title}»! Крутите — у каждой крутки есть шанс получить редкую ивент-карту."
