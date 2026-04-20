from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import timedelta
from urllib.parse import quote
from app.core.database import get_db
from app.core.config import settings
from app.core.database import init_db
from app.models.user import User
from app.schemas import UserCreate, UserLogin, UserResponse, Token, UserUpdate, UserPublic
from app.services.auth import (
    get_password_hash, verify_password, create_access_token, 
    get_current_user, get_current_verified_user
)
from app.services.email import send_verification_email, generate_verification_token

router = APIRouter(prefix="/auth", tags=["认证"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    # 检查邮箱是否已存在
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="该邮箱已注册")
    
    # 创建用户
    verification_token = generate_verification_token()
    user = User(
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        verification_token=verification_token
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    # 发送验证邮件
    await send_verification_email(user.email, verification_token)
    
    return user

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """用户登录"""
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    
    access_token = create_access_token(data={"sub": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/verify")
async def verify_email(token: str = Query(...), db: AsyncSession = Depends(get_db)):
    """验证邮箱"""
    result = await db.execute(select(User).where(User.verification_token == token))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=400, detail="无效的验证链接")
    
    already_verified = user.email_verified
    if not already_verified:
        user.email_verified = True
        user.verification_token = None
        await db.commit()
    
    redirect_url = f"{settings.PUBLIC_BASE_URL}/app.html?verified=1&email={quote(user.email)}"
    return RedirectResponse(url=redirect_url, status_code=status.HTTP_303_SEE_OTHER)

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_verified_user)):
    """获取当前用户信息"""
    return current_user

@router.put("/me", response_model=UserResponse)
async def update_me(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """更新用户信息"""
    if update_data.nickname is not None:
        current_user.nickname = update_data.nickname
    if update_data.gender is not None:
        current_user.gender = update_data.gender
    if update_data.bio is not None:
        current_user.bio = update_data.bio
    
    await db.commit()
    await db.refresh(current_user)
    return current_user

@router.post("/resend-verification")
async def resend_verification(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """重新发送验证邮件"""
    if current_user.email_verified:
        raise HTTPException(status_code=400, detail="邮箱已验证")
    
    verification_token = generate_verification_token()
    current_user.verification_token = verification_token
    await db.commit()
    
    await send_verification_email(current_user.email, verification_token)
    
    return {"message": "验证邮件已发送"}
