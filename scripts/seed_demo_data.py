import sys
import os

# Auto-reexec inside the project's .venv if running with system Python
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
venv_python = os.path.join(root_dir, ".venv", "Scripts", "python.exe")
if os.path.exists(venv_python) and os.path.normcase(sys.executable) != os.path.normcase(venv_python):
    import subprocess
    sys.exit(subprocess.call([venv_python] + sys.argv))

import hashlib

# Add root directory to sys.path
sys.path.append(root_dir)

from server.app.db.session import SessionLocal, init_db
from server.app.repositories.user_repository import UserRepository
from server.app.repositories.document_repository import DocumentRepository
from server.app.services.storage_service import StorageService
from server.app.services.ingestion_service import IngestionService

DEMO_DOCUMENTS = [
    {
        "title": "Academic Calendar 2026-27",
        "filename": "academic_calendar_2026_27.txt",
        "category": "Academic",
        "department": "Registrar Office",
        "academic_year": "2026-27",
        "content": """# CAMPUS ACADEMIC CALENDAR 2026-27
Office of the University Registrar

## 1. Fall Semester 2026
- Commencement of Classes: Monday, August 10, 2026
- Course Registration & Add/Drop Deadline: Monday, August 24, 2026
- Mid-Term Examination Week: October 12, 2026 to October 17, 2026
- Last Day of Instruction: Friday, November 27, 2026
- Preparatory Study Leave: November 28, 2026 to December 6, 2026
- Final Semester End Examinations: December 7, 2026 to December 19, 2026
- Winter Vacation: December 20, 2026 to January 17, 2027
- Announcement of Semester Results: Monday, January 5, 2027

## 2. Spring Semester 2027
- Commencement of Classes: Monday, January 18, 2027
- Add/Drop Course Deadline: Friday, January 29, 2027
- Annual University Cultural Fest (CampusFest): February 25-27, 2027
- Spring Break: March 15, 2027 to March 20, 2027
- Mid-Term Examinations: March 22, 2027 to March 27, 2027
- Final Semester End Examinations: May 10, 2027 to May 22, 2027
- Summer Internship & Project Term: June 1, 2027 to July 25, 2027

## 3. Official University Holidays
- Independence Day: August 15, 2026
- Mahatma Gandhi Jayanti: October 2, 2026
- Diwali Break: November 8 to November 12, 2026
- Republic Day: January 26, 2027
- Holi Festival: March 23, 2027
"""
    },
    {
        "title": "Campus Hostel Handbook & Code of Conduct",
        "filename": "hostel_handbook_2026.txt",
        "category": "Campus Life",
        "department": "Student Housing",
        "academic_year": "2026-27",
        "content": """# CAMPUS HOSTEL HANDBOOK & RESIDENTIAL GUIDELINES
Office of the Chief Warden & Student Welfare

## 1. Curfew Hours and Gate Timings
- Weekday Curfew (Monday through Friday): Hostel entrance gates close strictly at 10:00 PM.
- Weekend Curfew (Saturday and Sunday): Gates close at 10:30 PM.
- Late Entry Regulations: Students arriving after curfew must report to the security checkpoint and record their entry in the register. Accumulating more than two late entries per semester triggers an official notice to the faculty advisor.

## 2. Visitor Regulations
- Daytime Visitors: Non-resident students and immediate family are permitted in the hostel common reception lounge between 9:00 AM and 6:00 PM only.
- Room Access: Visitors are strictly prohibited from entering individual student rooms.
- Overnight Guests: Strictly disallowed under all circumstances without 48-hour advance written approval from the Chief Warden.

## 3. Lost Key Policy and Maintenance Fines
- Lost Room Key Card / Physical Brass Key: Replacement fee is strictly $25 (twenty-five dollars) or ₹500. The fine must be paid at the student residential office within 48 hours to receive an electronic replacement key.
- Electrical Appliance Policy: Electric kettles and study lamps are permitted. Immersion water heaters, hot plates, induction stoves, and high-wattage space heaters are strictly prohibited. Unauthorized appliances will be confiscated with a $50 fine.

## 4. Dining Hall (Mess) Timings
- Breakfast: 7:30 AM – 9:15 AM
- Lunch: 12:00 PM – 2:00 PM
- Evening Snacks: 4:45 PM – 5:45 PM
- Dinner: 7:30 PM – 9:30 PM

## 5. Quiet Hours
- Quiet hours are observed every night from 11:00 PM to 6:00 AM. Loud music, shouting, and disruptive corridor activities during quiet hours are subject to disciplinary action.
"""
    },
    {
        "title": "Admissions & Tuition Fee Schedule 2026-27",
        "filename": "fee_structure_2026_27.txt",
        "category": "Finance",
        "department": "Finance & Accounts",
        "academic_year": "2026-27",
        "content": """# UNIVERSITY TUITION & FEE STRUCTURE (ACADEMIC YEAR 2026-27)
Office of the Bursar & Financial Aid

## 1. Undergraduate Tuition and Compulsory Fees
- B.Tech / B.S. Engineering Tuition: $6,500 per semester (or ₹1,25,000 for domestic students).
- Computer Science and Data Science Lab Fee: $450 per semester.
- Campus Health & Medical Insurance: $200 per academic year.
- Student Activity & Sports Council Fee: $150 per academic year.
- One-time Refundable Caution Deposit: $500 (refundable upon graduation).

## 2. Payment Deadlines and Installment Schedules
- Fall Semester 2026 Tuition Deadline: Wednesday, August 5, 2026.
- Spring Semester 2027 Tuition Deadline: Friday, January 8, 2027.
- Late Payment Penalty: An administrative late fee of $50 per week is levied on overdue balances starting from day 6 after the deadline. Accounts with 30+ days overdue balance are subject to temporary LMS portal suspension.

## 3. Merit Scholarships
- Dean's Gold Merit Fellowship: 100% full tuition waiver for students achieving top 1% rank in national entrance examinations.
- High Academic Achievement Scholarship: 35% tuition waiver for current enrolled students who maintain a cumulative grade point average (CGPA) of 3.80 / 4.0 or above.
- Renewal: Evaluated annually at the end of each spring semester.

## 4. Financial Aid & Work-Study Programs
- Need-based grants provide up to 50% tuition assistance for students whose total family annual income does not exceed $45,000.
- On-campus student work-study roles (Library Assistant, IT Lab Proctor) offer hourly stipends of $16/hour for up to 15 hours per week.
"""
    },
    {
        "title": "Placement & Career Development Cell Policy",
        "filename": "placement_cell_policy_2026.txt",
        "category": "Placements",
        "department": "Career Development Cell",
        "academic_year": "2026-27",
        "content": """# CAMPUS PLACEMENT & INTERNSHIP POLICY
Career Development & Corporate Relations Cell

## 1. Student Eligibility Criteria
- Final year students enrolled in full-time degree programs are eligible to participate in campus recruitment drives.
- Minimum Academic Benchmark: Overall CGPA of 6.50 (or 2.75 / 4.0) with zero active academic arrears/backlogs at the time of interview rounds.
- Attendance: Minimum 80% attendance in CDC soft-skills training workshops and mock coding assessments.

## 2. One Student, One Job Offer Policy
- To ensure maximum equitable employment opportunities for the entire graduating batch, the college enforces a strict "One Student, One Job Offer" protocol.
- Once a student secures a Tier-1 job offer (annual compensation exceeding $75,000 or ₹12 LPA), they are immediately de-registered from all subsequent recruitment drives.
- Dream Offer Exception: Students holding a standard offer (< $75,000) may appear for up to two verified "Dream Companies" offering at least 50% higher CTC.

## 3. Placement Drive Protocols and Dress Code
- Dress Code: Formal business attire is mandatory for all in-person interviews and video conferencing calls.
- Punctuality: Candidates must report 15 minutes prior to the announced company presentation schedule.
- Rejecting an accepted offer without formal written consent of the placement director results in revocation of placement cell assistance and alumni recommendation letters.
"""
    },
    {
        "title": "Central University Library Rules & Digital Access",
        "filename": "library_rules_2026.txt",
        "category": "Academic",
        "department": "University Library",
        "academic_year": "2026-27",
        "content": """# UNIVERSITY CENTRAL LIBRARY REGULATIONS
Department of Library Services & Digital Repositories

## 1. Operating Hours
- Regular Semesters (Monday to Friday): 8:00 AM – 11:00 PM
- Weekends (Saturday & Sunday): 9:00 AM – 6:00 PM
- Examination Months (November, December, April, May): Reading Hall open 24 hours daily with valid student digital ID card access.

## 2. Book Borrowing Privileges & Limits
- Undergraduate Students: Allowed up to 4 books for a loan duration of 14 days.
- Postgraduate & Master's Students: Allowed up to 6 books for a duration of 21 days.
- Ph.D. Research Scholars: Allowed up to 10 books for 30 days.
- Books may be renewed once online through the library portal if no reservation hold exists.

## 3. Overdue Fines and Lost Book Penalties
- Daily Overdue Fine: $0.50 per book per calendar day past the due date.
- Lost or Severely Damaged Materials: The borrower is responsible for replacing the exact edition or paying 150% of the current market retail price plus a $15 administrative processing charge.

## 4. Digital Research Subscriptions & Remote Access
- The library provides institutional remote access via OpenAthens / College SSO to major research repositories including IEEE Xplore, ACM Digital Library, SpringerLink, Elsevier ScienceDirect, and JSTOR.
- High-performance computing workstations on Floor 2 are reservable in 2-hour blocks for computational research and data analysis.
"""
    }
]

