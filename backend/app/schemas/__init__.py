from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

# ============ Enums ============
class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"

# ============ User Schemas ============
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    
    @validator('email')
    def validate_email_domain(cls, v):
        allowed = ['stu.xjtu.edu.cn', 'xjtu.edu.cn']
        domain = v.split('@')[-1]
        if domain not in allowed:
            raise ValueError('仅限西安交通大学邮箱注册')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50)
    gender: Optional[Gender] = None
    bio: Optional[str] = Field(None, max_length=500)

class UserResponse(UserBase):
    public_id: str
    nickname: Optional[str]
    gender: Optional[str]
    bio: Optional[str]
    email_verified: bool
    is_matched: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserPublic(BaseModel):
    """Public user info (for matching)"""
    public_id: str
    nickname: str
    gender: Optional[str]
    bio: Optional[str]
    
    class Config:
        from_attributes = True

# ============ Token Schemas ============
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[int] = None

# ============ Questionnaire Schemas ============
class QuestionnaireResponse(BaseModel):
    """深度问卷回答"""
    # 基本信息
    major: str = Field(..., description="专业")
    grade: str = Field(..., description="年级")
    interests: List[str] = Field(..., description="兴趣爱好")
    
    # 深度问题
    self_description: str = Field(..., min_length=50, description="用一段话描述自己")
    ideal_type: str = Field(..., min_length=50, description="描述你理想中的那个人")
    values: List[str] = Field(..., description="你最看重的价值观")
    hobby_details: str = Field(..., min_length=30, description="详细描述你的兴趣爱好")
    
    # 期望
    expectation: str = Field(..., description="你对这段关系的期望")

class QuestionnaireSubmit(BaseModel):
    responses: QuestionnaireResponse

# ============ Message Schemas ============
class MessageCreate(BaseModel):
    receiver_anonymous_id: str
    content: str = Field(..., min_length=1, max_length=1000)

class MessageResponse(BaseModel):
    id: int
    sender_anonymous_id: str
    receiver_anonymous_id: str
    content: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    partner_anonymous_id: str
    partner_nickname: Optional[str]
    last_message: Optional[str]
    last_message_time: Optional[datetime]
    unread_count: int
