import os
import sys
import asyncio

sys.path.insert(0, '/var/www/xjtudate/backend')
from app.services.aliyun_email import AliyunEmail

access_key_id = os.getenv("ALIYUN_ACCESS_KEY_ID")
access_key_secret = os.getenv("ALIYUN_ACCESS_KEY_SECRET")

if not access_key_id or not access_key_secret:
    raise SystemExit(
        "Missing ALIYUN_ACCESS_KEY_ID or ALIYUN_ACCESS_KEY_SECRET. Copy backend/.env.example to backend/.env and fill them first."
    )

email = AliyunEmail(
    access_key_id=access_key_id,
    access_key_secret=access_key_secret,
)
print("Endpoint:", email.endpoint)


async def test():
    result = await email.send_email(
        to_address="testuser@stu.xjtu.edu.cn",
        subject="测试邮件",
        html_body="<h1>测试</h1>",
    )
    print("Send result:", result)


asyncio.run(test())
