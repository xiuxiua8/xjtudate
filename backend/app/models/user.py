from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
import uuid

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(36), unique=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)  # 添加密码哈希字段
    email_verified = Column(Boolean, default=False)
    verification_token = Column(String(64), nullable=True)
    
    # Profile
    nickname = Column(String(50), nullable=True)
    gender = Column(String(10), nullable=True)  # male/female/other
    bio = Column(Text, nullable=True)  # 自我介绍
    
    # Questionnaire responses stored as JSON
    questionnaire = Column(Text, nullable=True)  # JSON string
    
    # Match status
    is_matched = Column(Boolean, default=False)
    matched_with = Column(Integer, nullable=True)  # User ID
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    
    def __repr__(self):
        return f"<User {self.email}>"
