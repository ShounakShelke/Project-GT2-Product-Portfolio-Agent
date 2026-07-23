import React from 'react';
import { motion } from 'framer-motion';

interface Item {
  text: string;
}

interface ProsConsCardProps {
  pros?: Item[];
  cons?: Item[];
  title?: string;
}

export function ProsConsCard({ pros = [], cons = [], title }: ProsConsCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="grid grid-cols-1 sm:grid-cols-2 gap-4 my-6"
    >
      {/* Pros */}
      <div className="rounded-xl border border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-950/30 p-5">
        <h4 className="font-semibold text-green-800 dark:text-green-100 flex items-center gap-2 mb-3">
          <span>✅</span> Advantages
        </h4>
        <ul className="space-y-2">
          {pros.length > 0 ? pros.map((p, i) => (
            <li key={i} className="flex items-start gap-2 text-sm text-green-700 dark:text-green-200">
              <span className="mt-1 text-green-500 shrink-0">+</span>
              {p.text}
            </li>
          )) : <li className="text-sm text-muted-foreground italic">None listed</li>}
        </ul>
      </div>

      {/* Cons */}
      <div className="rounded-xl border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-950/30 p-5">
        <h4 className="font-semibold text-red-800 dark:text-red-100 flex items-center gap-2 mb-3">
          <span>❌</span> Disadvantages
        </h4>
        <ul className="space-y-2">
          {cons.length > 0 ? cons.map((c, i) => (
            <li key={i} className="flex items-start gap-2 text-sm text-red-700 dark:text-red-200">
              <span className="mt-1 text-red-500 shrink-0">−</span>
              {c.text}
            </li>
          )) : <li className="text-sm text-muted-foreground italic">None listed</li>}
        </ul>
      </div>
    </motion.div>
  );
}
