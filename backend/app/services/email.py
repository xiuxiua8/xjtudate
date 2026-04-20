"""
邮件服务 - 阿里云 DirectMail
"""
import os
import secrets
from app.core.config import settings
from app.services.aliyun_email import AliyunEmail

# 全局实例
email_service = AliyunEmail(
    access_key_id=os.getenv("ALIYUN_ACCESS_KEY_ID", ""),
    access_key_secret=os.getenv("ALIYUN_ACCESS_KEY_SECRET", "")
)

async def send_verification_email(email: str, token: str) -> bool:
    """发送邮箱验证邮件"""
    verify_url = f"{settings.PUBLIC_BASE_URL}/api/v1/auth/verify?token={token}"
    
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2 style="color: #e94560;">欢迎加入 XJTU Date</h2>
        <p>请点击下面的按钮验证你的邮箱：</p>
        <a href="{verify_url}" style="display: inline-block; padding: 12px 30px; background: #e94560; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0;">验证邮箱</a>
        <p>或者复制链接到浏览器：</p>
        <p style="word-break: break-all; color: #666;">{verify_url}</p>
        <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
        <p style="color: #999; font-size: 12px;">链接有效期：24小时</p>
    </body>
    </html>
    """
    
    return await email_service.send_email(
        to_address=email,
        subject="XJTU Date - 验证你的邮箱",
        html_body=html_content,
        from_name="XJTU Date"
    )

def generate_verification_token() -> str:
    return secrets.token_urlsafe(32)
