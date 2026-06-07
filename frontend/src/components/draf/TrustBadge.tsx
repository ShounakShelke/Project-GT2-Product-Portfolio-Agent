export type TrustLevel = "trusted" | "somehow" | "low";

export function trustLevelFromScore(score: number): TrustLevel {
  if (score >= 71) return "trusted";
  if (score >= 50) return "somehow";
  return "low";
}

export function TrustBadge({ level }: { level: TrustLevel }) {
  const map = {
    trusted: { label: "TRUSTED", cls: "border-trust-green text-trust-green bg-trust-green/10" },
    somehow: { label: "SOMEHOW TRUSTED", cls: "border-trust-orange text-trust-orange bg-trust-orange/10" },
    low: { label: "NOT TRUSTED", cls: "border-trust-red text-trust-red bg-trust-red/10" },
  }[level];
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-1 text-[11px] font-semibold ${map.cls}`}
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
  missingInformation: number;
  conflictingInformation: number;
  status: "TRUSTED" | "SOMEHOW_TRUSTED" | "NOT_TRUSTED" | string;
  badge: "GREEN" | "ORANGE" | "RED";
}

export function TrustAssessment({ data, compact = false }: { data: TrustData; compact?: boolean }) {
  const level = trustLevelFromScore(data.score);
  const reason = trustReason(data);
  if (compact) {
    return (
      <span className="inline-flex items-center gap-2">
        <TrustBadge level={level} />
        <span className="pr-1 text-sm font-semibold text-white/82">{data.score}%</span>
      </span>
    );
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <TrustBadge level={level} />
        <span className="text-sm font-semibold text-white/82">{data.score}%</span>
      </div>
      <div className="space-y-2 text-sm">
        <Row label="Trust Score" value={`${data.score}%`} />
        <Row label="Reason" value={reason} />
        <Row label="Evidence Count" value={String(data.evidenceCount)} />
        <Row label="Official Sources" value={String(data.officialSources)} />
        <Row label="Cross Verification" value={data.crossVerification} />
        <Row label="Missing Information" value={String(data.missingInformation)} />
        <Row label="Conflict Detection" value={String(data.conflictingInformation)} />
        <Row label="Status" value={data.status} />
      </div>
      <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
        <div
          className={`h-full rounded-full ${
            level === "trusted"
              ? "bg-trust-green"
              : level === "somehow"
              ? "bg-trust-orange"
              : "bg-trust-red"
          }`}
          style={{ width: `${data.score}%` }}
        />
      </div>
    </div>
  );
}

function trustReason(data: TrustData): string {
  if (data.score >= 71) {
    return "Strong official evidence with acceptable missing/conflict risk.";
  }
  if (data.score >= 50) {
    return "Partial evidence; verify missing fields before procurement use.";
  }
  if (data.officialSources === 0 && data.evidenceCount === 0) {
    return "No ingested verified evidence is available yet.";
  }
  return "Insufficient or conflicting evidence for a trusted answer.";
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4">
      <span className="text-white/48">{label}</span>
      <span className="text-right font-semibold text-white/86">{value}</span>
    </div>
  );
}
