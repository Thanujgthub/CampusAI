"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  Sparkles,
  ArrowRight,
  ShieldCheck,
  Search,
  Database,
  Cpu,
  FileCheck,
  CheckCircle2,
  Calendar,
  Home,
  CreditCard,
  Briefcase,
  BookOpen,
  ChevronRight
} from "lucide-react";

export default function LandingPage() {
  const [activePipelineStep, setActivePipelineStep] = useState(3);

  const pipelineSteps = [
    {
      title: "1. Institutional Ingestion",
      icon: <Database className="w-5 h-5 text-emerald-400" />,
      desc: "Official PDFs, DOCX tables, and notices are validated, cleaned, and parsed."
    },
    {
      title: "2. Semantic Chunking",
      icon: <FileCheck className="w-5 h-5 text-teal-400" />,
      desc: "Structured into deterministic 750-token semantic chunks preserving sections and pages."
    },
    {
      title: "3. Vector Embedding",
      icon: <Cpu className="w-5 h-5 text-cyan-400" />,
      desc: "High-dimensional embeddings indexed in PostgreSQL with pgvector cosine distance."
    },
    {
      title: "4. Similarity Retrieval",
      icon: <Search className="w-5 h-5 text-indigo-400" />,
      desc: "Top-K chunks retrieved with strict similarity thresholds, eliminating irrelevant noise."
    },
    {
      title: "5. Grounded Generation",
      icon: <Sparkles className="w-5 h-5 text-violet-400" />,
      desc: "LLM synthesizes response strictly from retrieved context and cites exact sources."
    }
  ];

  const sampleQueries = [
    {
      icon: <Calendar className="w-4 h-4 text-emerald-400" />,
      query: "When are the final semester end examinations?",
      doc: "Academic Calendar 2026-27 (Page 1)"
    },
    {
      icon: <Home className="w-4 h-4 text-cyan-400" />,
      query: "What time do hostel entrance gates close at night?",
      doc: "Campus Hostel Handbook & Code of Conduct (Sec 1)"
    },
    {
      icon: <CreditCard className="w-4 h-4 text-indigo-400" />,
      query: "What is the CGPA required for merit scholarships?",
      doc: "Tuition & Fee Schedule 2026-27 (Sec 3)"
    },
    {
      icon: <Briefcase className="w-4 h-4 text-amber-400" />,
      query: "What is the One Student, One Job Offer policy?",
      doc: "Placement & CDC Policy 2026 (Sec 2)"
    }
  ];

  return (
    <div className="flex-1 flex flex-col relative overflow-hidden">
      {/* Background ambient lighting */}
      <div className="absolute -top-40 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-gradient-to-tr from-emerald-500/15 via-cyan-500/10 to-transparent blur-3xl rounded-full pointer-events-none" />
      <div className="absolute top-96 -right-40 w-96 h-96 bg-indigo-500/10 blur-3xl rounded-full pointer-events-none" />

      {/* Hero Section */}
      <section className="relative pt-20 pb-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full text-center">
        {/* Status Pill */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-medium mb-8 backdrop-blur-md animate-pulse-glow">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          Production-Ready College RAG Assistant • Spec Driven
        </div>

        {/* Title */}
        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-white max-w-5xl mx-auto leading-[1.15]">
          The College Assistant That{" "}
          <span className="gradient-text-cyber">Never Hallucinates.</span>
        </h1>

        {/* Subtitle */}
        <p className="mt-6 text-lg sm:text-xl text-slate-300 max-w-3xl mx-auto leading-relaxed">
          CampusAI connects students directly to official college knowledge. Built with a verified{" "}
          <span className="text-emerald-400 font-semibold">Retrieval-Augmented Generation (RAG)</span>{" "}
          pipeline using PostgreSQL and pgvector, every answer is strictly grounded in verified institutional notices with traceable citations.
        </p>

        {/* CTA Buttons */}
        <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
          <Link
            href="/chat"
            className="flex items-center gap-2 px-7 py-3.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-semibold text-base shadow-xl shadow-emerald-500/25 hover:from-emerald-600 hover:to-teal-600 transition-all hover:scale-105 active:scale-95"
          >
            <Sparkles className="w-5 h-5" />
            Launch Campus Chatbot
            <ArrowRight className="w-4 h-4 ml-1" />
          </Link>

          <Link
            href="/login"
            className="flex items-center gap-2 px-6 py-3.5 rounded-xl bg-slate-900/80 border border-slate-700 text-slate-200 font-medium text-base hover:bg-slate-800 hover:text-white transition-all"
          >
            Admin / Student Sign In
          </Link>
        </div>

        {/* Trust Badges */}
        <div className="mt-14 pt-8 border-t border-slate-800/80 flex flex-wrap items-center justify-center gap-8 text-xs text-slate-400">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            100% Grounded in Official College Docs
          </div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-cyan-400" />
            Zero Unsupported Hallucinations
          </div>
          <div className="flex items-center gap-2">
            <Database className="w-4 h-4 text-indigo-400" />
            Native pgvector Semantic Search
          </div>
        </div>
      </section>

      {/* Interactive RAG Pipeline Visualization */}
      <section className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
        <div className="text-center mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">
            How The RAG Architecture Works
          </h2>
          <p className="mt-2 text-slate-400 text-sm max-w-2xl mx-auto">
            Unlike generic chatbots that guess facts, CampusAI executes a multi-stage retrieval pipeline before generating a single word.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          {pipelineSteps.map((step, idx) => (
            <div
              key={idx}
              onClick={() => setActivePipelineStep(idx)}
              className={`cursor-pointer p-4 rounded-xl transition-all ${
                activePipelineStep === idx
                  ? "glass-panel-glow bg-slate-900/90 border-emerald-500/40"
                  : "glass-panel bg-slate-950/40 hover:bg-slate-900/50"
              }`}
            >
              <div className="flex items-center gap-3 mb-2">
                <div className="p-2 rounded-lg bg-slate-800/80 border border-slate-700">
                  {step.icon}
                </div>
                <div className="font-semibold text-xs text-slate-200">{step.title}</div>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">{step.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Sample Verified Queries */}
      <section className="py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
        <div className="glass-panel rounded-2xl p-6 sm:p-10 border border-slate-800 bg-gradient-to-b from-slate-900/60 to-slate-950/80">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
            <div>
              <h3 className="text-xl sm:text-2xl font-bold text-white">
                Pre-Loaded Official Knowledge Base
              </h3>
              <p className="text-slate-400 text-sm mt-1">
                Explore real questions answered with verified citations from official university documents.
              </p>
            </div>
            <Link
              href="/chat"
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-400 hover:text-emerald-300 transition-colors"
            >
              Ask your own question <ChevronRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {sampleQueries.map((item, idx) => (
              <Link
                key={idx}
                href="/chat"
                className="group flex flex-col justify-between p-4 rounded-xl bg-slate-900/70 border border-slate-800 hover:border-emerald-500/30 hover:bg-slate-800/60 transition-all"
              >
                <div className="flex items-start gap-3">
                  <div className="p-2 rounded-lg bg-slate-800 border border-slate-700/80 group-hover:scale-105 transition-transform">
                    {item.icon}
                  </div>
                  <div>
                    <div className="font-medium text-sm text-slate-100 group-hover:text-emerald-300 transition-colors">
                      &ldquo;{item.query}&rdquo;
                    </div>
                    <div className="mt-2 text-xs font-mono text-slate-400 flex items-center gap-1">
                      <BookOpen className="w-3 h-3 text-emerald-400" />
                      <span>{item.doc}</span>
                    </div>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-slate-800/80 py-8 px-4 text-center text-xs text-slate-500">
        <p>© 2026 CampusAI. Spec Driven Development • Enterprise RAG College Platform.</p>
        <p className="mt-1">PostgreSQL • pgvector • FastAPI • Next.js • Tailwind CSS</p>
      </footer>
    </div>
  );
}
