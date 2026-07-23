import React from 'react';
import { motion } from 'framer-motion';

interface MissingDataCardProps {
  message?: string;
  fields?: string[];
}

export function MissingDataCard({ message, fields }: MissingDataCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      className="bg-amber-50 dark:bg-amber-950/30 border border-amber-300 dark:border-amber-800 rounded-xl p-5 my-4"
    >
      <div className="flex items-center gap-2 mb-2">
        <span className="text-xl">⚠️</span>
        <span className="font-semibold text-amber-900 dark:text-amber-100">Incomplete Data</span>
      </div>
      <p className="text-sm text-amber-800 dark:text-amber-200 mb-0">
        A full comparison cannot be provided — data for one or more vehicles is unavailable from verified sources.
      </p>
      {fields && fields.length > 0 && (
        <ul className="mt-3 space-y-1">
          {fields.map((field, i) => (
            <li key={i} className="flex items-center gap-2 text-sm text-amber-700 dark:text-amber-300">
              <span className="w-2 h-2 rounded-full bg-amber-400 inline-block" />
              {field}
            </li>
          ))}
        </ul>
      )}
    </motion.div>
  );
}
