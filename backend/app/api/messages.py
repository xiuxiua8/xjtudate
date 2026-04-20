from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, desc
from typing import List
from app.core.database import get_db
from app.models.user import User
from app.models.message import Message
from app.schemas import MessageCreate, MessageResponse, ConversationResponse
from app.services.auth import get_current_verified_user
from datetime import datetime

router = APIRouter(prefix="/messages", tags=["消息"])

@router.post("/send", response_model=MessageResponse)
async def send_message(
    data: MessageCreate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """发送消息给匹配对象"""
    # 检查是否已匹配
    if not current_user.is_matched or not current_user.matched_with:
        raise HTTPException(status_code=400, detail="你还没有匹配对象")
    
    # 获取接收者
    result = await db.execute(select(User).where(User.id == current_user.matched_with))
    receiver = result.scalar_one_or_none()
    
    if not receiver:
        raise HTTPException(status_code=404, detail="匹配对象不存在")
    
    # 创建消息
    message = Message(
        sender_id=current_user.id,
        receiver_id=receiver.id,
        sender_anonymous_id=current_user.public_id,
        receiver_anonymous_id=receiver.public_id,
        content=data.content
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    
    return message

@router.get("/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """获取会话列表"""
    if not current_user.is_matched or not current_user.matched_with:
        return []
    
    # 获取匹配对象
    result = await db.execute(select(User).where(User.id == current_user.matched_with))
    partner = result.scalar_one_or_none()
    
    if not partner:
        return []
    
    # 获取最新消息
    result = await db.execute(
        select(Message).where(
            or_(
                and_(Message.sender_id == current_user.id, Message.receiver_id == partner.id),
                and_(Message.sender_id == partner.id, Message.receiver_id == current_user.id)
            )
        ).order_by(Message.created_at.desc()).limit(1)
    )
    last_msg = result.scalar_one_or_none()
    
    # 获取未读数
    result = await db.execute(
        select(Message).where(
            Message.sender_id == partner.id,
            Message.receiver_id == current_user.id,
            Message.is_read == False
        )
    )
    unread_count = len(result.scalars().all())
    
    return [{
        "partner_anonymous_id": partner.public_id,
        "partner_nickname": partner.nickname or "匿名用户",
        "last_message": last_msg.content if last_msg else None,
        "last_message_time": last_msg.created_at if last_msg else None,
        "unread_count": unread_count
    }]

@router.get("/history/{partner_anonymous_id}", response_model=List[MessageResponse])
async def get_message_history(
    partner_anonymous_id: str,
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """获取与某个用户的聊天历史"""
    # 获取对方用户
    result = await db.execute(select(User).where(User.public_id == partner_anonymous_id))
    partner = result.scalar_one_or_none()
    
    if not partner:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 检查是否是匹配对象
    if current_user.matched_with != partner.id:
        raise HTTPException(status_code=403, detail="你们不是匹配对象")
    
    # 获取消息历史
    result = await db.execute(
        select(Message).where(
            or_(
                and_(Message.sender_id == current_user.id, Message.receiver_id == partner.id),
                and_(Message.sender_id == partner.id, Message.receiver_id == current_user.id)
            )
        ).order_by(Message.created_at.desc()).offset(offset).limit(limit)
    )
    messages = result.scalars().all()
    
    # 标记消息为已读
    for msg in messages:
        if msg.receiver_id == current_user.id and not msg.is_read:
            msg.is_read = True
    await db.commit()
    
    return list(reversed(messages))

@router.post("/mark-read/{partner_anonymous_id}")
async def mark_as_read(
    partner_anonymous_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """标记消息为已读"""
    result = await db.execute(select(User).where(User.public_id == partner_anonymous_id))
    partner = result.scalar_one_or_none()
    
    if not partner:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    result = await db.execute(
        select(Message).where(
            Message.sender_id == partner.id,
            Message.receiver_id == current_user.id,
            Message.is_read == False
        )
    )
    messages = result.scalars().all()
    
    for msg in messages:
        msg.is_read = True
    await db.commit()
    
    return {"message": f"已标记 {len(messages)} 条消息为已读"}
