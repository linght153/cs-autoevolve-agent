"""
质检模块 - 负责对话质量检查和评分
"""
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import asyncio

from ..utils.nlp import NLPProcessor
from ..utils.scoring import ScoringEngine


@dataclass
class QualityCriteria:
    """质检标准"""
    name: str
    weight: float
    description: str
    check_func: callable


class QualityInspector:
    """
    质量检查器
    
    检查维度：
    1. 响应速度
    2. 回答准确性
    3. 礼貌程度
    4. 问题解决率
    5. 沟通技巧
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.nlp = NLPProcessor()
        self.scoring = ScoringEngine()
        
        # 定义质检标准
        self.criteria = [
            QualityCriteria(
                'response_time',
                0.15,
                '响应时间',
                self._check_response_time
            ),
            QualityCriteria(
                'accuracy',
                0.30,
                '回答准确性',
                self._check_accuracy
            ),
            QualityCriteria(
                'politeness',
                0.20,
                '礼貌程度',
                self._check_politeness
            ),
            QualityCriteria(
                'resolution_rate',
                0.25,
                '问题解决率',
                self._check_resolution
            ),
            QualityCriteria(
                'communication_skill',
                0.10,
                '沟通技巧',
                self._check_communication_skill
            )
        ]
    
    async def inspect(self, conversation) -> 'InspectionResult':
        """
        检查单条对话质量
        
        Args:
            conversation: 对话记录
            
        Returns:
            InspectionResult: 质检结果
        """
        from .agent import InspectionResult
        
        scores = {}
        issues = []
        suggestions = []
        
        # 执行各项检查
        for criteria in self.criteria:
            score, issue_list, suggestion_list = await criteria.check_func(conversation)
            scores[criteria.name] = {
                'score': score,
                'weight': criteria.weight
            }
            issues.extend(issue_list)
            suggestions.extend(suggestion_list)
        
        # 计算总分
        total_score = sum(
            s['score'] * s['weight'] 
            for s in scores.values()
        )
        
        return InspectionResult(
            conversation_id=conversation.id,
            score=total_score,
            issues=issues,
            suggestions=suggestions,
            timestamp=datetime.now()
        )
    
    async def inspect_batch(self, conversations: List) -> List['InspectionResult']:
        """批量检查"""
        tasks = [self.inspect(conv) for conv in conversations]
        return await asyncio.gather(*tasks)
    
    async def _check_response_time(self, conversation) -> tuple:
        """检查响应时间"""
        issues = []
        suggestions = []
        
        messages = conversation.messages
        if len(messages) < 2:
            return 1.0, issues, suggestions
        
        response_times = []
        for i in range(1, len(messages)):
            if messages[i]['role'] == 'agent':
                time_diff = messages[i].get('timestamp', 0) - messages[i-1].get('timestamp', 0)
                response_times.append(time_diff)
        
        if not response_times:
            return 1.0, issues, suggestions
        
        avg_response_time = sum(response_times) / len(response_times)
        threshold = self.config.get('response_time_threshold', 30)  # 秒
        
        if avg_response_time > threshold:
            score = max(0, 1 - (avg_response_time - threshold) / threshold)
            issues.append({
                'type': 'slow_response',
                'severity': 'medium',
                'detail': f'平均响应时间过长: {avg_response_time:.1f}秒'
            })
            suggestions.append('建议优化响应速度，使用快捷回复模板')
        else:
            score = 1.0
        
        return score, issues, suggestions
    
    async def _check_accuracy(self, conversation) -> tuple:
        """检查回答准确性"""
        issues = []
        suggestions = []
        
        # 使用NLP分析回答准确性
        agent_messages = [m for m in conversation.messages if m['role'] == 'agent']
        
        if not agent_messages:
            return 1.0, issues, suggestions
        
        # 检查是否包含不确定词汇
        uncertainty_words = ['可能', '也许', '大概', '应该', '好像']
        accuracy_score = 1.0
        
        for msg in agent_messages:
            content = msg.get('content', '')
            
            # 检测不确定词汇
            uncertainty_count = sum(1 for word in uncertainty_words if word in content)
            if uncertainty_count > 2:
                accuracy_score -= 0.1 * uncertainty_count
                issues.append({
                    'type': 'uncertain_answer',
                    'severity': 'low',
                    'detail': f'回答中包含过多不确定词汇: {content[:50]}...'
                })
            
            # 检查是否直接回答问题
            if not self._is_direct_answer(content):
                accuracy_score -= 0.15
                issues.append({
                    'type': 'indirect_answer',
                    'severity': 'medium',
                    'detail': '回答不够直接，未明确解决用户问题'
                })
        
        if accuracy_score < 0.8:
            suggestions.append('建议提供更准确、确定的回答，避免过多使用模糊词汇')
        
        return max(0, accuracy_score), issues, suggestions
    
    async def _check_politeness(self, conversation) -> tuple:
        """检查礼貌程度"""
        issues = []
        suggestions = []
        
        polite_patterns = [
            r'您好', r'你好', r'请', r'谢谢', r'不客气', 
            r'抱歉', r'对不起', r'感谢', r'麻烦', r'辛苦'
        ]
        impolite_patterns = [
            r'不知道', r'不清楚', r'自己看', r'没办法', r'不行'
        ]
        
        agent_messages = [m for m in conversation.messages if m['role'] == 'agent']
        
        if not agent_messages:
            return 1.0, issues, suggestions
        
        politeness_score = 1.0
        
        for msg in agent_messages:
            content = msg.get('content', '')
            
            # 检查礼貌用语
            polite_count = sum(1 for pattern in polite_patterns if re.search(pattern, content))
            impolite_count = sum(1 for pattern in impolite_patterns if re.search(pattern, content))
            
            if impolite_count > 0:
                politeness_score -= 0.2 * impolite_count
                issues.append({
                    'type': 'impolite_expression',
                    'severity': 'high',
                    'detail': f'使用了不礼貌的表达方式'
                })
            
            if polite_count < 1 and len(content) > 20:
                politeness_score -= 0.1
        
        if politeness_score < 0.8:
            suggestions.append('建议增加礼貌用语，提升服务态度')
        
        return max(0, politeness_score), issues, suggestions
    
    async def _check_resolution(self, conversation) -> tuple:
        """检查问题解决率"""
        issues = []
        suggestions = []
        
        messages = conversation.messages
        
        # 检查是否有明确的解决标记
        resolution_keywords = ['已解决', '问题解决', '搞定', '完成', 'success', 'resolved']
        follow_up_keywords = ['还有', '另外', '但是', '不过', '可是']
        
        last_agent_msg = None
        for msg in reversed(messages):
            if msg['role'] == 'agent':
                last_agent_msg = msg
                break
        
        if not last_agent_msg:
            return 0.5, issues, suggestions
        
        content = last_agent_msg.get('content', '')
        
        # 检查是否确认问题解决
        resolved = any(kw in content for kw in resolution_keywords)
        follow_up = any(kw in content for kw in follow_up_keywords)
        
        if not resolved and not follow_up:
            issues.append({
                'type': 'unconfirmed_resolution',
                'severity': 'medium',
                'detail': '未明确确认问题是否已解决'
            })
            suggestions.append('建议在对话结束前确认问题是否已解决')
            return 0.6, issues, suggestions
        
        if follow_up:
            return 0.8, issues, suggestions
        
        return 1.0, issues, suggestions
    
    async def _check_communication_skill(self, conversation) -> tuple:
        """检查沟通技巧"""
        issues = []
        suggestions = []
        
        agent_messages = [m for m in conversation.messages if m['role'] == 'agent']
        
        if len(agent_messages) < 2:
            return 1.0, issues, suggestions
        
        skill_score = 1.0
        
        # 检查是否主动询问
        proactive_patterns = [r'还有什么', r'还需要', r'是否还有', r'还有其他']
        has_proactive = any(
            re.search(pattern, msg.get('content', ''))
            for msg in agent_messages
            for pattern in proactive_patterns
        )
        
        if not has_proactive:
            skill_score -= 0.2
            issues.append({
                'type': 'lack_proactive',
                'severity': 'low',
                'detail': '未主动询问是否还有其他问题'
            })
            suggestions.append('建议主动询问客户是否还有其他需要帮助的地方')
        
        # 检查回复长度是否合适
        avg_length = sum(len(msg.get('content', '')) for msg in agent_messages) / len(agent_messages)
        if avg_length < 20:
            skill_score -= 0.15
            issues.append({
                'type': 'too_short_response',
                'severity': 'low',
                'detail': '回复过于简短，可能不够详细'
            })
        elif avg_length > 500:
            skill_score -= 0.1
            issues.append({
                'type': 'too_long_response',
                'severity': 'low',
                'detail': '回复过长，可能影响阅读体验'
            })
        
        return max(0, skill_score), issues, suggestions
    
    def _is_direct_answer(self, content: str) -> bool:
        """检查是否直接回答问题"""
        # 简单启发式：检查是否包含疑问词（反问）或转移话题的词汇
        evasive_patterns = [
            r'这个.*要看', r'可能.*不同', r'具体情况.*分析',
            r'建议.*咨询', r'可以.*了解一下'
        ]
        
        return not any(re.search(pattern, content) for pattern in evasive_patterns)