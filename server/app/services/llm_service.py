import time
import re
from abc import ABC, abstractmethod
from typing import Generator, Optional
import google.generativeai as genai
from openai import OpenAI
from server.app.config import settings

class BaseLLMService(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_instruction: str) -> str:
        pass

    @abstractmethod
    def stream_generate(self, prompt: str, system_instruction: str) -> Generator[str, None, None]:
        pass

class GeminiLLMService(BaseLLMService):
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or settings.LLM_API_KEY
        self.model_name = model or settings.LLM_MODEL or "gemini-3.6-flash"
        if not self.model_name.startswith("models/"):
            self.model_name = f"models/{self.model_name}"
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def generate(self, prompt: str, system_instruction: str) -> str:
        model = genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )
        response = model.generate_content(prompt)
        return response.text

    def stream_generate(self, prompt: str, system_instruction: str) -> Generator[str, None, None]:
        model = genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_instruction
        )
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text

class OpenAILLMService(BaseLLMService):
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or settings.LLM_API_KEY
        self.model_name = model or settings.LLM_MODEL or "gpt-4o-mini"
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def generate(self, prompt: str, system_instruction: str) -> str:
        if not self.client:
            raise ValueError("OpenAI API key not configured")
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content or ""

    def stream_generate(self, prompt: str, system_instruction: str) -> Generator[str, None, None]:
        if not self.client:
            raise ValueError("OpenAI API key not configured")
        stream = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )
        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content

class FallbackLLMService(BaseLLMService):
    """
    Offline extractive fallback for zero-setup demo & local testing.
    Extracts key grounded sentences from the supplied prompt context
    and streams them smoothly.
    """
    def _extract_grounded_text(self, prompt: str) -> str:
        if "No relevant documents found" in prompt:
            return (
                "I could not find information regarding this question in the official college knowledge base. "
                "Please check with the relevant department office."
            )

        # Extract content between COLLEGE KNOWLEDGE BASE CONTEXT and STUDENT QUESTION
        parts = prompt.split("COLLEGE KNOWLEDGE BASE CONTEXT:")
        if len(parts) < 2:
            return "College information is currently being processed."

        context_body = parts[1].split("STUDENT QUESTION:")[0].strip()
        student_question = parts[1].split("STUDENT QUESTION:")[1].split("\n\n")[0].strip() if len(parts[1].split("STUDENT QUESTION:")) > 1 else ""

        # Check keyword overlap for fallback offline mode
        stop_words = {"what", "when", "where", "who", "which", "how", "is", "are", "the", "a", "an", "for", "to", "in", "on", "at", "of", "and", "or", "do", "does", "can", "could", "would", "should", "student", "college", "university"}
        q_tokens = [w.lower() for w in re.findall(r"\b[a-zA-Z]{3,}\b", student_question) if w.lower() not in stop_words]
        matched_tokens = [w for w in q_tokens if w in context_body.lower()]

        if q_tokens and len(matched_tokens) == 0:
            return (
                "I could not find information regarding this question in the official college knowledge base. "
                "To ensure you receive accurate details, please verify your question or reach out to the "
                "relevant college department or student administration office."
            )

        sources = context_body.split("---")
        
        answer_parts = ["Based on the official college documents, here is the relevant information:\n"]
        for idx, src in enumerate(sources[:3]):
            lines = [l.strip() for l in src.strip().split("\n") if l.strip()]
            doc_name = "Document"
            content_lines = []
            for l in lines:
                if l.startswith("Document:"):
                    doc_name = l.replace("Document:", "").strip()
                elif not l.startswith("[Source") and not l.startswith("Page:") and not l.startswith("Section:") and not l.startswith("Content:"):
                    content_lines.append(l)

            if content_lines:
                snippet = " ".join(content_lines[:3])
                answer_parts.append(f"• **{doc_name}**: {snippet} [{idx + 1}]")

        return "\n\n".join(answer_parts)

    def generate(self, prompt: str, system_instruction: str) -> str:
        return self._extract_grounded_text(prompt)

    def stream_generate(self, prompt: str, system_instruction: str) -> Generator[str, None, None]:
        text = self._extract_grounded_text(prompt)
        words = text.split(" ")
        for i in range(0, len(words), 3):
            chunk = " ".join(words[i:i+3]) + " "
            time.sleep(0.03)  # natural typing simulation
            yield chunk

def get_llm_service() -> BaseLLMService:
    provider = settings.LLM_PROVIDER.lower()
    api_key = settings.LLM_API_KEY

    if provider == "gemini" and api_key:
        try:
            return GeminiLLMService(api_key=api_key)
        except Exception as e:
            print(f"[Warning] Failed to initialize GeminiLLMService: {e}. Using fallback.")
            return FallbackLLMService()
    elif provider == "openai" and api_key:
        try:
            return OpenAILLMService(api_key=api_key)
        except Exception as e:
            print(f"[Warning] Failed to initialize OpenAILLMService: {e}. Using fallback.")
            return FallbackLLMService()

    return FallbackLLMService()
