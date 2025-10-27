import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function StatsCard({ title, value, hint }: { title: string; value: string | number; hint?: string }) {
	return (
		<Card>
			<CardHeader>
				<CardTitle className="text-sm text-muted-foreground">{title}</CardTitle>
			</CardHeader>
			<CardContent>
				<div className="text-3xl font-semibold tracking-tight">{value}</div>
				{hint ? <div className="mt-1 text-xs text-muted-foreground">{hint}</div> : null}
			</CardContent>
		</Card>
	);
}

