import React from 'react';
import { Inbox } from 'lucide-react';

export function LoadingBlock({ rows = 4, heightClass = 'h-12' }) {
  return (
    <div className="space-y-3 animate-pulse" aria-busy="true" aria-label="Loading section">
      {Array.from({ length: rows }).map((_, index) => (
        <div
          key={index}
          className={`w-full rounded-lg bg-slate-800/70 border border-slate-800 ${heightClass}`}
        />
      ))}
    </div>
  );
}

export function EmptyState({ title, description }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-800 bg-slate-950/40 px-6 py-10 text-center">
      <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-full bg-slate-800/80 text-slate-400">
        <Inbox className="h-5 w-5" />
      </div>
      <p className="text-sm font-medium text-slate-200">{title}</p>
      {description ? (
        <p className="mt-1 max-w-md text-xs text-slate-400">{description}</p>
      ) : null}
    </div>
  );
}
