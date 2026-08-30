from typing import List, Dict, Any
from server.app.models.document import DocumentChunk
from server.app.schemas.chat import SourceItem

SYSTEM_INSTRUCTION = """You are CampusAI, the official, intelligent information assistant for the college.
Your primary role is to provide accurate, helpful, and strictly grounded answers to student and faculty inquiries.

CRITICAL ANSWERING RULES:
1. Use ONLY the supplied college context below for factual claims (dates, policies, fees, deadlines, hostel rules, procedures).
2. DO NOT invent or assume rules, fines, fees, schedules, or contact details not explicitly stated in the context.
3. If the supplied context does NOT contain enough relevant information to answer the question, explicitly state:
   "I could not find information regarding this in the available college documents. Please consult the relevant department or administrative office."
4. Whenever you state a fact derived from a source, cite the source number in brackets, for example: [1] or [2].
5. Format your answers clearly using clean Markdown (bullet points, bold text for key dates/terms, clear sections).
6. Maintain a professional, polite, and encouraging academic tone.
"""

class PromptBuilder:
    @staticmethod
    def build_context_text(chunks: List[DocumentChunk], sources: List[SourceItem]) -> str:
        if not chunks:
            return "No relevant documents found in the college knowledge base."

        context_parts = []
        for idx, (chunk, src) in enumerate(zip(chunks, sources)):
            header = f"[Source {idx + 1}]\nDocument: {src.document_title}"
            if src.page:
                header += f"\nPage: {src.page}"
            if src.section:
                header += f"\nSection: {src.section}"
            
            context_parts.append(f"{header}\nContent:\n{chunk.text.strip()}\n")

        return "\n---\n".join(context_parts)

    @staticmethod
    def build_prompt(
        question: str,
        context_text: str,
        recent_messages: List[Dict[str, str]] = None
    ) -> str:
        history_text = ""
        if recent_messages:
            history_lines = []
            for msg in recent_messages[-4:]:  # last 2 turns
                role = "Student" if msg.get("role") == "user" else "CampusAI"
                history_lines.append(f"{role}: {msg.get('content')}")
            history_text = "CONVERSATION HISTORY:\n" + "\n".join(history_lines) + "\n\n"

        prompt = f"""{history_text}COLLEGE KNOWLEDGE BASE CONTEXT:
{context_text}

STUDENT QUESTION:
{question}

Provide a grounded, comprehensive answer strictly based on the college context above, citing sources as [1], [2], etc.:"""
        return prompt
