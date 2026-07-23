import React from 'react';

export function ComparisonTable(props: any) {
  return (
    <table className="w-full text-sm text-left border-collapse" {...props}>
      <tbody className="divide-y divide-border [&>tr:hover]:bg-muted/50 transition-colors">
        {props.children}
      </tbody>
    </table>
  );
}
