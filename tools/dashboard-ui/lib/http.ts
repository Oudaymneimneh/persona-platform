import { getEnv } from "@/lib/env"

export type HttpError = {
	status: number
	message: string
	code?: string
	info?: unknown
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

export async function httpFetch(
	path: string,
	init: RequestInit & { timeoutMs?: number; retries?: number } = {}
) {
	const { PY_BACKEND_URL, API_TOKEN } = getEnv()
	const url = `${PY_BACKEND_URL}${path}`
	const controller = new AbortController()
	const timeout = setTimeout(() => controller.abort(), init.timeoutMs ?? 15000)

	const headers: HeadersInit = {
		"Content-Type": "application/json",
		...(API_TOKEN ? { Authorization: `Bearer ${API_TOKEN}` } : {}),
		...init.headers,
	}

	let attempt = 0
	const max = Math.max(0, init.retries ?? 2)
	let lastErr: unknown

	while (attempt <= max) {
		try {
			const res = await fetch(url, {
				...init,
				headers,
				signal: controller.signal,
			})
			clearTimeout(timeout)
			if (!res.ok) {
				const text = await res.text().catch(() => "")
				const err: HttpError = {
					status: res.status,
					message: text || res.statusText,
				}
				throw err
			}
			return res
		} catch (e) {
			lastErr = e
			if (attempt === max) break
			// backoff: 300ms * 2^attempt
			await sleep(300 * Math.pow(2, attempt))
			attempt++
		}
	}

	throw lastErr
}



