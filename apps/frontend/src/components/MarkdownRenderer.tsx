import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import rehypeRaw from 'rehype-raw';
import { ExecutiveSummaryCard } from './cards/ExecutiveSummaryCard';
import { ComparisonTable } from './cards/ComparisonTable';
import { MissingDataCard } from './cards/MissingDataCard';
import { FleetScoreCard } from './cards/FleetScoreCard';

interface MarkdownRendererProps {
  content: string;
}

export function MarkdownRenderer({ content }: MarkdownRendererProps) {
  return (
    <div className="prose dark:prose-invert max-w-none w-full leading-relaxed space-y-6">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeRaw, rehypeHighlight]}
        components={{
          h1: ({ node, ...props }) => {
            const text = String(props.children);
            if (text === "Executive Summary") {
                return <ExecutiveSummaryCard title={text} />;
            }
            return <h1 className="text-3xl font-bold tracking-tight mt-8 mb-4 border-b pb-2" {...props} />;
          },
          h2: ({ node, ...props }) => <h2 className="text-2xl font-semibold tracking-tight mt-6 mb-3" {...props} />,
          h3: ({ node, ...props }) => <h3 className="text-xl font-semibold tracking-tight mt-4 mb-2" {...props} />,
          table: ({ node, ...props }) => (
            <div className="my-6 w-full overflow-hidden rounded-xl border bg-card shadow-sm">
                <ComparisonTable {...props} />
            </div>
          ),
          ul: ({ node, ...props }) => <ul className="list-none space-y-2 my-4 pl-0" {...props} />,
          li: ({ node, ...props }) => (
            <li className="flex items-start" {...props}>
              <span className="mr-3 text-primary mt-1">•</span>
              <span className="flex-1">{props.children}</span>
            </li>
          ),
          blockquote: ({ node, ...props }) => {
             const text = String(props.children);
             if (text.includes("Missing Data:")) {
                 return <MissingDataCard message={text} />;
             }
             if (text.includes("Fleet Readiness") || text.includes("Score")) {
                 return <FleetScoreCard data={text} />;
             }
             return <blockquote className="border-l-4 border-primary pl-4 italic text-muted-foreground my-4" {...props} />;
          },
          a: ({ node, ...props }) => <a className="font-medium text-primary underline underline-offset-4 hover:text-primary/80" {...props} />
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
