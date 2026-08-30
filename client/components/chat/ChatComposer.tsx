"use client";

import React, { useState, useRef, useEffect } from "react";
import { Send, Sparkles, Filter, Calendar, Home, CreditCard, Briefcase } from "lucide-react";

interface ChatComposerProps {
  onSendMessage: (message: string, departmentFilter?: string) => void;
  disabled: boolean;
  streamingStatus?: string | null;
}

export default function ChatComposer({
  onSendMessage,
  disabled,
  streamingStatus,
}: ChatComposerProps) {
  const [input, setInput] = useState("");
  const [selectedDept, setSelectedDept] = useState<string>("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const suggestionChips = [
    { label: "Exam dates 2026-27", icon: <Calendar className="w-3 h-3 text-emerald-400" /> },
    { label: "Hostel curfew hours", icon: <Home className="w-3 h-3 text-cyan-400" /> },
    { label: "Merit scholarship CGPA", icon: <CreditCard className="w-3 h-3 text-indigo-400" /> },
    { label: "Placement eligibility", icon: <Briefcase className="w-3 h-3 text-amber-400" /> },
  ];

  const departments = [
    { label: "All Departments", value: "" },
    { label: "Registrar Office", value: "Registrar Office" },
    { label: "Student Housing", value: "Student Housing" },
    { label: "Finance & Accounts", value: "Finance & Accounts" },
    { label: "Career Development Cell", value: "Career Development Cell" },
    { label: "University Library", value: "University Library" },
  ];

  const handleSend = () => {
    if (!input.trim() || disabled) return;
    onSendMessage(input.trim(), selectedDept || undefined);
    setInput("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Auto-grow textarea
  const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto px-4 pb-4">
      {/* Streaming Status Pill */}
      {streamingStatus && (
        <div className="mb-2 flex items-center justify-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono animate-pulse">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
            <span>{streamingStatus}</span>
          </div>
        </div>
      )}

      {/* Suggested Quick Question Chips */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-none">
        {suggestionChips.map((chip, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => onSendMessage(chip.label, selectedDept || undefined)}
            disabled={disabled}
            className="shrink-0 inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900/80 border border-slate-800 text-slate-300 hover:text-emerald-300 hover:border-emerald-500/30 text-xs transition-all active:scale-95 disabled:opacity-50"
          >
            {chip.icon}
            <span>{chip.label}</span>
          </button>
        ))}
      </div>

      {/* Main Composer Box */}
      <div className="relative rounded-2xl glass-panel-glow bg-slate-950/80 border border-slate-700/80 p-2.5 shadow-2xl focus-within:border-emerald-500/50 transition-all">
        <textarea
          ref={textareaRef}
          value={input}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Ask any question about college rules, exams, fees, hostels, or policies..."
          rows={1}
          className="w-full bg-transparent text-slate-100 placeholder:text-slate-500 text-sm focus:outline-none resize-none px-2 pt-1.5 min-h-[44px]"
        />

        <div className="flex items-center justify-between pt-2 border-t border-slate-800/60 px-1">
          {/* Department Filter Selector */}
          <div className="flex items-center gap-1.5">
            <Filter className="w-3.5 h-3.5 text-slate-500" />
            <select
              value={selectedDept}
              onChange={(e) => setSelectedDept(e.target.value)}
              className="bg-transparent text-xs text-slate-400 focus:outline-none hover:text-slate-200 cursor-pointer"
            >
              {departments.map((dept, i) => (
                <option key={i} value={dept.value} className="bg-slate-900 text-slate-200">
                  {dept.label}
                </option>
              ))}
            </select>
          </div>

          {/* Send Button */}
          <button
            type="button"
            onClick={handleSend}
            disabled={!input.trim() || disabled}
            className="p-2 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-md shadow-emerald-500/20 hover:from-emerald-600 hover:to-teal-600 transition-all active:scale-95 disabled:opacity-30 disabled:pointer-events-none"
            title="Send question (Enter)"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="text-center text-[10px] text-slate-500 mt-2">
        CampusAI answers exclusively from verified university documents and cites institutional sources.
      </div>
    </div>
  );
}
