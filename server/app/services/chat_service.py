import json
import time
from typing import Generator, Dict, Any, Optional
from sqlalchemy.orm import Session
from server.app.models.user import User
from server.app.schemas.chat import ChatRequest, SourceItem
from server.app.repositories.conversation_repository import ConversationRepository
from server.app.rag.retrieval.retriever import RetrievalService
from server.app.rag.prompting.prompter import PromptBuilder, SYSTEM_INSTRUCTION
from server.app.rag.grounding.unknown_handler import UnknownQuestionHandler
from server.app.services.llm_service import get_llm_service
from server.app.models.analytics import RetrievalLog
from server.app.config import settings

class ChatService:
    @staticmethod
    def process_chat_message(
        db: Session,
        user: User,
        request: ChatRequest
    ) -> Dict[str, Any]:
        """Synchronous RAG chat execution."""
        # 1. Conversation setup
        conversation_id = request.conversation_id
        if not conversation_id:
            conv = ConversationRepository.create_conversation(db, user.id, title=request.message[:40] + "...")
            conversation_id = conv.id

        # 2. Persist User Message
        ConversationRepository.create_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=request.message
        )

        # 3. Retrieve recent history for context
        history = [
            {"role": m.role, "content": m.content}
            for m in ConversationRepository.get_conversation(db, conversation_id).messages[-5:]
        ]

        # 4. Semantic Retrieval
        filters = request.filters.model_dump() if request.filters else None
        chunks, sources, retrieval_latency = RetrievalService.retrieve(
            db=db,
            query=request.message,
            filters=filters
        )

        # 5. Check Unknown-Question Conditions
        is_unknown = UnknownQuestionHandler.should_trigger_unknown(chunks, sources)
        start_gen = time.time()

        if is_unknown:
            answer = UnknownQuestionHandler.get_unknown_answer(request.message)
            status = "unknown"
            sources_to_return = []
        else:
            context_text = PromptBuilder.build_context_text(chunks, sources)
            prompt = PromptBuilder.build_prompt(request.message, context_text, history)
            llm = get_llm_service()
            answer = llm.generate(prompt, SYSTEM_INSTRUCTION)
            
            if "could not find" in answer.lower() or "not found" in answer.lower():
                status = "unknown"
                sources_to_return = []
            else:
                status = "completed"
                sources_to_return = sources

        gen_latency = round((time.time() - start_gen) * 1000, 2)

        # 6. Persist Assistant Message + Sources
        asst_msg = ConversationRepository.create_message(
            db=db,
            conversation_id=conversation_id,
            role="assistant",
            content=answer,
            model=settings.LLM_MODEL,
            status=status
        )

        if sources_to_return:
            sources_data = [
                {
                    "chunk_id": chunk.id,
                    "relevance_score": src.relevance_score,
                    "excerpt": src.excerpt
                }
                for chunk, src in zip(chunks, sources_to_return)
            ]
            ConversationRepository.add_message_sources(db, asst_msg.id, sources_data)

        # 7. Log retrieval diagnostics
        avg_score = sum(s.relevance_score or 0.0 for s in sources) / max(1, len(sources))
        retrieval_log = RetrievalLog(
            message_id=asst_msg.id,
            query=request.message,
            top_k=len(chunks),
            selected_count=len(sources_to_return),
            average_score=round(avg_score, 4),
            latency_ms=retrieval_latency + gen_latency
        )
        db.add(retrieval_log)
        db.commit()

        return {
            "id": asst_msg.id,
            "conversation_id": conversation_id,
            "role": "assistant",
            "content": answer,
            "model": settings.LLM_MODEL,
            "status": status,
            "sources": sources_to_return,
            "created_at": asst_msg.created_at
        }

    @staticmethod
    def stream_chat_message(
        db: Session,
        user: User,
        request: ChatRequest
    ) -> Generator[str, None, None]:
        """
        Streaming RAG chat execution using Server-Sent Events (SSE).
        Emits steps: retrieval_started, retrieval_completed, token, sources, completed.
        """
        conversation_id = request.conversation_id
        if not conversation_id:
            conv = ConversationRepository.create_conversation(db, user.id, title=request.message[:40] + "...")
            conversation_id = conv.id

        # Persist user message
        ConversationRepository.create_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=request.message
        )

        # Emit retrieval started
        yield f"data: {json.dumps({'type': 'retrieval_started', 'data': {'conversation_id': conversation_id}})}\n\n"

        filters = request.filters.model_dump() if request.filters else None
        chunks, sources, retrieval_latency = RetrievalService.retrieve(
            db=db,
            query=request.message,
            filters=filters
        )

        # Emit retrieval completed
        yield f"data: {json.dumps({'type': 'retrieval_completed', 'data': {'source_count': len(sources), 'latency_ms': retrieval_latency}})}\n\n"

        is_unknown = UnknownQuestionHandler.should_trigger_unknown(chunks, sources)
        accumulated_text = ""

        yield f"data: {json.dumps({'type': 'generation_started'})}\n\n"

        if is_unknown:
            answer = UnknownQuestionHandler.get_unknown_answer(request.message)
            for word in answer.split(" "):
                token = word + " "
                accumulated_text += token
                yield f"data: {json.dumps({'type': 'token', 'data': token})}\n\n"
                time.sleep(0.02)
            sources_to_return = []
            status = "unknown"
        else:
            history = [
                {"role": m.role, "content": m.content}
                for m in ConversationRepository.get_conversation(db, conversation_id).messages[-5:]
            ]
            context_text = PromptBuilder.build_context_text(chunks, sources)
            prompt = PromptBuilder.build_prompt(request.message, context_text, history)
            llm = get_llm_service()

            for token in llm.stream_generate(prompt, SYSTEM_INSTRUCTION):
                accumulated_text += token
                yield f"data: {json.dumps({'type': 'token', 'data': token})}\n\n"
            
            if "could not find" in accumulated_text.lower() or "not found" in accumulated_text.lower():
                status = "unknown"
                sources_to_return = []
            else:
                status = "completed"
                sources_to_return = sources

        # Emit sources
        serialized_sources = [s.model_dump() for s in sources_to_return]
        yield f"data: {json.dumps({'type': 'sources', 'data': serialized_sources})}\n\n"

        # Persist assistant message
        asst_msg = ConversationRepository.create_message(
            db=db,
            conversation_id=conversation_id,
            role="assistant",
            content=accumulated_text.strip(),
            model=settings.LLM_MODEL,
            status=status
        )

        if sources_to_return:
            sources_data = [
                {
                    "chunk_id": chunk.id,
                    "relevance_score": src.relevance_score,
                    "excerpt": src.excerpt
                }
                for chunk, src in zip(chunks, sources_to_return)
            ]
            ConversationRepository.add_message_sources(db, asst_msg.id, sources_data)

        # Log retrieval diagnostics
        avg_score = sum(s.relevance_score or 0.0 for s in sources) / max(1, len(sources))
        retrieval_log = RetrievalLog(
            message_id=asst_msg.id,
            query=request.message,
            top_k=len(chunks),
            selected_count=len(sources_to_return),
            average_score=round(avg_score, 4),
            latency_ms=retrieval_latency
        )
        db.add(retrieval_log)
        db.commit()

        yield f"data: {json.dumps({'type': 'generation_completed', 'data': {'message_id': asst_msg.id, 'conversation_id': conversation_id}})}\n\n"
