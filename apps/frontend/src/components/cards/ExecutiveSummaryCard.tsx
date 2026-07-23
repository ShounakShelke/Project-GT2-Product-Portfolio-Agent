import React from 'react';
import { motion } from 'framer-motion';

export function ExecutiveSummaryCard({ title }: { title: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-900 rounded-2xl p-6 shadow-sm my-6"
    >
      <div className="flex items-center gap-3 mb-4">
        <span className="text-2xl">📝</span>
        <h2 className="text-xl font-bold text-blue-900 dark:text-blue-100 m-0">
          {title}
        </h2>
      </div>
      {/* Real implementation would accept children to render the summary content */}
      <div className="text-blue-800 dark:text-blue-200 leading-relaxed">
        This section provides a high-level strategic overview of the analysis.
      </div>
    </motion.div>
  );
}
