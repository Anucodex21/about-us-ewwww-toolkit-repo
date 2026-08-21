from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/protected-example", response_model=UserOut)
def protected_example(current_user: User = Depends(get_current_user)):
    """Any authenticated user with a valid access token can reach this."""
    return current_user


@router.get("/admin-only", response_model=List[UserOut])
def list_all_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Only users with role=admin can reach this."""
    return db.query(User).all()
