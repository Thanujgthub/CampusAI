"use client";

import React from "react";
import { SourceItem } from "@/lib/api";
import { X, BookOpen, FileText, CheckCircle, Percent } from "lucide-react";

interface SourceModalProps {
  source: SourceItem | null;
  onClose: () => void;
}

export default function SourceModal({ source, onClose }: SourceModalProps) {
  if (!source) return null;

  const matchPercentage = source.relevance_score
    ? Math.round(source.relevance_score * 100)
    : null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-in fade-in">
      <div className="w-full max-w-lg rounded-2xl glass-panel-glow bg-slate-900 border border-slate-700 shadow-2xl p-6 relative">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Modal Header */}
        <div className="flex items-center gap-3 mb-4 pr-8">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <BookOpen className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-slate-100 text-base leading-tight">
              {source.document_title}
            </h3>
            <div className="flex items-center gap-2 mt-1 text-xs text-slate-400">
              {source.page && <span>Page {source.page}</span>}
              {source.page && source.section && <span>•</span>}
              {source.section && <span>{source.section}</span>}
            </div>
          </div>
        </div>

        {/* Relevance Score Badge */}
        {matchPercentage !== null && (
          <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-medium mb-4">
            <CheckCircle className="w-3.5 h-3.5" />
            <span>Vector Match Score: {matchPercentage}%</span>
          </div>
        )}

        {/* Source Content */}
        <div className="mt-2">
          <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
            Verified Document Excerpt
          </div>
          <div className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 text-sm text-slate-200 leading-relaxed font-sans max-h-72 overflow-y-auto whitespace-pre-wrap">
            {source.excerpt}
          </div>
        </div>

        {/* Footer */}
        <div className="mt-6 pt-4 border-t border-slate-800 flex items-center justify-between text-xs text-slate-500">
          <span>Source ID: {source.source_id}</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
