import { z } from "zod"

export const OverviewSchema = z.object({
	totals: z.object({
		events: z.number().nonnegative(),
		queries: z.number().nonnegative(),
		errors: z.number().nonnegative(),
		users: z.number().nonnegative().optional(),
	}),
	latency: z.object({
		p50: z.number().nonnegative(),
		p95: z.number().nonnegative(),
		p99: z.number().nonnegative(),
	}),
	successRate: z.number().min(0).max(1),
})
export type Overview = z.infer<typeof OverviewSchema>

export const MetricsPoint = z.object({
	t: z.number(),
	p50: z.number().nonnegative(),
	p95: z.number().nonnegative(),
	p99: z.number().nonnegative(),
	usageByModel: z.record(z.string(), z.number().nonnegative()).optional(),
})
export const MetricsSeriesSchema = z.object({
	window: z.string(),
	bucket: z.string(),
	points: z.array(MetricsPoint).min(1),
})
export type MetricsSeries = z.infer<typeof MetricsSeriesSchema>

// (old HealthSchema removed in favor of repository/analytics shape below)

export const EventItemSchema = z.object({
	id: z.string(),
	ts: z.number(),
	kind: z.string(),
	actor: z.string().optional(),
	payload: z.unknown(),
})
export const RecentActivitySchema = z.object({
	items: z.array(EventItemSchema),
})
export type RecentActivity = z.infer<typeof RecentActivitySchema>
export type EventItem = z.infer<typeof EventItemSchema>

// Expected shape for query execution payloads (best-effort)
export type QueryEventPayload = {
    query?: string
    model_used?: string
    total_time_ms?: number
}

export const ExecuteQueryReqSchema = z.object({ query: z.string().min(1) })
export type ExecuteQueryReq = z.infer<typeof ExecuteQueryReqSchema>

export const ExecuteQueryResSchema = z.object({
	status: z.enum(["ok", "error"]),
	latency_ms: z.number().nonnegative().optional(),
	output: z.any().optional(),
	error: z.string().optional(),
})
export type ExecuteQueryRes = z.infer<typeof ExecuteQueryResSchema>

// Health types
export const HealthRepoSchema = z.object({
    reachable: z.boolean(),
    event_count: z.number().nonnegative().optional(),
    storage_size_bytes: z.number().nonnegative().optional(),
    wal_size_bytes: z.number().nonnegative().optional(),
    db_path: z.string().optional(),
    last_write: z.string().optional(),
    last_read: z.string().optional(),
})
export const HealthAnalyticsSchema = z.object({
    active_files: z.number().nonnegative().optional(),
    active_size_mb: z.number().nonnegative().optional(),
    archive_size_mb: z.number().nonnegative().optional(),
    error: z.string().optional(),
}).partial()
export const HealthSchema = z.object({
    repository: HealthRepoSchema,
    analytics: HealthAnalyticsSchema.optional(),
})
export type Health = z.infer<typeof HealthSchema>


