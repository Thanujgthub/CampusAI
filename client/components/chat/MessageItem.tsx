"use client";

import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import { ChatMessage, SourceItem, apiRequest } from "@/lib/api";
import {
  Sparkles,
  User,
  Copy,
  Check,
  ThumbsUp,
  ThumbsDown,
  BookOpen,
  FileText,
  AlertTriangle,
  ChevronRight
} from "lucide-react";

interface MessageItemProps {
  message: ChatMessage;
  onViewSource: (source: SourceItem) => void;
}

export default function MessageItem({ message, onViewSource }: MessageItemProps) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);
  const [feedback, setFeedback] = useState<"positive" | "negative" | null>(null);
  const [submittingFeedback, setSubmittingFeedback] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleFeedback = async (rating: "positive" | "negative") => {
    if (feedback === rating || submittingFeedback) return;
    setSubmittingFeedback(true);
    try {
      await apiRequest(`/api/messages/${message.id}/feedback`, {
        method: "POST",
        body: JSON.stringify({ rating }),
      });
      setFeedback(rating);
    } catch (err) {
      console.warn("Feedback error:", err);
    } finally {
      setSubmittingFeedback(false);
    }
  };

  return (
    <div className={`flex gap-4 py-5 px-4 sm:px-6 rounded-2xl transition-all ${
      isUser ? "bg-slate-900/40 border border-slate-800/40" : "glass-panel bg-slate-950/70 border-slate-800/80"
    }`}>
      {/* Avatar */}
      <div className="shrink-0">
        {isUser ? (
          <div className="w-8 h-8 rounded-xl bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300">
            <User className="w-4 h-4" />
          </div>
        ) : (
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-500 flex items-center justify-center text-white shadow-md shadow-emerald-500/20">
            <Sparkles className="w-4 h-4" />
          </div>
        )}
      </div>

      {/* Message Body */}
      <div className="flex-1 overflow-hidden space-y-3">
        {/* Header */}
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold tracking-tight text-slate-300">
            {isUser ? "You" : "CampusAI Assistant"}
          </span>

          {!isUser && (
            <div className="flex items-center gap-1 text-slate-400">
              <button
                onClick={handleCopy}
                className="p-1 rounded hover:text-white hover:bg-slate-800 transition-colors"
                title="Copy response"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              </button>
            </div>
          )}
        </div>

        {/* Content Markdown */}
        <div className="text-sm text-slate-200 leading-relaxed prose prose-invert prose-p:my-1.5 prose-ul:my-1.5 prose-li:my-0.5 prose-headings:text-slate-100 max-w-none">
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>

        {/* Unknown Question Notice */}
        {message.status === "unknown" && (
          <div className="flex items-center gap-2 p-2.5 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs">
            <AlertTriangle className="w-4 h-4 shrink-0 text-amber-400" />
            <span>Information not located in official documents. Avoided hallucination.</span>
          </div>
        )}

        {/* Grounded Source Cards */}
        {message.sources && message.sources.length > 0 && (
          <div className="pt-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-400 mb-2">
              <BookOpen className="w-3.5 h-3.5 text-emerald-400" />
              <span>Grounded Institutional Sources ({message.sources.length}):</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {message.sources.map((src, idx) => {
                const matchPct = src.relevance_score ? Math.round(src.relevance_score * 100) : null;
                return (
                  <button
                    key={idx}
                    onClick={() => onViewSource(src)}
                    className="text-left p-3 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-emerald-500/40 hover:bg-slate-900 transition-all group flex flex-col justify-between"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <span className="font-semibold text-xs text-slate-200 group-hover:text-emerald-300 line-clamp-1">
                          [{idx + 1}] {src.document_title}
                        </span>
                        {matchPct !== null && (
                          <span className="shrink-0 text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 font-mono">
                            {matchPct}% Match
                          </span>
                        )}
                      </div>
                      <div className="text-[11px] text-slate-400 mt-1 line-clamp-2">
                        {src.excerpt}
                      </div>
                    </div>

                    <div className="mt-2 pt-1.5 border-t border-slate-800/60 flex items-center justify-between text-[10px] text-slate-500">
                      <span>{src.section || (src.page ? `Page ${src.page}` : "Official Notice")}</span>
                      <span className="text-emerald-400 flex items-center gap-0.5 group-hover:translate-x-0.5 transition-transform">
                        Inspect <ChevronRight className="w-3 h-3" />
                      </span>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Feedback buttons for assistant answers */}
        {!isUser && message.id && (
          <div className="pt-2 flex items-center gap-2 text-xs text-slate-400">
            <span className="text-[11px]">Was this helpful?</span>
            <button
              onClick={() => handleFeedback("positive")}
              disabled={submittingFeedback}
              className={`p-1.5 rounded-lg border transition-all ${
                feedback === "positive"
                  ? "bg-emerald-500/20 border-emerald-500 text-emerald-300"
                  : "border-slate-800 hover:border-slate-700 text-slate-400 hover:text-slate-200"
              }`}
              title="Helpful"
            >
              <ThumbsUp className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => handleFeedback("negative")}
              disabled={submittingFeedback}
              className={`p-1.5 rounded-lg border transition-all ${
                feedback === "negative"
                  ? "bg-rose-500/20 border-rose-500 text-rose-300"
                  : "border-slate-800 hover:border-slate-700 text-slate-400 hover:text-slate-200"
              }`}
              title="Not helpful"
            >
              <ThumbsDown className="w-3.5 h-3.5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
