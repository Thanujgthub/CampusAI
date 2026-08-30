import sys
import os

# Auto-reexec inside the project's .venv if running with system Python
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
venv_python = os.path.join(root_dir, ".venv", "Scripts", "python.exe")
if os.path.exists(venv_python) and os.path.normcase(sys.executable) != os.path.normcase(venv_python):
    import subprocess
    sys.exit(subprocess.call([venv_python] + sys.argv))

# Add root directory to sys.path
sys.path.append(root_dir)

from server.app.db.session import SessionLocal, init_db
from server.app.repositories.user_repository import UserRepository
from server.app.services.auth_service import AuthService

def seed_users():
    init_db()
    db = SessionLocal()
    try:
        # Seed Admin
        admin_email = "admin@campusai.edu"
        admin = UserRepository.get_by_email(db, admin_email)
        if not admin:
            admin = UserRepository.create(
                db=db,
                name="Campus Administrator",
                email=admin_email,
                password_hash=AuthService.hash_password("Admin@123456"),
                role="admin"
            )
            print(f"[Seed] Created Admin: {admin.email} (Password: Admin@123456)")
        else:
            print(f"[Seed] Admin already exists: {admin.email}")

        # Seed Student
        student_email = "student@campusai.edu"
        student = UserRepository.get_by_email(db, student_email)
        if not student:
            student = UserRepository.create(
                db=db,
                name="Alex Morgan",
                email=student_email,
                password_hash=AuthService.hash_password("Student@123456"),
                role="student"
            )
            print(f"[Seed] Created Student: {student.email} (Password: Student@123456)")
        else:
            print(f"[Seed] Student already exists: {student.email}")

    finally:
        db.close()

if __name__ == "__main__":
    seed_users()
