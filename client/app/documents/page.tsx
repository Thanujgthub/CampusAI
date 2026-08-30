"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  DocumentItem,
  apiRequest,
  getAuthToken
} from "@/lib/api";
import {
  FileText,
  Upload,
  Plus,
  Search,
  Filter,
  RefreshCw,
  Trash2,
  CheckCircle,
  Clock,
  AlertCircle,
  Archive,
  ChevronRight,
  X
} from "lucide-react";

export default function DocumentsPage() {
  const { user, loading: authLoading, isAdmin } = useAuth();
  const router = useRouter();

  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [departmentFilter, setDepartmentFilter] = useState("");
  const [uploadModalOpen, setUploadModalOpen] = useState(false);

  // Upload Form State
  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadDept, setUploadDept] = useState("");
  const [uploadCategory, setUploadCategory] = useState("");
  const [uploadYear, setUploadYear] = useState("2026-27");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && (!user || !isAdmin)) {
      router.push("/login");
      return;
    }
    if (user && isAdmin) {
      loadDocuments();
    }
  }, [user, authLoading, isAdmin]);

  const loadDocuments = async () => {
    setLoading(true);
    try {
      const data = await apiRequest<DocumentItem[]>("/api/admin/documents");
      setDocuments(data);
    } catch (err) {
      console.warn("Failed to load documents:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setUploadError("Please choose a file to upload.");
      return;
    }

    setIsUploading(true);
    setUploadError(null);

    const formData = new FormData();
    formData.append("file", selectedFile);
    if (uploadTitle) formData.append("title", uploadTitle);
    if (uploadDept) formData.append("department", uploadDept);
    if (uploadCategory) formData.append("category", uploadCategory);
    if (uploadYear) formData.append("academic_year", uploadYear);

    const token = getAuthToken();
    const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    try {
      const response = await fetch(`${API_BASE}/api/admin/documents`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error?.message || "Upload failed");
      }

      setUploadModalOpen(false);
      setSelectedFile(null);
      setUploadTitle("");
      setUploadDept("");
      setUploadCategory("");
      loadDocuments();
    } catch (err: any) {
      setUploadError(err.message || "Failed to upload document");
    } finally {
      setIsUploading(false);
    }
  };

  const handleReprocess = async (id: string) => {
    try {
      await apiRequest(`/api/admin/documents/${id}/process`, { method: "POST" });
      loadDocuments();
    } catch (err) {
      console.warn("Reprocess error:", err);
    }
  };

  const handleToggleArchive = async (id: string, currentStatus: string) => {
    const action = currentStatus === "ARCHIVED" ? "activate" : "archive";
    try {
      await apiRequest(`/api/admin/documents/${id}/${action}`, { method: "POST" });
      loadDocuments();
    } catch (err) {
      console.warn("Status toggle error:", err);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this document and all its vector chunks?")) return;
    try {
      await apiRequest(`/api/admin/documents/${id}`, { method: "DELETE" });
      setDocuments((prev) => prev.filter((d) => d.id !== id));
    } catch (err) {
      console.warn("Delete error:", err);
    }
  };

  const filteredDocs = documents.filter((doc) => {
    const matchesSearch =
      doc.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doc.original_filename.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = !statusFilter || doc.status === statusFilter;
    const matchesDept = !departmentFilter || doc.department === departmentFilter;
    return matchesSearch && matchesStatus && matchesDept;
  });

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "READY":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle className="w-3 h-3" /> Ready ({documents.find(d=>d.status==="READY")?.chunk_count || 0} chunks)
          </span>
        );
      case "PROCESSING":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20 animate-pulse">
            <Clock className="w-3 h-3 animate-spin" /> Processing
          </span>
        );
      case "FAILED":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <AlertCircle className="w-3 h-3" /> Failed
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-slate-800 text-slate-400 border border-slate-700">
            <Archive className="w-3 h-3" /> {status}
          </span>
        );
    }
  };

  return (
    <div className="flex-1 py-8 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <FileText className="w-7 h-7 text-cyan-400" />
            Knowledge Base Documents
          </h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-1">
            Manage official college notices, regulations, and institutional files indexed for RAG retrieval.
          </p>
        </div>

        <button
          onClick={() => setUploadModalOpen(true)}
          className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-teal-500 text-white font-semibold text-xs shadow-lg shadow-cyan-500/20 hover:from-cyan-600 hover:to-teal-600 transition-all active:scale-95"
        >
          <Plus className="w-4 h-4" />
          Upload Document
        </button>
      </div>

      {/* Filters Toolbar */}
      <div className="glass-panel rounded-2xl p-4 mb-6 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
        {/* Search */}
        <div className="relative flex-1 min-w-[240px]">
          <Search className="w-4 h-4 absolute left-3 top-3 text-slate-500" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search documents by title or file name..."
            className="w-full pl-9 pr-3 py-2 rounded-lg glass-input text-xs text-slate-200 placeholder:text-slate-500"
          />
        </div>

        <div className="flex items-center gap-3">
          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 rounded-lg glass-input text-xs text-slate-300 cursor-pointer"
          >
            <option value="" className="bg-slate-900">All Statuses</option>
            <option value="READY" className="bg-slate-900">Ready</option>
            <option value="PROCESSING" className="bg-slate-900">Processing</option>
            <option value="FAILED" className="bg-slate-900">Failed</option>
            <option value="ARCHIVED" className="bg-slate-900">Archived</option>
          </select>

          {/* Department Filter */}
          <select
            value={departmentFilter}
            onChange={(e) => setDepartmentFilter(e.target.value)}
            className="px-3 py-2 rounded-lg glass-input text-xs text-slate-300 cursor-pointer"
          >
            <option value="" className="bg-slate-900">All Departments</option>
            <option value="Registrar Office" className="bg-slate-900">Registrar Office</option>
            <option value="Student Housing" className="bg-slate-900">Student Housing</option>
            <option value="Finance & Accounts" className="bg-slate-900">Finance & Accounts</option>
            <option value="Career Development Cell" className="bg-slate-900">Career Development Cell</option>
            <option value="University Library" className="bg-slate-900">University Library</option>
          </select>

          <button
            onClick={loadDocuments}
            className="p-2 rounded-lg glass-input text-slate-400 hover:text-white"
            title="Refresh list"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Documents Table */}
      <div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/80 text-slate-400 uppercase tracking-wider font-semibold border-b border-slate-800">
              <tr>
                <th className="py-3.5 px-4">Title & Filename</th>
                <th className="py-3.5 px-4">Department</th>
                <th className="py-3.5 px-4">Category</th>
                <th className="py-3.5 px-4">Chunks</th>
                <th className="py-3.5 px-4">Status</th>
                <th className="py-3.5 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredDocs.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-slate-500">
                    {loading ? "Loading documents..." : "No documents found."}
                  </td>
                </tr>
              ) : (
                filteredDocs.map((doc) => (
                  <tr key={doc.id} className="hover:bg-slate-900/50 transition-colors">
                    <td className="py-3.5 px-4">
                      <Link
                        href={`/documents/${doc.id}`}
                        className="font-medium text-slate-200 hover:text-cyan-400 transition-colors"
                      >
                        {doc.title}
                      </Link>
                      <div className="text-[11px] text-slate-500 font-mono mt-0.5">
                        {doc.original_filename} ({Math.round(doc.file_size / 1024)} KB)
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-slate-300">
                      {doc.department || "University Wide"}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">
                        {doc.category || "General"}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-mono text-emerald-400 font-semibold">
                      {doc.chunk_count}
                    </td>
                    <td className="py-3.5 px-4">
                      {getStatusBadge(doc.status)}
                    </td>
                    <td className="py-3.5 px-4 text-right space-x-1">
                      <Link
                        href={`/documents/${doc.id}`}
                        className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-cyan-400 inline-block"
                        title="View chunks"
                      >
                        <ChevronRight className="w-4 h-4" />
                      </Link>
                      <button
                        onClick={() => handleReprocess(doc.id)}
                        className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-emerald-400"
                        title="Reprocess RAG pipeline"
                      >
                        <RefreshCw className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleToggleArchive(doc.id, doc.status)}
                        className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-amber-400"
                        title={doc.status === "ARCHIVED" ? "Activate" : "Archive"}
                      >
                        <Archive className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(doc.id)}
                        className="p-1.5 rounded hover:bg-rose-500/10 text-slate-400 hover:text-rose-400"
                        title="Delete"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Upload Modal */}
      {uploadModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-in fade-in">
          <div className="w-full max-w-lg rounded-2xl glass-panel-glow bg-slate-900 border border-slate-700 shadow-2xl p-6 relative">
            <button
              onClick={() => setUploadModalOpen(false)}
              className="absolute top-4 right-4 p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-xl bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
                <Upload className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-slate-100 text-base">Upload College Document</h3>
                <p className="text-xs text-slate-400">Supported formats: PDF, DOCX, TXT, MD (Max 25MB)</p>
              </div>
            </div>

            {uploadError && (
              <div className="mb-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                <span>{uploadError}</span>
              </div>
            )}

            <form onSubmit={handleUpload} className="space-y-4 text-xs">
              <div>
                <label className="block font-medium text-slate-300 mb-1">Document Display Title</label>
                <input
                  type="text"
                  required
                  value={uploadTitle}
                  onChange={(e) => setUploadTitle(e.target.value)}
                  placeholder="e.g. Examination Timetable Winter 2026"
                  className="w-full px-3 py-2 rounded-lg glass-input text-xs text-white placeholder:text-slate-600"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-medium text-slate-300 mb-1">Department</label>
                  <input
                    type="text"
                    value={uploadDept}
                    onChange={(e) => setUploadDept(e.target.value)}
                    placeholder="e.g. Registrar Office"
                    className="w-full px-3 py-2 rounded-lg glass-input text-xs text-white placeholder:text-slate-600"
                  />
                </div>
                <div>
                  <label className="block font-medium text-slate-300 mb-1">Category</label>
                  <input
                    type="text"
                    value={uploadCategory}
                    onChange={(e) => setUploadCategory(e.target.value)}
                    placeholder="e.g. Academic, Housing"
                    className="w-full px-3 py-2 rounded-lg glass-input text-xs text-white placeholder:text-slate-600"
                  />
                </div>
              </div>

              <div>
                <label className="block font-medium text-slate-300 mb-1">Select File</label>
                <input
                  type="file"
                  required
                  accept=".pdf,.docx,.doc,.txt,.md"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="w-full px-3 py-2 rounded-lg glass-input text-xs text-slate-300 file:mr-3 file:py-1 file:px-3 file:rounded-md file:border-0 file:text-xs file:bg-cyan-500/20 file:text-cyan-300 hover:file:bg-cyan-500/30 cursor-pointer"
                />
              </div>

              <div className="pt-4 border-t border-slate-800 flex items-center justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setUploadModalOpen(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isUploading}
                  className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-500 to-teal-500 text-white font-semibold shadow-md shadow-cyan-500/20 hover:from-cyan-600 hover:to-teal-600 disabled:opacity-50"
                >
                  {isUploading ? "Processing RAG..." : "Upload & Ingest"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
