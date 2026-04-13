# XJTU Date - 西安交大校园交友平台

> 「非正交」- 基于表达而非标签的校园交友平台

## 项目规划

### 核心功能
1. **深度问卷系统** - 用自然语言描述兴趣与经历
2. **匿名匹配机制** - 每周定时公布匹配结果
3. **校内邮箱验证** - 仅限 @stu.xjtu.edu.cn 注册
4. **智能匹配算法** - 基于兴趣/性格/价值观

### 技术栈
- **前端**: HTML5 + CSS3 + Vanilla JS (或 Vue/React)
- **后端**: Python FastAPI
- **数据库**: PostgreSQL / SQLite
- **邮件验证**: SMTP

### 项目结构
```
xjtudate/
├── frontend/          # 前端页面
├── backend/           # 后端 API
├── database/          # 数据库模型
├── matching/          # 匹配算法
└── README.md
```

## 运行

### 前端演示
```bash
cd frontend
python3 -m http.server 8080
```

### 后端
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
