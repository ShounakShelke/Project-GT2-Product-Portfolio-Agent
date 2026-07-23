import React from 'react';
import { motion } from 'framer-motion';

interface Source {
  label: string;
  url?: string;
}

interface SourcesCardProps {
  sources?: Source[];
}

export function SourcesCard({ sources }: SourcesCardProps) {
  const displaySources: Source[] = sources ?? [
    { label: 'Tata Motors Brochure' },
    { label: 'Tata Motors Official Website', url: 'https://tatamotors.com' },
    { label: 'Vahan Dashboard' },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-xl border bg-muted/40 p-5 my-6"
    >
      <p className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3">
        Sources
      </p>
      <ul className="space-y-2">
        {displaySources.map((s, i) => (
          <li key={i} className="flex items-center gap-2 text-sm">
            <span className="text-green-500 font-bold">✓</span>
            {s.url ? (
              <a
                href={s.url}
                target="_blank"
                rel="noreferrer"
                className="text-primary underline underline-offset-4 hover:opacity-80 transition-opacity"
              >
                {s.label}
              </a>
            ) : (
              <span className="text-foreground">{s.label}</span>
            )}
          </li>
        ))}
      </ul>
    </motion.div>
  );
}
