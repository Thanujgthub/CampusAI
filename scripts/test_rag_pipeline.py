import sys
import os

# Auto-reexec inside the project's .venv if running with system Python
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
venv_python = os.path.join(root_dir, ".venv", "Scripts", "python.exe")
if os.path.exists(venv_python) and os.path.normcase(sys.executable) != os.path.normcase(venv_python):
    import subprocess
    sys.exit(subprocess.call([venv_python] + sys.argv))

import json

# Ensure utf-8 stdout for Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add root directory to sys.path
sys.path.append(root_dir)

from fastapi.testclient import TestClient
from server.app.main import app

def run_tests():
    print("=" * 60, flush=True)
    print("CampusAI — Production RAG Pipeline Verification Suite", flush=True)
    print("=" * 60, flush=True)

    client = TestClient(app)
    passed = 0
    failed = 0

    def assert_test(name: str, condition: bool, details: str = ""):
        nonlocal passed, failed
        if condition:
            print(f"  ✓ PASS: {name}", flush=True)
            passed += 1
        else:
            print(f"  ✗ FAIL: {name} — {details}", flush=True)
            failed += 1

    # 1. Health Endpoint
    print("\n[Step 1] System Health & Database Connectivity...")
    res = client.get("/api/health")
    assert_test("Health check status 200", res.status_code == 200, f"Got {res.status_code}")
    data = res.json()
    assert_test("Database status connected", data.get("database") == "connected", f"Got {data.get('database')}")

    # 2. Authentication & RBAC
    print("\n[Step 2] Authentication & Role-Based Access Control...")
    student_res = client.post("/api/auth/login", json={"email": "student@campusai.edu", "password": "Student@123456"})
    assert_test("Student login succeeds", student_res.status_code == 200, f"Got {student_res.status_code}")
    student_token = student_res.json().get("access_token")

    admin_res = client.post("/api/auth/login", json={"email": "admin@campusai.edu", "password": "Admin@123456"})
    assert_test("Admin login succeeds", admin_res.status_code == 200, f"Got {admin_res.status_code}")
    admin_token = admin_res.json().get("access_token")

    # Unauthorized check
    unauth_res = client.get("/api/admin/analytics/overview")
    assert_test("Unauthorized request rejected (401)", unauth_res.status_code == 401, f"Got {unauth_res.status_code}")

    # Student blocked from admin route
    blocked_res = client.get("/api/admin/analytics/overview", headers={"Authorization": f"Bearer {student_token}"})
    assert_test("Student blocked from admin route (403)", blocked_res.status_code == 403, f"Got {blocked_res.status_code}")

    # Admin access allowed
    admin_allowed = client.get("/api/admin/analytics/overview", headers={"Authorization": f"Bearer {admin_token}"})
    assert_test("Admin can access analytics (200)", admin_allowed.status_code == 200, f"Got {admin_allowed.status_code}")

    # 3. Known RAG Questions
    print("\n[Step 3] Grounded RAG Query Verification...")
    
    # Query A: Exam Dates
    exam_res = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"message": "When do semester examinations begin?", "stream": False}
    )
    assert_test("Exam query status 200", exam_res.status_code == 200)
    exam_data = exam_res.json()
    assert_test("Exam answer status is completed", exam_data.get("status") == "completed")
    has_calendar = any("Academic Calendar" in s.get("document_title", "") for s in exam_data.get("sources", []))
    assert_test("Retrieved Academic Calendar 2026-27 source", has_calendar)
    assert_test("Exam answer has citations", "[" in exam_data.get("content", ""))

    # Query B: Hostel Curfew
    curfew_res = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"message": "What are the curfew hours for hostel students?", "stream": False}
    )
    assert_test("Curfew query status 200", curfew_res.status_code == 200)
    curfew_data = curfew_res.json()
    assert_test("Curfew answer status is completed", curfew_data.get("status") == "completed")
    has_hostel = any("Hostel" in s.get("document_title", "") for s in curfew_data.get("sources", []))
    assert_test("Retrieved Hostel Handbook source", has_hostel)
    assert_test("Curfew answer contains gate closing timings", "10:00" in curfew_data.get("content", "") or "curfew" in curfew_data.get("content", "").lower())

    # Query C: Library Borrowing
    lib_res = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"message": "What are the book borrowing limits for undergraduate students?", "stream": False}
    )
    assert_test("Library query status 200", lib_res.status_code == 200)
    lib_data = lib_res.json()
    assert_test("Library answer status is completed", lib_data.get("status") == "completed")
    has_lib = any("Library" in s.get("document_title", "") for s in lib_data.get("sources", []))
    assert_test("Retrieved Library Rules source", has_lib)

    # 4. Unknown Question Safety Handling (Zero Hallucination)
    print("\n[Step 4] Unknown-Question Safety Handling (Zero Hallucination)...")
    unk_res = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"message": "What is the policy for bringing pet turtles into classrooms?", "stream": False}
    )
    assert_test("Unknown question status 200", unk_res.status_code == 200)
    unk_data = unk_res.json()
    assert_test("Unknown question status marked 'unknown'", unk_data.get("status") == "unknown")
    assert_test("Unknown question returns zero sources", len(unk_data.get("sources", [])) == 0)
    assert_test("Official college fallback disclaimer returned", "not find" in unk_data.get("content", "").lower() or "knowledge base" in unk_data.get("content", "").lower())

    # 5. Real-Time Streaming (SSE) Verification
    print("\n[Step 5] Real-Time Streaming Responses (SSE)...")
    stream_res = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"message": "When is the fall semester 2026 instruction period?", "stream": True}
    )
    assert_test("Streaming status 200", stream_res.status_code == 200)
    assert_test("Content-Type is text/event-stream", "text/event-stream" in stream_res.headers.get("content-type", ""))
    
    stream_events = []
    for line in stream_res.text.splitlines():
        line = line.strip()
        if line.startswith("data: "):
            try:
                evt = json.loads(line[6:])
                stream_events.append(evt.get("type"))
            except Exception:
                pass

    assert_test("Emitted 'retrieval_started'", "retrieval_started" in stream_events)
    assert_test("Emitted 'retrieval_completed'", "retrieval_completed" in stream_events)
    assert_test("Emitted 'token' events", "token" in stream_events)
    assert_test("Emitted 'sources' event", "sources" in stream_events)
    assert_test("Emitted 'generation_completed'", "generation_completed" in stream_events)

    print("\n" + "=" * 60)
    print(f"Results: {passed} PASSED, {failed} FAILED")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)
    else:
        print("All Verification Tests Completed Successfully!")

if __name__ == "__main__":
    run_tests()
