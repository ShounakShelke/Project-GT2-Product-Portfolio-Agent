export type TrustLevel = "trusted" | "partial" | "low";

export function trustLevelFromScore(score: number): TrustLevel {
  if (score >= 90) return "trusted";
  if (score >= 60) return "partial";
  return "low";
}

export function TrustBadge({ level }: { level: TrustLevel }) {
  const map = {
    trusted: { label: "Trusted", cls: "border-trust-green text-trust-green bg-trust-green/10" },
    partial: { label: "Partially Trusted", cls: "border-trust-orange text-trust-orange bg-trust-orange/10" },
    low: { label: "Not Trusted", cls: "border-trust-red text-trust-red bg-trust-red/10" },
  }[level];
  return (
    <span
      className={`inline-flex items-center rounded-full border px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] ${map.cls}`}
    >
      {map.label}
    </span>
  );
}

export interface TrustData {
  score: number;
  evidenceCount: number;
  officialSources: number;
  crossVerification: "Passed" | "Partial" | "Failed";
}

export function TrustAssessment({ data }: { data: TrustData }) {
  const level = trustLevelFromScore(data.score);
  return (
    <div className="rounded-[22px] border border-white/10 bg-off-black p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <div className="text-[10px] font-semibold uppercase tracking-[0.22em] text-light-grey/55">
            Trustworthiness Engine
          </div>
          <div className="text-lg font-semibold">Trust Assessment</div>
        </div>
        <TrustBadge level={level} />
      </div>
      <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
        <Cell label="Trust Score" value={`${data.score}%`} />
        <Cell label="Evidence Sources" value={String(data.evidenceCount)} />
        <Cell label="Official Sources" value={String(data.officialSources)} />
        <Cell label="Cross Verification" value={data.crossVerification} />
      </div>
      <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-dark-grey">
        <div
          className={`h-full rounded-full transition-all duration-1000 ${
            level === "trusted"
              ? "bg-trust-green"
              : level === "partial"
              ? "bg-trust-orange"
              : "bg-trust-red"
          }`}
          style={{ width: `${data.score}%` }}
        />
      </div>
    </div>
  );
}

function Cell({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[16px] border border-white/8 bg-black/32 p-3">
      <div className="text-[9px] font-semibold uppercase tracking-[0.16em] text-light-grey/48">
        {label}
      </div>
      <div className="mt-1 text-xl font-semibold text-white">{value}</div>
    </div>
  );
}
