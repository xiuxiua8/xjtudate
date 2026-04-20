from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.services.auth import get_current_verified_user
from app.services.matching import MatchingService
from app.schemas import UserPublic
import json

router = APIRouter(prefix="/matching", tags=["匹配"])

@router.post("/run")
async def run_matching(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """手动触发匹配（仅用于测试，生产环境应定时运行）"""
    # 检查用户是否已完成问卷
    if not current_user.questionnaire:
        raise HTTPException(status_code=400, detail="请先完成问卷")
    
    if current_user.is_matched:
        raise HTTPException(status_code=400, detail="你已经匹配过了")
    
    # 获取候选用户
    result = await db.execute(
        select(User).where(
            User.email_verified == True,
            User.is_matched == False,
            User.questionnaire != None,
            User.id != current_user.id
        )
    )
    candidates = result.scalars().all()
    
    if not candidates:
        return {"message": "暂无可匹配的用户，请耐心等待"}
    
    # 找到最佳匹配
    best_match, score = await MatchingService.find_best_match(current_user, candidates)
    
    if not best_match:
        return {"message": "暂未找到合适的匹配，请耐心等待"}
    
    # 更新匹配状态
    current_user.is_matched = True
    current_user.matched_with = best_match.id
    best_match.is_matched = True
    best_match.matched_with = current_user.id
    
    await db.commit()
    
    return {
        "message": f"匹配成功！契合度：{score:.1f}%",
        "matched": True,
        "partner": {
            "nickname": best_match.nickname or "匿名用户",
            "public_id": best_match.public_id
        }
    }

@router.get("/partner")
async def get_my_partner(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """获取我的匹配对象信息"""
    if not current_user.is_matched or not current_user.matched_with:
        raise HTTPException(status_code=400, detail="你还没有匹配")
    
    result = await db.execute(select(User).where(User.id == current_user.matched_with))
    partner = result.scalar_one_or_none()
    
    if not partner:
        raise HTTPException(status_code=404, detail="匹配对象不存在")
    
    # 返回公开信息
    return {
        "anonymous_id": partner.public_id,
        "nickname": partner.nickname or "匿名用户",
        "gender": partner.gender,
        "bio": partner.bio,
        "compatibility_note": "你们已成功匹配，可以开始聊天了！"
    }

@router.post("/unmatch")
async def unmatch(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """取消匹配（重新进入匹配池）"""
    if not current_user.is_matched:
        raise HTTPException(status_code=400, detail="你还没有匹配")
    
    partner_id = current_user.matched_with
    
    # 取消自己的匹配
    current_user.is_matched = False
    current_user.matched_with = None
    
    # 取消对方的匹配
    if partner_id:
        result = await db.execute(select(User).where(User.id == partner_id))
        partner = result.scalar_one_or_none()
        if partner:
            partner.is_matched = False
            partner.matched_with = None
    
    await db.commit()
    
    return {"message": "已取消匹配，你可以重新寻找匹配"}
