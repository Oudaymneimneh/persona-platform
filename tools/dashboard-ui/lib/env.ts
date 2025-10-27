export function getEnv() {
	const url = process.env.PY_BACKEND_URL
	if (!url) throw new Error("PY_BACKEND_URL is required")
	const token = process.env.API_TOKEN
	return { PY_BACKEND_URL: url.replace(/\/$/, ""), API_TOKEN: token }
}



