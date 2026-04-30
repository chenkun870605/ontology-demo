from fastapi import APIRouter, HTTPException, status
from ..db import get_db
from ..auth import verify_password, create_access_token, get_current_user
from ..models import LoginRequest, LoginResponse
from fastapi import Depends

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest):
    conn = get_db()
    try:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (req.username,)).fetchone()
        if not user or not verify_password(req.password, user["hashed_password"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
        token = create_access_token(req.username)
        return LoginResponse(access_token=token, username=req.username)
    finally:
        conn.close()


@router.get("/me")
def get_me(username: str = Depends(get_current_user)):
    return {"username": username}
