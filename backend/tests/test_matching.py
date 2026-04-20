import pytest
import json
from app.services.matching import MatchingService

class TestMatchingService:
    """测试匹配算法"""
    
    def test_calculate_compatibility_identical_users(self):
        """测试完全匹配的用户"""
        user1 = {
            "interests": ["阅读", "音乐", "电影"],
            "values": ["诚实", "上进"],
            "grade": "大三",
            "major": "计算机",
            "expectation": "寻找志同道合的伙伴"
        }
        user2 = {
            "interests": ["阅读", "音乐", "电影"],
            "values": ["诚实", "上进"],
            "grade": "大三",
            "major": "软件工程",
            "expectation": "寻找志同道合的伙伴"
        }
        
        score = MatchingService.calculate_compatibility(user1, user2)
        assert score > 80, f"相似用户契合度应该很高，得到 {score}"
    
    def test_calculate_compatibility_different_users(self):
        """测试完全不匹配的用户"""
        user1 = {
            "interests": ["阅读", "音乐", "电影"],
            "values": ["诚实", "上进"],
            "grade": "大一",
            "major": "计算机",
            "expectation": "寻找学习伙伴"
        }
        user2 = {
            "interests": ["运动", "游戏", "美食"],
            "values": ["幽默", "独立"],
            "grade": "研三",
            "major": "历史",
            "expectation": "寻找有趣的人"
        }
        
        score = MatchingService.calculate_compatibility(user1, user2)
        assert score < 50, f"不同用户契合度应该较低，得到 {score}"
    
    def test_calculate_compatibility_grade_proximity(self):
        """测试年级相近度"""
        user_same_grade = {
            "interests": ["阅读"],
            "values": ["诚实"],
            "grade": "大三",
            "major": "计算机",
            "expectation": "test"
        }
        user_diff_grade = {
            "interests": ["阅读"],
            "values": ["诚实"],
            "grade": "大一",
            "major": "计算机",
            "expectation": "test"
        }
        
        score_same = MatchingService.calculate_compatibility(user_same_grade, user_same_grade)
        score_diff = MatchingService.calculate_compatibility(user_same_grade, user_diff_grade)
        
        assert score_same > score_diff, "同年级契合度应该高于不同年级"
    
    def test_empty_responses(self):
        """测试空问卷"""
        score = MatchingService.calculate_compatibility({}, {})
        assert score == 0.0, "空问卷契合度应为0"
    
    def test_partial_responses(self):
        """测试部分问卷"""
        user1 = {
            "interests": ["阅读", "音乐"],
            "values": ["诚实"]
        }
        user2 = {
            "interests": ["阅读", "电影"],
            "values": ["幽默"]
        }
        
        score = MatchingService.calculate_compatibility(user1, user2)
        assert 0 <= score <= 100, f"契合度应在0-100之间，得到 {score}"

class TestMatchingEdgeCases:
    """边界情况测试"""
    
    def test_same_major_vs_different_major(self):
        """测试专业相同 vs 不同"""
        user1_same = {
            "interests": ["编程"],
            "values": ["上进"],
            "grade": "大二",
            "major": "计算机",
            "expectation": "一起刷题"
        }
        user1_diff = {
            "interests": ["编程"],
            "values": ["上进"],
            "grade": "大二",
            "major": "历史",
            "expectation": "一起刷题"
        }
        user2 = {
            "interests": ["编程"],
            "values": ["上进"],
            "grade": "大二",
            "major": "计算机",
            "expectation": "一起刷题"
        }
        
        # 不同专业加分，所以 diff 应该更高
        score_diff = MatchingService.calculate_compatibility(user1_diff, user2)
        score_same = MatchingService.calculate_compatibility(user1_same, user2)
        
        assert score_diff > score_same, "不同专业可能有更高契合度"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
