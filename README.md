# XJTU Date - 西安交大校园交友平台

> 「非正交」- 基于表达而非标签的校园交友平台

## 当前状态

已实现并验证的主链路：

- 学校邮箱注册，仅允许 `@stu.xjtu.edu.cn` 和 `@xjtu.edu.cn`
- 邮箱验证后跳回前端 `app.html`
- 登录，完善个人资料
- 提交问卷
- 手动触发匹配
- 匿名聊天

线上当前入口：

- 前端: `http://81.70.228.203/app.html`
- API: `http://81.70.228.203/api/v1`
- 健康检查: `http://81.70.228.203/health`

## 技术栈

- 前端: HTML + CSS + Vanilla JS
- 后端: FastAPI + SQLAlchemy
- 数据库: SQLite
- 邮件: 阿里云 DirectMail

## 项目结构

```bash
xjtudate/
├── app.html
├── index.html
├── frontend/
│   └── app.html
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── test_aliyun.py
│   └── app/
│       ├── api/
│       ├── core/
│       ├── models/
│       ├── schemas/
│       └── services/
└── README.md
```

## 本地运行

### 1. 后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. 前端

最简单是直接打开根目录下的 `app.html`，或者临时起一个静态服务：

```bash
python3 -m http.server 8080
```

然后访问：

- `http://127.0.0.1:8080/app.html`

## 环境变量

参考 `backend/.env.example`：

```env
ALIYUN_ACCESS_KEY_ID=your_aliyun_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_aliyun_access_key_secret
ALIYUN_REGION=cn-hangzhou
ALIYUN_EMAIL_FROM=noreply@xjtudate.com
PUBLIC_BASE_URL=http://81.70.228.203
SECRET_KEY=change-me-in-production
```

说明：

- `PUBLIC_BASE_URL` 决定邮件验证链接最终跳回哪个公网地址
- 生产环境不要使用默认 `SECRET_KEY`
- `.env` 已加入 `.gitignore`，不要把真实密钥提交到仓库

## 常用接口

- `POST /api/v1/auth/register` 注册
- `GET /api/v1/auth/verify?token=...` 验证邮箱
- `POST /api/v1/auth/login` 登录
- `GET /api/v1/auth/me` 获取当前用户
- `PUT /api/v1/auth/me` 更新资料
- `GET /api/v1/questionnaire/template` 获取问卷模板
- `POST /api/v1/questionnaire/submit` 提交问卷
- `GET /api/v1/questionnaire/status` 查询问卷状态
- `POST /api/v1/matching/run` 手动触发匹配
- `GET /api/v1/matching/partner` 获取匹配对象
- `POST /api/v1/messages/send` 发送消息
- `GET /api/v1/messages/history/{partner_anonymous_id}` 拉取聊天记录

## 已修复的关键问题

- 前端入口和线上 nginx 实际服务目录不一致
- 前端 API 地址已改为同源 `/api/v1`
- 邮箱验证后已可自动跳回前端
- JWT `sub` 已改为字符串写入，避免登录后 `/auth/me` 返回 401
- 仓库已移除明文密钥，并补了 `.env.example`

## 注意事项

- 问卷里的长文本字段有最小长度限制，太短会返回 422
- `backend/test_aliyun.py` 现在从环境变量读取阿里云密钥
- 如果旧密钥曾提交过，建议去阿里云控制台尽快轮换
