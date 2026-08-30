"use client";

import React, { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  User,
  Mail,
  Shield,
  GraduationCap,
  Calendar,
  LogOut,
  CheckCircle2,
  Lock
} from "lucide-react";

export default function ProfilePage() {
  const { user, loading: authLoading, logout, isAdmin } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!authLoading && !user) {
      router.push("/login");
    }
  }, [user, authLoading]);

  if (authLoading || !user) {
    return (
      <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
        Loading user profile...
      </div>
    );
  }

  return (
    <div className="flex-1 py-12 px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto w-full">
      <div className="glass-panel-glow rounded-2xl p-8 border border-slate-800 bg-slate-950/80 shadow-2xl relative overflow-hidden">
        {/* Background glow */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/10 blur-3xl rounded-full pointer-events-none" />

        {/* Profile Card Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6 pb-8 border-b border-slate-800">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-emerald-500 to-cyan-500 flex items-center justify-center text-white text-2xl font-bold shadow-lg shadow-emerald-500/20">
              {user.name.charAt(0)}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl font-bold text-white tracking-tight">{user.name}</h1>
                <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-medium bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 capitalize">
                  {user.role}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1 flex items-center gap-1.5 font-mono">
                <Mail className="w-3.5 h-3.5 text-slate-500" /> {user.email}
              </p>
            </div>
          </div>

          <button
            onClick={logout}
            className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs font-semibold hover:bg-rose-500/20 transition-all active:scale-95 self-start sm:self-auto"
          >
            <LogOut className="w-4 h-4" /> Sign Out
          </button>
        </div>

        {/* Permissions & Role Information */}
        <div className="py-8">
          <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-4">
            Role Privileges & Access Level
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex items-start gap-3">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-slate-200 block">RAG Query Access</span>
                <span className="text-slate-400 text-[11px] mt-0.5 block">
                  Ask official college queries with grounded source citations and real-time streaming.
                </span>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex items-start gap-3">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-slate-200 block">Conversation History</span>
                <span className="text-slate-400 text-[11px] mt-0.5 block">
                  Persist and review past question-and-answer interactions.
                </span>
              </div>
            </div>

            {isAdmin ? (
              <>
                <div className="p-4 rounded-xl bg-slate-900/60 border border-cyan-500/30 flex items-start gap-3">
                  <Shield className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold text-cyan-300 block">Knowledge Ingestion (Admin)</span>
                    <span className="text-slate-400 text-[11px] mt-0.5 block">
                      Upload, chunk, embed, activate, archive, and delete official institutional documents.
                    </span>
                  </div>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/60 border border-indigo-500/30 flex items-start gap-3">
                  <Shield className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold text-indigo-300 block">System Analytics (Admin)</span>
                    <span className="text-slate-400 text-[11px] mt-0.5 block">
                      Access retrieval telemetry, latency metrics, and user feedback logs.
                    </span>
                  </div>
                </div>
              </>
            ) : (
              <div className="p-4 rounded-xl bg-slate-900/30 border border-slate-800 flex items-start gap-3 opacity-60">
                <Lock className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
                <div>
                  <span className="font-semibold text-slate-400 block">Admin Privileges</span>
                  <span className="text-slate-500 text-[11px] mt-0.5 block">
                    Document uploads and system telemetry restricted to administrative staff.
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Footer Account Details */}
        <div className="pt-6 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-500 font-mono">
          <span>Account ID: {user.id}</span>
          <span>Status: {user.is_active ? "Active" : "Disabled"}</span>
        </div>
      </div>
    </div>
  );
}
