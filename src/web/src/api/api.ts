import { getInitData } from '../telegram'

const API_BASE = '/api'

/** Текст ошибки для тоста: `detail` FastAPI, иначе код ответа. */
async function errorText(response: Response): Promise<string> {
	try {
		const data = await response.json()
		if (typeof data.detail === 'string') return data.detail
	} catch {
		/* не JSON */
	}
	return `Ошибка ${response.status}`
}

export async function apiFetch<T>(path: string): Promise<T> {
	const response = await fetch(`${API_BASE}${path}`, {
		headers: { 'X-Telegram-Init-Data': getInitData() },
	})
	if (!response.ok) {
		throw new Error(await errorText(response))
	}
	return response.json() as Promise<T>
}

// Первый write-запрос Mini App (см. CLAUDE.md, "Mini App") — используется только для
// /battle-pass/claim, остальной API по-прежнему read-only через apiFetch выше.
export async function apiPost<T>(path: string, body: unknown): Promise<T> {
	const response = await fetch(`${API_BASE}${path}`, {
		method: 'POST',
		headers: {
			'X-Telegram-Init-Data': getInitData(),
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(body),
	})
	if (!response.ok) {
		throw new Error(await errorText(response))
	}
	return response.json() as Promise<T>
}

export interface Profile {
	id: number
	display_name: string | null
	universe_selected: string | null
	ubp_season: number
	ubp_total: number
	dust: number
	coins: number
	tickets: number
	ticket_cap: number
	is_admin: boolean
	is_super_admin: boolean
}

export interface Universe {
	code: string
	title: string
}

export interface CardStack {
	card_id: number
	external_id: string
	name: string
	description: string | null
	base_ubp: number
	stars: number
	quantity: number
	image_url: string
	image_full?: string
	is_celestial?: boolean
	is_divine?: boolean
}

export interface CardStackPage {
	items: CardStack[]
	has_more: boolean
}

export interface CollectionQuery {
	offset?: number
	limit?: number
	search?: string
	tier?: number
}

export interface UniverseProgress {
	code: string
	title: string
	owned: number
	total: number
	percent: number
}

export interface BattlePassLevel {
	level: number
	free_dust: number
	free_tickets: number
	premium_dust: number
	premium_tickets: number
	premium_coins: number
	unlocked: boolean
	free_claimed: boolean
	premium_claimed: boolean
}

export interface BattlePassPage {
	entries: BattlePassLevel[]
	page: number
	total_pages: number
	current_level: number
	is_premium: boolean
	progress: number
	level_floor: number
	level_ceiling: number
	claimed_free_level: number
	claimed_premium_level: number
}

export interface BattlePassClaimResult {
	dust: number
	tickets: number
	coins: number
}

export interface BattlePassClaimAllResult {
	dust: number
	tickets: number
	coins: number
	count: number
	page: number
}

export function fetchProfile(): Promise<Profile> {
	return apiFetch<Profile>('/me')
}

export function fetchUniverses(): Promise<Universe[]> {
	return apiFetch<Universe[]>('/universes')
}

// Пагинация вместо загрузки всей коллекции разом (см. CLAUDE.md, "Долгая загрузка карт в
// Mini App") — offset/limit/search/tier уходят на сервер, а не фильтруют уже загруженный
// массив на клиенте, иначе поиск не находил бы карты, которые ещё не подгрузились.
function collectionQueryString(query: CollectionQuery): string {
	const params = new URLSearchParams()
	if (query.offset) params.set('offset', String(query.offset))
	if (query.limit) params.set('limit', String(query.limit))
	if (query.search) params.set('search', query.search)
	if (query.tier !== undefined) params.set('tier', String(query.tier))
	const qs = params.toString()
	return qs ? `?${qs}` : ''
}

export function fetchCollection(
	universeCode: string,
	query: CollectionQuery = {},
): Promise<CardStackPage> {
	return apiFetch<CardStackPage>(
		`/collection/${encodeURIComponent(universeCode)}${collectionQueryString(query)}`,
	)
}

export function fetchEventCollection(query: CollectionQuery = {}): Promise<CardStackPage> {
	return apiFetch<CardStackPage>(`/collection/events${collectionQueryString(query)}`)
}

export function fetchProgress(): Promise<UniverseProgress[]> {
	return apiFetch<UniverseProgress[]>('/progress')
}

// page=undefined — сервер сам открывает страницу с первым незабранным уровнем (см.
// api/routers/battle_pass.py).
export function fetchBattlePassPage(page?: number): Promise<BattlePassPage> {
	return apiFetch<BattlePassPage>(page === undefined ? '/battle-pass' : `/battle-pass?page=${page}`)
}

// Тап по одной ячейке — забирает только её награду (см. CLAUDE.md, "Сезонный пасс: клейм
// произвольной ячейки"), а не всё накопленное разом.
export function claimBattlePassLevel(
	track: 'free' | 'premium',
	level: number,
): Promise<BattlePassClaimResult> {
	return apiPost<BattlePassClaimResult>('/battle-pass/claim', { track, level })
}

export function claimBattlePassAll(track: 'free' | 'premium'): Promise<BattlePassClaimAllResult> {
	return apiPost<BattlePassClaimAllResult>('/battle-pass/claim-all', { track })
}
