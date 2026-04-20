import random
import json
from typing import List, Dict, Tuple
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User

class MatchingService:
    """匹配服务 - 基于问卷的智能匹配"""
    
    @staticmethod
    def calculate_compatibility(user1_responses: Dict, user2_responses: Dict) -> float:
        """
        计算两个用户的契合度 (0-100)
        """
        score = 0.0
        weights = {
            'interests': 0.25,      # 兴趣爱好
            'values': 0.30,          # 价值观
            'grade_proximity': 0.15, # 年级相近
            'major_relevance': 0.15, # 专业相关
            'expectation_match': 0.15 # 期望匹配
        }
        
        # 1. 兴趣爱好匹配
        interests1 = set(user1_responses.get('interests', []))
        interests2 = set(user2_responses.get('interests', []))
        if interests1 and interests2:
            jaccard = len(interests1 & interests2) / len(interests1 | interests2)
            score += jaccard * weights['interests'] * 100
        
        # 2. 价值观匹配
        values1 = set(user1_responses.get('values', []))
        values2 = set(user2_responses.get('values', []))
        if values1 and values2:
            jaccard = len(values1 & values2) / len(values1 | values2)
            score += jaccard * weights['values'] * 100
        
        # 3. 年级相近度
        grade_map = {'大一': 1, '大二': 2, '大三': 3, '大四': 4, '研一': 5, '研二': 6, '研三': 7, '博一': 8, '博二+': 9}
        grade1 = grade_map.get(user1_responses.get('grade', ''), 0)
        grade2 = grade_map.get(user2_responses.get('grade', ''), 0)
        if grade1 and grade2:
            grade_diff = abs(grade1 - grade2)
            grade_score = max(0, 1 - grade_diff / 5) * 100
            score += grade_score * weights['grade_proximity']
        
        # 4. 专业相关性（简化版：不同专业加分，鼓励多样性）
        major1 = user1_responses.get('major', '')
        major2 = user2_responses.get('major', '')
        if major1 and major2:
            score += weights['major_relevance'] * 100 if major1 != major2 else 0
        
        # 5. 期望匹配（简单文本相似度）
        exp1 = user1_responses.get('expectation', '')
        exp2 = user2_responses.get('expectation', '')
        if exp1 and exp2:
            words1 = set(exp1)
            words2 = set(exp2)
            if words1 and words2:
                jaccard = len(words1 & words2) / len(words1 | words2)
                score += jaccard * weights['expectation_match'] * 100
        
        return min(100.0, max(0.0, score))
    
    @staticmethod
    async def find_best_match(
        user: User,
        candidates: List[User],
        threshold: float = 60.0
    ) -> Tuple[User | None, float]:
        """
        为用户找到最佳匹配
        返回: (最佳匹配用户, 契合度分数) 或 (None, 0)
        """
        if not candidates:
            return None, 0.0
        
        user_responses = json.loads(user.questionnaire) if user.questionnaire else {}
        best_match = None
        best_score = 0.0
        
        for candidate in candidates:
            if candidate.id == user.id:
                continue
            if candidate.is_matched:
                continue
                
            candidate_responses = json.loads(candidate.questionnaire) if candidate.questionnaire else {}
            score = MatchingService.calculate_compatibility(user_responses, candidate_responses)
            
            if score > best_score and score >= threshold:
                best_score = score
                best_match = candidate
        
        return best_match, best_score
    
    @staticmethod
    async def run_weekly_matching(db: AsyncSession) -> List[Tuple[User, User]]:
        """
        运行每周匹配
        返回: [(用户1, 用户2), ...] 匹配对
        """
        # 获取未匹配且已完成问卷的用户
        result = await db.execute(
            select(User).where(
                User.email_verified == True,
                User.is_matched == False,
                User.questionnaire != None
            )
        )
        unmatched_users = result.scalars().all()
        
        if len(unmatched_users) < 2:
            return []
        
        # 随机打乱顺序
        random.shuffle(unmatched_users)
        
        # 贪心匹配
        matched_pairs = []
        used_ids = set()
        
        for user in unmatched_users:
            if user.id in used_ids:
                continue
            
            candidates = [u for u in unmatched_users if u.id not in used_ids and u.id != user.id]
            best_match, score = await MatchingService.find_best_match(user, candidates)
            
            if best_match:
                matched_pairs.append((user, best_match, score))
                used_ids.add(user.id)
                used_ids.add(best_match.id)
        
        return matched_pairs
