"use client";

import React, { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import {
  Conversation,
  ChatMessage,
  SourceItem,
  apiRequest,
  getAuthToken
} from "@/lib/api";
import ChatSidebar from "@/components/chat/ChatSidebar";
import MessageItem from "@/components/chat/MessageItem";
import ChatComposer from "@/components/chat/ChatComposer";
import SourceModal from "@/components/chat/SourceModal";
import {
  GraduationCap,
  Sparkles,
  Menu,
  BookOpen,
  Calendar,
  Home,
  CreditCard,
  Briefcase
} from "lucide-react";

export default function ChatPage() {
  const { user, loading: authLoading } = useAuth();
  const router = useRouter();

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingStatus, setStreamingStatus] = useState<string | null>(null);
  const [selectedSource, setSelectedSource] = useState<SourceItem | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingStatus]);

  // Load conversations on mount
  useEffect(() => {
    if (!authLoading && !user) {
      router.push("/login");
      return;
    }

    if (user) {
      loadConversations();
    }
  }, [user, authLoading]);

  const loadConversations = async () => {
    try {
      const list = await apiRequest<Conversation[]>("/api/conversations");
      setConversations(list);
    } catch (err) {
      console.warn("Failed to load conversations:", err);
    }
  };

  const loadConversationMessages = async (convId: string) => {
    setLoadingMessages(true);
    setActiveConversationId(convId);
    try {
      const details = await apiRequest<Conversation>(`/api/conversations/${convId}`);
      setMessages(details.messages || []);
    } catch (err) {
      console.warn("Failed to load conversation details:", err);
    } finally {
      setLoadingMessages(false);
    }
  };

  const handleNewConversation = () => {
    setActiveConversationId(null);
    setMessages([]);
  };

  const handleDeleteConversation = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await apiRequest(`/api/conversations/${id}`, { method: "DELETE" });
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeConversationId === id) {
        handleNewConversation();
      }
    } catch (err) {
      console.warn("Failed to delete conversation:", err);
    }
  };

  const handleSendMessage = async (text: string, departmentFilter?: string) => {
    if (!text.trim() || isStreaming) return;

    // 1. Optimistically append user message
    const tempUserMsg: ChatMessage = {
      id: `temp_${Date.now()}`,
      conversation_id: activeConversationId || "pending",
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };

    const tempAsstMsg: ChatMessage = {
      id: `temp_asst_${Date.now()}`,
      conversation_id: activeConversationId || "pending",
      role: "assistant",
      content: "",
      sources: [],
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, tempUserMsg, tempAsstMsg]);
    setIsStreaming(true);
    setStreamingStatus("Searching college knowledge base...");

    const token = getAuthToken();
    const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          conversation_id: activeConversationId,
          message: text,
          filters: departmentFilter ? { department: departmentFilter } : null,
          stream: true,
        }),
      });

      if (!response.ok || !response.body) {
        throw new Error("Chat request failed");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";
      let accumulatedText = "";
      let newConvId = activeConversationId;
      let finalSources: SourceItem[] = [];

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop() || "";

        for (const block of lines) {
          const match = block.match(/^data:\s*(.+)$/m);
          if (!match) continue;

          try {
            const event = JSON.parse(match[1]);

            if (event.type === "retrieval_started") {
              if (event.data?.conversation_id && !activeConversationId) {
                newConvId = event.data.conversation_id;
                setActiveConversationId(newConvId);
              }
              setStreamingStatus("Searching college knowledge base...");
            } else if (event.type === "retrieval_completed") {
              setStreamingStatus(
                `Found ${event.data.source_count} relevant sources (${event.data.latency_ms}ms)...`
              );
            } else if (event.type === "generation_started") {
              setStreamingStatus("Generating grounded response...");
            } else if (event.type === "token") {
              accumulatedText += event.data;
              setMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  last.content = accumulatedText;
                }
                return updated;
              });
            } else if (event.type === "sources") {
              finalSources = event.data;
              setMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  last.sources = finalSources;
                }
                return updated;
              });
            } else if (event.type === "generation_completed") {
              setStreamingStatus(null);
              if (event.data?.message_id) {
                setMessages((prev) => {
                  const updated = [...prev];
                  const last = updated[updated.length - 1];
                  if (last && last.role === "assistant") {
                    last.id = event.data.message_id;
                  }
                  return updated;
                });
              }
            }
          } catch (jsonErr) {
            // ignore partial json
          }
        }
      }

      // Reload conversation list to display new conversation
      loadConversations();
    } catch (err) {
      console.error("Streaming error:", err);
      setMessages((prev) => {
        const updated = [...prev];
        const last = updated[updated.length - 1];
        if (last && last.role === "assistant") {
          last.content =
            "Sorry, there was an error processing your question. Please ensure the backend is running and try again.";
        }
        return updated;
      });
    } finally {
      setIsStreaming(false);
      setStreamingStatus(null);
    }
  };

  return (
    <div className="flex-1 flex overflow-hidden relative">
      {/* Sidebar */}
      <ChatSidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        onSelectConversation={loadConversationMessages}
        onNewConversation={handleNewConversation}
        onDeleteConversation={handleDeleteConversation}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col h-[calc(100vh-4rem)] overflow-hidden bg-radial-grid">
        {/* Top Header bar with Mobile Sidebar Toggle */}
        <div className="h-12 border-b border-slate-800/80 px-4 flex items-center justify-between bg-slate-950/60 backdrop-blur-md">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setSidebarOpen(true)}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 md:hidden"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400" />
              <span className="text-xs font-semibold text-slate-200">CampusAI Assistant</span>
              <span className="text-[10px] text-slate-500">• Strictly Grounded</span>
            </div>
          </div>
        </div>

        {/* Messages Container */}
        <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4 max-w-4xl w-full mx-auto">
          {messages.length === 0 ? (
            /* Empty State */
            <div className="flex flex-col items-center justify-center min-h-[60vh] text-center px-4">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-emerald-500/20 via-teal-500/10 to-cyan-500/20 border border-emerald-500/30 flex items-center justify-center mb-6 shadow-xl shadow-emerald-500/10 animate-pulse-glow">
                <GraduationCap className="w-9 h-9 text-emerald-400" />
              </div>
              <h2 className="text-2xl font-bold text-white tracking-tight">
                Ask CampusAI
              </h2>
              <p className="text-sm text-slate-400 max-w-md mt-2 leading-relaxed">
                Your direct portal to verified college schedules, hostel rules, tuition fee policies, and placements.
              </p>

              {/* Suggestions Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-8 max-w-xl w-full text-left">
                {[
                  {
                    icon: <Calendar className="w-4 h-4 text-emerald-400" />,
                    text: "When are the final semester end examinations?",
                  },
                  {
                    icon: <Home className="w-4 h-4 text-cyan-400" />,
                    text: "What are the hostel gate curfew hours?",
                  },
                  {
                    icon: <CreditCard className="w-4 h-4 text-indigo-400" />,
                    text: "What are the merit scholarship CGPA requirements?",
                  },
                  {
                    icon: <Briefcase className="w-4 h-4 text-amber-400" />,
                    text: "What is the CDC placement eligibility cutoff?",
                  },
                ].map((item, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSendMessage(item.text)}
                    className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-emerald-500/30 hover:bg-slate-900 transition-all flex items-start gap-2.5 text-xs text-slate-300 hover:text-emerald-300 text-left"
                  >
                    <span className="shrink-0 mt-0.5">{item.icon}</span>
                    <span>{item.text}</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* Message List */
            messages.map((msg, idx) => (
              <MessageItem
                key={msg.id || idx}
                message={msg}
                onViewSource={(src) => setSelectedSource(src)}
              />
            ))
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Chat Composer */}
        <ChatComposer
          onSendMessage={handleSendMessage}
          disabled={isStreaming}
          streamingStatus={streamingStatus}
        />
      </div>

      {/* Source Inspection Modal */}
      <SourceModal source={selectedSource} onClose={() => setSelectedSource(null)} />
    </div>
  );
}
