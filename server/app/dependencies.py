from typing import List, Optional
from fastapi import Depends, Header
from sqlalchemy.orm import Session
from server.app.db.session import get_db
from server.app.services.auth_service import AuthService
from server.app.repositories.user_repository import UserRepository
from server.app.models.user import User
from server.app.utils.exceptions import AuthRequiredException, ForbiddenException

def get_token_from_header(authorization: Optional[str] = Header(None)) -> str:
    if not authorization:
        raise AuthRequiredException("Authorization header is missing")
    
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise AuthRequiredException("Invalid authorization header format. Expected 'Bearer <token>'")
    
    return parts[1]

def get_current_user(
    token: str = Depends(get_token_from_header),
    db: Session = Depends(get_db)
) -> User:
    payload = AuthService.decode_token(token)
    if not payload:
        raise AuthRequiredException("Invalid or expired authentication token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise AuthRequiredException("Token missing user identifier")
    
    user = UserRepository.get_by_id(db, user_id)
    if not user:
        raise AuthRequiredException("User associated with this token was not found")
    
    if not user.is_active:
        raise ForbiddenException("This account is inactive")
    
    return user

def require_role(allowed_roles: List[str]):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenException(f"Access restricted to roles: {', '.join(allowed_roles)}")
        return current_user
    return role_checker

def get_optional_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not authorization:
        return None
    try:
        parts = authorization.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            payload = AuthService.decode_token(parts[1])
            if payload and "sub" in payload:
                return UserRepository.get_by_id(db, payload["sub"])
    except Exception:
        pass
    return None
