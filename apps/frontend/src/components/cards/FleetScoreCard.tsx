import React from 'react';
import { motion } from 'framer-motion';

interface ScoreRow {
  label: string;
  score: number;
  max?: number;
  status: 'green' | 'yellow' | 'red';
}

interface FleetScoreCardProps {
  title?: string;
  scores?: ScoreRow[];
  missingFields?: string[];
  data?: string; // fallback plain text
}

const statusConfig = {
  green:  { emoji: '🟢', bg: 'bg-green-50 dark:bg-green-950/30',  border: 'border-green-200 dark:border-green-800', text: 'text-green-800 dark:text-green-100' },
  yellow: { emoji: '🟡', bg: 'bg-yellow-50 dark:bg-yellow-950/30', border: 'border-yellow-200 dark:border-yellow-800', text: 'text-yellow-800 dark:text-yellow-100' },
  red:    { emoji: '🔴', bg: 'bg-red-50 dark:bg-red-950/30',   border: 'border-red-200 dark:border-red-800',   text: 'text-red-800 dark:text-red-100' },
};

function ScorePill({ row }: { row: ScoreRow }) {
  const cfg = statusConfig[row.status];
  const pct = row.max ? Math.min((row.score / row.max) * 100, 100) : row.score;
  return (
    <div className={`rounded-xl border p-4 ${cfg.bg} ${cfg.border}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium opacity-80">{cfg.emoji} {row.label}</span>
        <span className={`text-lg font-bold ${cfg.text}`}>
          {row.score}{row.max ? `/${row.max}` : ''}
        </span>
      </div>
      <div className="h-2 w-full rounded-full bg-black/10 dark:bg-white/10 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${row.status === 'green' ? 'bg-green-500' : row.status === 'yellow' ? 'bg-yellow-400' : 'bg-red-500'}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

export function FleetScoreCard({ title = 'Fleet Readiness', scores, missingFields, data }: FleetScoreCardProps) {
  // Default demo scores when no structured data provided
  const displayScores: ScoreRow[] = scores ?? [
    { label: 'Operational Score',  score: 70,  max: 100, status: 'green'  },
    { label: 'Commercial Score',   score: 60,  max: 100, status: 'yellow' },
    { label: 'Risk Level',         score: 35,  max: 100, status: 'green'  },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border bg-card shadow-sm p-6 my-6"
    >
      <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
        <span>📊</span> {title}
      </h3>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-4">
        {displayScores.map((row, i) => <ScorePill key={i} row={row} />)}
      </div>
      {missingFields && missingFields.length > 0 && (
        <div className="mt-4 border-t pt-4">
          <p className="text-sm font-medium text-muted-foreground mb-2">🔴 Missing Data</p>
          <ul className="space-y-1">
            {missingFields.map((f, i) => (
              <li key={i} className="flex items-center gap-2 text-sm text-muted-foreground">
                <span className="text-destructive">•</span> {f}
              </li>
            ))}
          </ul>
        </div>
      )}
    </motion.div>
  );
}
