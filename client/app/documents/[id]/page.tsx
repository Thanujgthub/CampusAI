"use client";

import React, { useState, useEffect, use } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import { DocumentDetail, apiRequest } from "@/lib/api";
import {
  FileText,
  ArrowLeft,
  RefreshCw,
  Archive,
  BookOpen,
  Hash,
  Layers,
  Calendar,
  CheckCircle,
  Clock,
  AlertCircle
} from "lucide-react";

export default function DocumentDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const resolvedParams = use(params);
  const { user, loading: authLoading, isAdmin } = useAuth();
  const router = useRouter();

  const [document, setDocument] = useState<DocumentDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && (!user || !isAdmin)) {
      router.push("/login");
      return;
    }
    if (user && isAdmin) {
      loadDetails();
    }
  }, [user, authLoading, isAdmin]);

  const loadDetails = async () => {
    setLoading(true);
    try {
      const data = await apiRequest<DocumentDetail>(`/api/admin/documents/${resolvedParams.id}`);
      setDocument(data);
    } catch (err) {
      console.warn("Failed to load document details:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleReprocess = async () => {
    try {
      await apiRequest(`/api/admin/documents/${resolvedParams.id}/process`, { method: "POST" });
      loadDetails();
    } catch (err) {
      console.warn("Reprocess error:", err);
    }
  };

  if (loading || !document) {
    return (
      <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
        Loading document chunks...
      </div>
    );
  }

  return (
    <div className="flex-1 py-8 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
      {/* Back button */}
      <div className="mb-6">
        <Link
          href="/documents"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Documents
        </Link>
      </div>

      {/* Header Card */}
      <div className="glass-panel-glow rounded-2xl p-6 border border-slate-800 bg-slate-900/80 mb-8">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-medium bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
                {document.category || "General"}
              </span>
              <span className="text-xs text-slate-400">{document.department}</span>
            </div>
            <h1 className="text-2xl font-bold text-white mt-1">{document.title}</h1>
            <p className="text-xs text-slate-400 font-mono mt-0.5">
              File: {document.original_filename} • {Math.round(document.file_size / 1024)} KB • Status: {document.status}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleReprocess}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" /> Reprocess Chunks
            </button>
          </div>
        </div>

        {/* Quick Stats Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-800/80 text-xs">
          <div>
            <span className="text-slate-500 block">Total Chunks</span>
            <span className="text-lg font-bold font-mono text-emerald-400">{document.chunk_count}</span>
          </div>
          <div>
            <span className="text-slate-500 block">Academic Year</span>
            <span className="text-lg font-bold text-slate-200">{document.academic_year || "All"}</span>
          </div>
          <div>
            <span className="text-slate-500 block">MIME Type</span>
            <span className="text-xs font-mono text-slate-300 truncate block">{document.mime_type}</span>
          </div>
          <div>
            <span className="text-slate-500 block">Indexed At</span>
            <span className="text-xs text-slate-300">
              {document.created_at ? new Date(document.created_at).toLocaleDateString() : "Recent"}
            </span>
          </div>
        </div>
      </div>

      {/* Chunk Explorer */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-cyan-400" />
            Indexed Vector Chunks ({document.chunks.length})
          </h2>
          <span className="text-xs text-slate-400 font-mono">
            Target Size: 750 tokens • 100 token overlap
          </span>
        </div>

        <div className="space-y-3">
          {document.chunks.length === 0 ? (
            <div className="glass-panel p-8 text-center rounded-2xl text-slate-500 text-xs">
              No chunks indexed. Click &ldquo;Reprocess Chunks&rdquo; to re-run the RAG pipeline.
            </div>
          ) : (
            document.chunks.map((chunk) => (
              <div
                key={chunk.id}
                className="glass-panel p-4 rounded-xl border border-slate-800/80 bg-slate-950/60 hover:border-slate-700 transition-all"
              >
                <div className="flex items-center justify-between gap-2 mb-2 pb-2 border-b border-slate-800/60 text-xs">
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-mono font-medium">
                      Chunk #{chunk.chunk_index + 1}
                    </span>
                    {chunk.section_title && (
                      <span className="font-semibold text-slate-200">
                        {chunk.section_title}
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-3 text-slate-400 font-mono text-[11px]">
                    {chunk.page_number && <span>Page {chunk.page_number}</span>}
                    <span>~{chunk.token_count || 0} tokens</span>
                  </div>
                </div>

                <div className="text-xs text-slate-300 font-sans leading-relaxed whitespace-pre-wrap">
                  {chunk.text}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
