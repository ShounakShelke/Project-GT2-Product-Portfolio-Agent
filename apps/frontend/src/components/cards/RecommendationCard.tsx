import React from 'react';
import { motion } from 'framer-motion';

interface MatrixRow {
  scenario: string;
  recommendation: string;
  badge?: 'primary' | 'secondary';
}

interface RecommendationCardProps {
  summary?: string;
  matrix?: MatrixRow[];
  finalVerdict?: { vehicleA: string; vehicleB: string; ratingA?: number; ratingB?: number };
}

function StarRating({ count }: { count: number }) {
  return (
    <span>
      {Array.from({ length: 5 }).map((_, i) => (
        <span key={i} className={i < count ? 'text-yellow-400' : 'text-muted-foreground/30'}>★</span>
      ))}
    </span>
  );
}

export function RecommendationCard({ summary, matrix, finalVerdict }: RecommendationCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border bg-card shadow-sm p-6 my-6 space-y-5"
    >
      <h3 className="text-lg font-bold flex items-center gap-2">
        <span>🎯</span> Recommendation
      </h3>

      {summary && (
        <p className="text-sm text-muted-foreground leading-relaxed">{summary}</p>
      )}

      {matrix && matrix.length > 0 && (
        <div className="overflow-hidden rounded-xl border">
          <table className="w-full text-sm">
            <thead className="bg-muted/50">
              <tr>
                <th className="px-4 py-2 text-left font-semibold">Scenario</th>
                <th className="px-4 py-2 text-left font-semibold">Recommended Vehicle</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {matrix.map((row, i) => (
                <tr key={i} className="hover:bg-muted/30 transition-colors">
                  <td className="px-4 py-2">{row.scenario}</td>
                  <td className="px-4 py-2 font-medium text-primary">{row.recommendation}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {finalVerdict && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2 border-t">
          <div className="rounded-xl bg-primary/10 border border-primary/20 p-4">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-1">Vehicle A</p>
            <p className="font-bold text-primary">{finalVerdict.vehicleA}</p>
            {finalVerdict.ratingA !== undefined && <StarRating count={finalVerdict.ratingA} />}
          </div>
          <div className="rounded-xl bg-secondary/30 border border-border p-4">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground mb-1">Vehicle B</p>
            <p className="font-bold">{finalVerdict.vehicleB}</p>
            {finalVerdict.ratingB !== undefined && <StarRating count={finalVerdict.ratingB} />}
          </div>
        </div>
      )}
    </motion.div>
  );
}
