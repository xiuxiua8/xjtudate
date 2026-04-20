from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.user import User
from app.schemas import QuestionnaireSubmit
from app.services.auth import get_current_verified_user
import json

router = APIRouter(prefix="/questionnaire", tags=["问卷"])

@router.post("/submit")
async def submit_questionnaire(
    data: QuestionnaireSubmit,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db)
):
    """提交深度问卷"""
    # 转换 Pydantic 模型为字典
    responses = data.responses.model_dump()
    
    current_user.questionnaire = json.dumps(responses, ensure_ascii=False)
    await db.commit()
    
    return {"message": "问卷提交成功！等待周五匹配结果。"}

@router.get("/status")
async def get_questionnaire_status(
    current_user: User = Depends(get_current_verified_user)
):
    """获取问卷填写状态"""
    has_questionnaire = current_user.questionnaire is not None
    
    return {
        "completed": has_questionnaire,
        "matched": current_user.is_matched,
        "matched_with": current_user.matched_with if current_user.is_matched else None
    }

@router.get("/template")
async def get_questionnaire_template():
    """获取问卷模板（用于前端展示）"""
    return {
        "title": "深度了解问卷",
        "description": "请认真填写以下问题，这将帮助我们为你找到最合适的匹配。",
        "fields": [
            {
                "name": "major",
                "label": "你的专业",
                "type": "text",
                "required": True
            },
            {
                "name": "grade",
                "label": "年级",
                "type": "select",
                "options": ["大一", "大二", "大三", "大四", "研一", "研二", "研三", "博一", "博二+"],
                "required": True
            },
            {
                "name": "interests",
                "label": "兴趣爱好（多选）",
                "type": "multiselect",
                "options": [
                    "阅读", "音乐", "电影", "运动", "旅行", 
                    "美食", "摄影", "游戏", "编程", "艺术",
                    "科技", "历史", "科学", "自然", "时尚"
                ],
                "required": True
            },
            {
                "name": "self_description",
                "label": "用一段话描述自己",
                "type": "textarea",
                "placeholder": "请用50字以上描述你的性格、特点、生活方式等...",
                "required": True,
                "min_length": 50
            },
            {
                "name": "ideal_type",
                "label": "描述你理想中的那个人",
                "type": "textarea", 
                "placeholder": "请用50字以上描述你理想中伴侣的样子...",
                "required": True,
                "min_length": 50
            },
            {
                "name": "values",
                "label": "你最看重的价值观（多选）",
                "type": "multiselect",
                "options": [
                    "诚实", "上进", "温柔", "幽默", "独立",
                    "包容", "孝顺", "责任感", "善良", "聪慧"
                ],
                "required": True
            },
            {
                "name": "hobby_details",
                "label": "详细描述你的兴趣爱好",
                "type": "textarea",
                "placeholder": "比如：你喜欢看什么类型的电影？常听什么音乐？周末通常做什么？...",
                "required": True,
                "min_length": 30
            },
            {
                "name": "expectation",
                "label": "你对这段关系的期望",
                "type": "textarea",
                "placeholder": "你希望通过这个平台找到什么样的人？...",
                "required": True
            }
        ]
    }
