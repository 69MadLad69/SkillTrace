
export function Stars({ value, count }: { value: number; count?: number }) {
  const full = Math.round(value);
  return (
    <span className="inline-flex items-center gap-1" aria-label={`Оцінка ${value.toFixed(1)} з 5`}>
      <span className="flex">
        {Array.from({ length: 5 }).map((_, i) => (
          <svg key={i} viewBox="0 0 20 20" className="h-4 w-4" fill={i < full ? "currentColor" : "none"} stroke="currentColor" strokeWidth="1.5">
            <path strokeLinejoin="round" d="M10 2.5l2.2 4.6 5 .7-3.6 3.5.9 5-4.5-2.4-4.5 2.4.9-5L2.8 7.8l5-.7L10 2.5z" />
          </svg>
        ))}
      </span>
      <span className="text-sm tabular-nums text-muted-foreground">
        {value.toFixed(1)}{count !== undefined ? ` (${count})` : ""}
      </span>
    </span>
  );
}
