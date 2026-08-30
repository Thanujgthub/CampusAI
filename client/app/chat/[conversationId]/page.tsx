"use client";

import { use } from "react";
import ChatPage from "../page";

export default function ConversationViewPage({
  params,
}: {
  params: Promise<{ conversationId: string }>;
}) {
  const resolvedParams = use(params);
  return <ChatPage />;
}