def seed_demo_data():
    init_db()
    db = SessionLocal()
    try:
        admin = UserRepository.get_by_email(db, "admin@campusai.edu")
        admin_id = admin.id if admin else None

        upload_dir = StorageService.get_upload_dir()
        print(f"[Seed] Upload directory: {upload_dir}")

        for doc_info in DEMO_DOCUMENTS:
            existing = db.query(DocumentRepository.get_by_id(db, doc_info["title"]))
            # Check by title
            docs_match = DocumentRepository.list_documents(db, search=doc_info["title"])
            if docs_match:
                print(f"[Seed] Document '{doc_info['title']}' already exists, skipping creation.")
                continue

            content_bytes = doc_info["content"].strip().encode("utf-8")
            content_hash = hashlib.sha256(content_bytes).hexdigest()
            storage_key = f"{content_hash}_{doc_info['filename']}"
            file_path = os.path.join(upload_dir, storage_key)

            with open(file_path, "wb") as f:
                f.write(content_bytes)

            doc = DocumentRepository.create(
                db=db,
                title=doc_info["title"],
                original_filename=doc_info["filename"],
                mime_type="text/plain",
                file_size=len(content_bytes),
                storage_key=storage_key,
                content_hash=content_hash,
                category=doc_info["category"],
                department=doc_info["department"],
                academic_year=doc_info["academic_year"],
                uploaded_by=admin_id,
                status="UPLOADED"
            )

            print(f"[Seed] Processing RAG pipeline for: {doc.title}...")
            success = IngestionService.process_document(doc.id)
            if success:
                print(f"[Seed] Successfully indexed: {doc.title}")
            else:
                print(f"[Seed] Failed indexing: {doc.title}")

    finally:
        db.close()

if __name__ == "__main__":
    seed_demo_data()
