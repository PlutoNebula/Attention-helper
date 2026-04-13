from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.auth import RegisterRequest, UserResponse
from app.core.security import verify_password, get_password_hash

class AuthService:
    def authenticate_user(self, db: Session, email: str, password: str):
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return False
        if not verify_password(password, user.password_hash):
            return False
        return user

    def create_user(self, db: Session, user: RegisterRequest):
        hashed_password = get_password_hash(user.password)
        db_user = User(email=user.email, password_hash=hashed_password, name=user.name)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    def get_user(self, db: Session, user_id: int):
        return db.query(User).filter(User.id == user_id).first()