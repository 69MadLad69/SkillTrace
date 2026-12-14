const LABELS = ["0–20", "20–40", "40–60", "60–80", "80–100"];

export function MasteryHistogram({ data }: { data: number[] }) {
  const max = Math.max(1, ...data);
  return (
    <div className="flex items-end justify-between gap-2" style={{ height: 160 }}>
      {data.map((v, i) => (
        <div key={i} className="flex flex-1 flex-col items-center gap-2">
          <span className="text-xs tabular-nums text-muted-foreground">{v}</span>
          <div
            className="w-full rounded-t bg-emerald-500/80"
            style={{ height: `${(v / max) * 120}px` }}
            role="img"
            aria-label={`${LABELS[i]}%: ${v} студентів`}
          />
          <span className="text-xs text-muted-foreground">{LABELS[i]}</span>
        </div>
      ))}
    </div>
  );
}
