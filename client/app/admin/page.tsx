"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  AnalyticsOverview,
  FeedbackAnalyticsResponse,
  FeedbackSummaryItem,
  RetrievalAnalyticsResponse,
  RetrievalDiagnostic,
  apiRequest
} from "@/lib/api";
import {
  BarChart3,
  FileText,
  MessageSquare,
  Sparkles,
  ShieldCheck,
  Clock,
  ThumbsUp,
  ThumbsDown,
  AlertTriangle,
  Database,
  ArrowUpRight,
  RefreshCw,
  Search
} from "lucide-react";

export default function AdminDashboardPage() {
  const { user, loading: authLoading, isAdmin } = useAuth();
  const router = useRouter();

  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [feedback, setFeedback] = useState<FeedbackAnalyticsResponse | null>(null);
  const [retrievalLogs, setRetrievalLogs] = useState<RetrievalAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && (!user || !isAdmin)) {
      router.push("/login");
      return;
    }
    if (user && isAdmin) {
      loadDashboardData();
    }
  }, [user, authLoading, isAdmin]);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [ov, fb, diag] = await Promise.all([
        apiRequest<AnalyticsOverview>("/api/admin/analytics/overview"),
        apiRequest<FeedbackAnalyticsResponse>("/api/admin/analytics/feedback"),
        apiRequest<RetrievalAnalyticsResponse>("/api/admin/analytics/retrieval"),
      ]);
      setOverview(ov);
      setFeedback(fb);
      setRetrievalLogs(diag);
    } catch (err) {
      console.warn("Failed to load analytics:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !overview) {
    return (
      <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
        Loading AI telemetry & analytics...
      </div>
    );
  }

  return (
    <div className="flex-1 py-8 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 uppercase tracking-wider">
              Institutional AI Telemetry
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <BarChart3 className="w-7 h-7 text-indigo-400" />
            CampusAI Command Center
          </h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-0.5">
            Real-time observability into knowledge base retrieval, latency, citations, and student satisfaction.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={loadDashboardData}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl glass-input text-slate-300 hover:text-white text-xs font-medium transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Refresh
          </button>
          <Link
            href="/documents"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 text-white text-xs font-semibold shadow-lg shadow-emerald-500/20 hover:from-emerald-600 transition-all"
          >
            <FileText className="w-3.5 h-3.5" /> Manage Documents
          </Link>
        </div>
      </div>

      {/* KPI Overview Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Active Docs</span>
            <FileText className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {overview.active_documents}
            <span className="text-xs text-slate-500 font-sans font-normal ml-1">/ {overview.total_documents}</span>
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Vector Chunks</span>
            <Database className="w-4 h-4 text-teal-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-teal-300">{overview.total_chunks}</div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Total Questions</span>
            <MessageSquare className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-cyan-300">{overview.total_questions}</div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Conversations</span>
            <Sparkles className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-indigo-300">{overview.total_conversations}</div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Unknown Rate</span>
            <AlertTriangle className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-amber-300">
            {overview.unknown_rate_percentage}%
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800 bg-slate-900/60">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-[11px] font-medium">Avg Latency</span>
            <Clock className="w-4 h-4 text-violet-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-violet-300">
            {overview.avg_latency_ms} <span className="text-xs font-sans text-slate-500">ms</span>
          </div>
        </div>
      </div>

      {/* Analytics Main Columns */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Satisfaction Card */}
        <div className="glass-panel-glow rounded-2xl p-6 border border-slate-800 bg-slate-900/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold text-white text-sm flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Student Satisfaction Score
              </h3>
              <span className="text-xs font-mono font-semibold text-emerald-400">
                {feedback?.satisfaction_rate || 100}%
              </span>
            </div>

            {/* Satisfaction Meter */}
            <div className="w-full h-3 rounded-full bg-slate-800 overflow-hidden mb-4">
              <div
                className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-500"
                style={{ width: `${feedback?.satisfaction_rate || 100}%` }}
              />
            </div>

            <div className="flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-slate-800/60">
              <div className="flex items-center gap-1.5">
                <ThumbsUp className="w-3.5 h-3.5 text-emerald-400" />
                <span>{feedback?.positive_count || 0} Positive ratings</span>
              </div>
              <div className="flex items-center gap-1.5">
                <ThumbsDown className="w-3.5 h-3.5 text-rose-400" />
                <span>{feedback?.negative_count || 0} Negative ratings</span>
              </div>
            </div>
          </div>

          <p className="text-[11px] text-slate-500 mt-6 leading-relaxed">
            Ratings are collected natively from students after viewing grounded answers and source citations.
          </p>
        </div>

        {/* Negative Feedback Drill-Down */}
        <div className="lg:col-span-2 glass-panel rounded-2xl p-6 border border-slate-800 bg-slate-950/60 flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-white text-sm mb-3 flex items-center gap-2">
              <ThumbsDown className="w-4 h-4 text-rose-400" />
              Negative Feedback Reviews ({feedback?.recent_feedback?.length || 0})
            </h3>

            {feedback?.recent_feedback && feedback.recent_feedback.length > 0 ? (
              <div className="space-y-2.5 max-h-48 overflow-y-auto pr-1">
                {feedback.recent_feedback.map((item: FeedbackSummaryItem) => (
                  <div
                    key={item.id}
                    className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-xs"
                  >
                    <div className="text-slate-300 font-medium line-clamp-1">
                      &ldquo;{item.question}&rdquo;
                    </div>
                    {item.comment && (
                      <div className="text-slate-400 mt-1 italic text-[11px]">
                        Student comment: {item.comment}
                      </div>
                    )}
                    {item.sources_used.length > 0 && (
                      <div className="text-[10px] text-slate-500 font-mono mt-1">
                        Sources: {item.sources_used.join(", ")}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="py-8 text-center text-xs text-slate-500">
                No negative feedback recorded. Students are receiving accurate grounded answers!
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Retrieval Diagnostics Log */}
      <div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden shadow-xl">
        <div className="p-4 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Search className="w-4 h-4 text-cyan-400" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-slate-200">
              Live RAG Retrieval Diagnostics Log
            </h3>
          </div>
          <span className="text-[11px] text-slate-400 font-mono">
            Showing latest {retrievalLogs?.diagnostics.length || 0} query traces
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950 text-slate-400 uppercase tracking-wider font-semibold border-b border-slate-800 text-[10px]">
              <tr>
                <th className="py-3 px-4">Student Query</th>
                <th className="py-3 px-4">Top-K</th>
                <th className="py-3 px-4">Selected Chunks</th>
                <th className="py-3 px-4">Avg Vector Score</th>
                <th className="py-3 px-4">Latency</th>
                <th className="py-3 px-4">Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {retrievalLogs?.diagnostics && retrievalLogs.diagnostics.length > 0 ? (
                retrievalLogs.diagnostics.map((log: RetrievalDiagnostic) => (
                  <tr key={log.id} className="hover:bg-slate-900/40 transition-colors">
                    <td className="py-3 px-4 font-medium text-slate-200 max-w-xs truncate">
                      {log.query}
                    </td>
                    <td className="py-3 px-4 font-mono text-slate-400">{log.top_k}</td>
                    <td className="py-3 px-4 font-mono text-emerald-400 font-semibold">{log.selected_count}</td>
                    <td className="py-3 px-4 font-mono text-cyan-400">
                      {Math.round(log.average_score * 100)}%
                    </td>
                    <td className="py-3 px-4 font-mono text-violet-400">{log.latency_ms} ms</td>
                    <td className="py-3 px-4 text-slate-500 text-[11px]">
                      {log.created_at ? new Date(log.created_at).toLocaleTimeString() : "Recent"}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="text-center py-8 text-slate-500">
                    No retrieval traces logged yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
