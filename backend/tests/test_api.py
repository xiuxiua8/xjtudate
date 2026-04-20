import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest_asyncio.fixture
async def client():
    """创建测试客户端"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

class TestHealthEndpoint:
    """测试健康检查"""
    
    async def test_health_check(self, client):
        """测试健康检查端点"""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    async def test_root_endpoint(self, client):
        """测试根端点"""
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "XJTU Date"
        assert data["status"] == "running"

class TestAuthEndpoints:
    """测试认证端点"""
    
    async def test_register_with_valid_email(self, client):
        """测试有效邮箱注册"""
        import random
        email = f"test{random.randint(1000,9999)}@stu.xjtu.edu.cn"
        response = await client.post("/api/v1/auth/register", json={
            "email": email,
            "password": "testpass123"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == email
        assert data["email_verified"] == False
    
    async def test_register_with_invalid_email(self, client):
        """测试无效邮箱注册"""
        response = await client.post("/api/v1/auth/register", json={
            "email": "test@gmail.com",
            "password": "testpass123"
        })
        assert response.status_code == 422  # Pydantic 验证失败
    
    async def test_login_invalid_credentials(self, client):
        """测试错误登录"""
        response = await client.post("/api/v1/auth/login", data={
            "username": "nonexistent@stu.xjtu.edu.cn",
            "password": "wrongpass"
        })
        assert response.status_code == 401

class TestQuestionnaireEndpoints:
    """测试问卷端点"""
    
    async def test_get_questionnaire_template(self, client):
        """测试获取问卷模板"""
        response = await client.get("/api/v1/questionnaire/template")
        assert response.status_code == 200
        data = response.json()
        assert "fields" in data
        assert len(data["fields"]) > 0
    
    async def test_get_questionnaire_status_unverified(self, client):
        """测试未验证用户获取问卷状态"""
        response = await client.get("/api/v1/questionnaire/status")
        # 未登录应该返回401
        assert response.status_code in [401, 403]
