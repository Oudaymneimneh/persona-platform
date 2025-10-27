import { setTimeout as delay } from "timers/promises";

const BASE = process.env.PY_BACKEND_URL!;
const TOKEN = process.env.API_TOKEN;

export class ApiError extends Error {
	status?: number; detail?: unknown;
	constructor(msg:string, status?:number, detail?:unknown){ super(msg); this.status=status; this.detail=detail; }
}

type Opts = { method?: "GET"|"POST"; signal?: AbortSignal; body?: unknown; timeoutMs?: number };

export async function apiFetch(path: string, opts: Opts = {}) {
	if (!BASE) throw new ApiError("PY_BACKEND_URL is not set");
	const url = new URL(path, BASE).toString();
	const controller = new AbortController();
	const timeout = setTimeout(() => controller.abort(), opts.timeoutMs ?? 12_000);
	const headers: Record<string,string> = { "Content-Type": "application/json" };
	if (TOKEN) headers["Authorization"] = `Bearer ${TOKEN}`;

	try {
		const res = await fetch(url, {
			method: opts.method ?? "GET",
			headers,
			body: opts.body ? JSON.stringify(opts.body) : undefined,
			signal: opts.signal ?? controller.signal
		});
		const isJSON = res.headers.get("content-type")?.includes("application/json");
		const data = isJSON ? await res.json() : await res.text();
		if (!res.ok) throw new ApiError(`Upstream ${res.status}`, res.status, data);
		return data;
    } catch (e) {
        // @ts-expect-error optional name property
        if (e?.name === "AbortError") throw new ApiError("Request timed out");
        throw e as unknown;
	} finally {
		clearTimeout(timeout);
	}
}

export async function withRetry<T>(fn:()=>Promise<T>, attempts=3) {
    let n = 0, err: unknown;
	while (n < attempts) {
        try { return await fn(); }
        catch (e) { err = e; n++; if (n<attempts) await delay(200 * 2**(n-1)); }
	}
	throw err;
}


