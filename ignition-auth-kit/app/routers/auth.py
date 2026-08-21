from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.rate_limit import check_rate_limit
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database import get_db
from app.models.session import Session as SessionModel
from app.models.user import User
from app.schemas.token import AccessTokenOnly, RefreshRequest, TokenPair
from app.schemas.user import UserCreate, UserLogin, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _issue_tokens(user: User, db: Session) -> TokenPair:
    access_token = create_access_token(subject=user.id, extra_claims={"role": user.role.value})
    refresh_token = create_refresh_token(subject=user.id)

    db.add(SessionModel(user_id=user.id, refresh_token=refresh_token))
    db.commit()

    return TokenPair(access_token=access_token, refresh_token=refresh_token)


@router.post("/login", response_model=TokenPair)
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    check_rate_limit(request, key_suffix="login")

    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    return _issue_tokens(user, db)


@router.post("/refresh", response_model=AccessTokenOnly)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    token_data = decode_token(payload.refresh_token)
    if token_data is None or token_data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    session = (
        db.query(SessionModel)
        .filter(SessionModel.refresh_token == payload.refresh_token, SessionModel.revoked.is_(None))
        .first()
    )
    if session is None:
        raise HTTPException(status_code=401, detail="Refresh token revoked or unknown")

    user = db.query(User).filter(User.id == token_data.get("sub")).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User no longer active")

    new_access_token = create_access_token(subject=user.id, extra_claims={"role": user.role.value})
    return AccessTokenOnly(access_token=new_access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    from datetime import datetime, timezone

    session = db.query(SessionModel).filter(SessionModel.refresh_token == payload.refresh_token).first()
    if session:
        session.revoked = datetime.now(timezone.utc)
        db.commit()
    return None


@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user
