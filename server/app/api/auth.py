from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from server.app.db.session import get_db
from server.app.schemas.user import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse
)
from server.app.repositories.user_repository import UserRepository
from server.app.services.auth_service import AuthService
from server.app.dependencies import get_current_user
from server.app.models.user import User
from server.app.utils.exceptions import AppException, InvalidCredentialsException

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(request: UserRegisterRequest, db: Session = Depends(get_db)):
    existing = UserRepository.get_by_email(db, request.email)
    if existing:
        raise AppException(
            code="VALIDATION_ERROR",
            message="An account with this email address already exists",
            status_code=400
        )
    
    hashed_password = AuthService.hash_password(request.password)
    user = UserRepository.create(
        db=db,
        name=request.name,
        email=request.email,
        password_hash=hashed_password,
        role=request.role.value if request.role else "student"
    )
    
    access_token = AuthService.create_access_token(user)
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

@router.post("/login", response_model=TokenResponse)
def login(request: UserLoginRequest, db: Session = Depends(get_db)):
    user = UserRepository.get_by_email(db, request.email)
    if not user or not AuthService.verify_password(request.password, user.password_hash):
        raise InvalidCredentialsException()
    
    if not user.is_active:
        raise AppException(
            code="FORBIDDEN",
            message="This account has been disabled. Please contact the college administrator.",
            status_code=403
        )
    
    UserRepository.update_last_login(db, user.id)
    access_token = AuthService.create_access_token(user)
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    # Standard stateless JWT logout confirmation
    return {"message": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
