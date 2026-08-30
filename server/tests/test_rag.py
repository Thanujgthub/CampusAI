import pytest
from server.app.db.session import SessionLocal
from server.app.repositories.document_repository import DocumentRepository
from server.app.repositories.chunk_repository import ChunkRepository
from server.app.rag.retrieval.retriever import RetrievalService
from server.app.rag.grounding.unknown_handler import UnknownQuestionHandler
from server.app.services.auth_service import AuthService
from server.app.models.user import User

@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_auth_password_and_jwt():
    raw_pass = "TestPassword@123"
    hashed = AuthService.hash_password(raw_pass)
    assert AuthService.verify_password(raw_pass, hashed) is True
    assert AuthService.verify_password("WrongPassword", hashed) is False

    user = User(id="test_uid_123", email="tester@campusai.edu", role="student", name="Tester")
    token = AuthService.create_access_token(user)
    payload = AuthService.decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test_uid_123"
    assert payload["role"] == "student"

def test_retrieval_known_question_exam_schedule(db_session):
    question = "When are the final semester end examinations?"
    chunks, sources, latency = RetrievalService.retrieve(db_session, question, top_k=5)
    
    assert len(chunks) > 0
    assert len(sources) > 0
    
    # Check that retrieved content contains December or Examination
    found_keywords = any("December" in c.text or "Examination" in c.text for c in chunks)
    assert found_keywords is True

    # Ensure it's not marked as unknown
    is_unknown = UnknownQuestionHandler.should_trigger_unknown(chunks, sources)
    assert is_unknown is False

def test_retrieval_hostel_curfew(db_session):
    question = "What are the hostel gate closing curfew hours?"
    chunks, sources, latency = RetrievalService.retrieve(db_session, question, top_k=5)
    
    assert len(chunks) > 0
    found_curfew = any("10:00 PM" in c.text or "curfew" in c.text.lower() for c in chunks)
    assert found_curfew is True

def test_retrieval_unknown_question(db_session):
    question = "Can students keep pet turtles in the classroom?"
    chunks, sources, latency = RetrievalService.retrieve(db_session, question, similarity_threshold=0.6)
    
    # Either no chunks pass 0.6 similarity threshold or unknown is triggered
    is_unknown = UnknownQuestionHandler.should_trigger_unknown(chunks, sources)
    assert is_unknown is True
