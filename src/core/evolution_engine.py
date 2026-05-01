"""
自进化引擎模块
"""
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import asyncio
import numpy as np


@dataclass
class EvolutionRule:
    """进化规则"""
    id: str
    condition: str
    action: str
    priority: int
    effectiveness: float
    created_at: datetime
    last_applied: Optional[datetime] = None
    apply_count: int = 0


class EvolutionEngine:
    """
    自进化引擎
    
    功能：
    1. 从质检结果中学习
    2. 自动生成改进规则
    3. 优化知识库内容
    4. 调整质检标准
    5. 持续自我改进
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.rules: List[EvolutionRule] = []
        self.learning_history: List[Dict] = []
        self.improvement_suggestions: List[str] = []
        
        # 学习参数
        self.learning_rate = config.get('learning_rate', 0.1)
        self.min_samples = config.get('min_samples', 100)
        self.confidence_threshold = config.get('confidence_threshold', 0.7)
        
        # 性能追踪
        self.performance_metrics: Dict[str, List[float]] = {
            'accuracy': [],
            'coverage': [],
            'efficiency': []
        }
    
    async def evolve(self, inspection_results: List, knowledge_base):
        """
        执行进化
        
        Args:
            inspection_results: 质检结果列表
            knowledge_base: 知识库实例
        """
        if len(inspection_results) < self.min_samples:
            return
        
        # 分析模式
        patterns = await self._analyze_patterns(inspection_results)
        
        # 生成新规则
        new_rules = await self._generate_rules(patterns)
        self.rules.extend(new_rules)
        
        # 优化知识库
        await self._optimize_knowledge_base(inspection_results, knowledge_base)
        
        # 调整质检标准
        await self._adjust_quality_criteria(inspection_results)
        
        # 记录学习历史
        self.learning_history.append({
            'timestamp': datetime.now().isoformat(),
            'patterns_found': len(patterns),
            'rules_generated': len(new_rules),
            'performance': self._calculate_performance(inspection_results)
        })
    
    async def extract_knowledge(self, conversation, inspection_result) -> Optional[str]:
        """
        从对话中提取新知识
        
        Args:
            conversation: 对话记录
            inspection_result: 质检结果
            
        Returns:
            Optional[str]: 提取的知识内容
        """
        if not inspection_result.issues:
            return None
        
        # 分析问题类型
        issue_types = [issue['type'] for issue in inspection_result.issues]
        
        # 从对话中提取解决方案
        messages = conversation.messages
        
        # 找到问题-解决对
        knowledge_pieces = []
        
        for i, msg in enumerate(messages):
            if msg['role'] == 'customer':
                # 提取问题
                question = msg.get('content', '')
                
                # 寻找对应的解决方案
                for j in range(i + 1, len(messages)):
                    if messages[j]['role'] == 'agent':
                        answer = messages[j].get('content', '')
                        
                        # 检查是否解决了问题
                        if self._is_solution_effective(question, answer, inspection_result):
                            knowledge_pieces.append({
                                'question': question,
                                'answer': answer,
                                'issue_types': issue_types
                            })
                        break
        
        # 生成知识条目
        if knowledge_pieces:
            return self._format_knowledge(knowledge_pieces)
        
        return None
    
    async def generate_recommendations(self, inspection_results: List) -> List[str]:
        """
        生成改进建议
        
        Args:
            inspection_results: 质检结果列表
            
        Returns:
            List[str]: 改进建议列表
        """
        recommendations = []
        
        # 分析常见问题
        issue_frequency = {}
        for result in inspection_results:
            for issue in result.issues:
                issue_type = issue['type']
                issue_frequency[issue_type] = issue_frequency.get(issue_type, 0) + 1
        
        # 按频率排序
        sorted_issues = sorted(issue_frequency.items(), key=lambda x: x[1], reverse=True)
        
        # 生成针对性建议
        for issue_type, count in sorted_issues[:5]:
            recommendation = self._generate_recommendation_for_issue(issue_type, count)
            if recommendation:
                recommendations.append(recommendation)
        
        # 添加通用建议
        avg_score = sum(r.score for r in inspection_results) / len(inspection_results)
        if avg_score < 0.7:
            recommendations.append(
                "整体服务质量有待提升，建议加强培训和知识库建设"
            )
        
        return recommendations
    
    async def deep_analysis(self, inspection_results: List) -> Dict[str, Any]:
        """
        深度分析
        
        Args:
            inspection_results: 质检结果列表
            
        Returns:
            Dict: 分析报告
        """
        # 趋势分析
        trend = self._analyze_trend(inspection_results)
        
        # 根因分析
        root_causes = self._root_cause_analysis(inspection_results)
        
        # 预测
        predictions = self._predict_future_issues(inspection_results)
        
        return {
            'trend': trend,
            'root_causes': root_causes,
            'predictions': predictions,
            'action_items': self._generate_action_items(root_causes)
        }
    
    async def _analyze_patterns(self, inspection_results: List) -> List[Dict]:
        """分析质检结果中的模式"""
        patterns = []
        
        # 按问题类型分组
        issue_groups = {}
        for result in inspection_results:
            for issue in result.issues:
                issue_type = issue['type']
                if issue_type not in issue_groups:
                    issue_groups[issue_type] = []
                issue_groups[issue_type].append({
                    'score': result.score,
                    'detail': issue['detail'],
                    'severity': issue['severity']
                })
        
        # 识别高频模式
        for issue_type, issues in issue_groups.items():
            if len(issues) >= 5:  # 阈值
                avg_score = sum(i['score'] for i in issues) / len(issues)
                severity_count = {}
                for i in issues:
                    sev = i['severity']
                    severity_count[sev] = severity_count.get(sev, 0) + 1
                
                patterns.append({
                    'type': issue_type,
                    'frequency': len(issues),
                    'average_score': avg_score,
                    'severity_distribution': severity_count,
                    'confidence': min(1.0, len(issues) / 50)  # 置信度
                })
        
        return patterns
    
    async def _generate_rules(self, patterns: List[Dict]) -> List[EvolutionRule]:
        """基于模式生成规则"""
        rules = []
        
        for pattern in patterns:
            if pattern['confidence'] < self.confidence_threshold:
                continue
            
            rule = EvolutionRule(
                id=f"rule_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(rules)}",
                condition=f"issue_type == '{pattern['type']}'",
                action=self._generate_action(pattern),
                priority=self._calculate_priority(pattern),
                effectiveness=0.5,  # 初始有效性
                created_at=datetime.now()
            )
            rules.append(rule)
        
        return rules
    
    async def _optimize_knowledge_base(self, inspection_results: List, knowledge_base):
        """优化知识库"""
        # 识别知识缺口
        knowledge_gaps = self._identify_knowledge_gaps(inspection_results)
        
        # 识别过时知识
        outdated_knowledge = self._identify_outdated_knowledge(inspection_results)
        
        # 更新知识库
        for gap in knowledge_gaps:
            # 这里可以触发知识收集流程
            pass
        
        # 触发知识库优化
        await knowledge_base.optimize()
    
    async def _adjust_quality_criteria(self, inspection_results: List):
        """调整质检标准"""
        # 分析当前标准的有效性
        criteria_effectiveness = {}
        
        # 如果某个标准下所有分数都很高，可能需要提高标准
        # 如果某个标准下分数普遍很低，可能需要调整标准
        
        # 动态调整权重
        for result in inspection_results:
            for issue in result.issues:
                issue_type = issue['type']
                if issue_type not in criteria_effectiveness:
                    criteria_effectiveness[issue_type] = []
                criteria_effectiveness[issue_type].append(result.score)
        
        # 根据有效性调整
        for criteria, scores in criteria_effectiveness.items():
            avg_score = sum(scores) / len(scores)
            if avg_score > 0.9:
                # 这个标准太容易通过，可能需要提高要求
                pass
            elif avg_score < 0.5:
                # 这个标准太难，可能需要降低要求或改进培训
                pass
    
    def _is_solution_effective(self, question: str, answer: str, inspection_result) -> bool:
        """判断解决方案是否有效"""
        # 简单启发式：如果质检分数较高，认为解决方案有效
        return inspection_result.score > 0.7
    
    def _format_knowledge(self, knowledge_pieces: List[Dict]) -> str:
        """格式化知识"""
        formatted = []
        for piece in knowledge_pieces:
            formatted.append(f"问题: {piece['question']}\n答案: {piece['answer']}")
        return "\n\n".join(formatted)
    
    def _generate_recommendation_for_issue(self, issue_type: str, count: int) -> Optional[str]:
        """针对特定问题生成建议"""
        recommendations_map = {
            'slow_response': f'响应速度问题出现 {count} 次，建议优化工作流程和使用快捷回复',
            'uncertain_answer': f'回答不够确定的问题出现 {count} 次，建议加强知识库培训',
            'impolite_expression': f'礼貌用语问题出现 {count} 次，建议加强服务礼仪培训',
            'unconfirmed_resolution': f'未确认问题解决的问题出现 {count} 次，建议规范结束语',
            'lack_proactive': f'缺乏主动服务的问题出现 {count} 次，建议培养主动服务意识',
            'too_short_response': f'回复过短的问题出现 {count} 次，建议提供更详细的解答',
            'too_long_response': f'回复过长的问题出现 {count} 次，建议精简回复内容',
            'indirect_answer': f'回答不够直接的问题出现 {count} 次，建议直接回答用户问题'
        }
        
        return recommendations_map.get(issue_type)
    
    def _analyze_trend(self, inspection_results: List) -> Dict[str, Any]:
        """分析趋势"""
        if not inspection_results:
            return {}
        
        # 按时间排序
        sorted_results = sorted(inspection_results, key=lambda x: x.timestamp)
        
        # 计算移动平均
        window_size = min(10, len(sorted_results))
        scores = [r.score for r in sorted_results]
        
        moving_avg = []
        for i in range(len(scores) - window_size + 1):
            avg = sum(scores[i:i+window_size]) / window_size
            moving_avg.append(avg)
        
        # 判断趋势
        if len(moving_avg) >= 2:
            trend_direction = 'improving' if moving_avg[-1] > moving_avg[0] else 'declining'
        else:
            trend_direction = 'stable'
        
        return {
            'direction': trend_direction,
            'moving_average': moving_avg,
            'current_score': scores[-1] if scores else 0
        }
    
    def _root_cause_analysis(self, inspection_results: List) -> List[Dict]:
        """根因分析"""
        root_causes = []
        
        # 分析各类问题的根本原因
        issue_types = {}
        for result in inspection_results:
            for issue in result.issues:
                issue_type = issue['type']
                if issue_type not in issue_types:
                    issue_types[issue_type] = []
                issue_types[issue_type].append(issue)
        
        # 识别主要根因
        for issue_type, issues in issue_types.items():
            if len(issues) >= 5:
                root_causes.append({
                    'issue_type': issue_type,
                    'frequency': len(issues),
                    'possible_causes': self._infer_root_causes(issue_type),
                    'impact': 'high' if len(issues) > 20 else 'medium'
                })
        
        return root_causes
    
    def _infer_root_causes(self, issue_type: str) -> List[str]:
        """推断根因"""
        cause_map = {
            'slow_response': ['系统响应慢', '知识查找困难', '同时处理对话过多'],
            'uncertain_answer': ['知识库不完善', '培训不足', '问题超出能力范围'],
            'impolite_expression': ['情绪管理不当', '服务意识不足', '工作压力过大'],
            'unconfirmed_resolution': ['流程不规范', '急于结束对话', '缺乏闭环意识'],
            'lack_proactive': ['服务意识不强', '流程培训不足', '绩效考核导向问题'],
            'indirect_answer': ['沟通技巧不足', '对问题理解不清', '回避困难问题']
        }
        
        return cause_map.get(issue_type, ['需要进一步调查'])
    
    def _predict_future_issues(self, inspection_results: List) -> List[Dict]:
        """预测未来问题"""
        predictions = []
        
        # 基于历史趋势预测
        trend = self._analyze_trend(inspection_results)
        
        if trend.get('direction') == 'declining':
            predictions.append({
                'type': 'quality_decline',
                'probability': 0.7,
                'timeframe': 'next_week',
                'description': '如果不采取措施，服务质量可能继续下降'
            })
        
        # 基于问题频率预测
        issue_frequency = {}
        for result in inspection_results[-100:]:  # 最近100条
            for issue in result.issues:
                issue_type = issue['type']
                issue_frequency[issue_type] = issue_frequency.get(issue_type, 0) + 1
        
        for issue_type, count in issue_frequency.items():
            if count > 10:
                predictions.append({
                    'type': issue_type,
                    'probability': min(0.9, count / 50),
                    'timeframe': 'next_week',
                    'description': f'{issue_type} 问题可能持续高发'
                })
        
        return predictions
    
    def _generate_action_items(self, root_causes: List[Dict]) -> List[str]:
        """生成行动项"""
        actions = []
        
        for cause in root_causes:
            if cause['impact'] == 'high':
                actions.append(f"紧急处理: {cause['issue_type']} - 需要立即制定改进计划")
            else:
                actions.append(f"持续改进: {cause['issue_type']} - 纳入长期改进计划")
        
        return actions
    
    def _identify_knowledge_gaps(self, inspection_results: List) -> List[Dict]:
        """识别知识缺口"""
        gaps = []
        
        # 分析未解决的问题
        for result in inspection_results:
            for issue in result.issues:
                if issue['type'] == 'uncertain_answer':
                    gaps.append({
                        'type': 'knowledge_gap',
                        'description': issue['detail'],
                        'priority': 'high' if issue['severity'] == 'high' else 'medium'
                    })
        
        return gaps
    
    def _identify_outdated_knowledge(self, inspection_results: List) -> List[Dict]:
        """识别过时知识"""
        outdated = []
        
        # 分析准确性问题
        for result in inspection_results:
            for issue in result.issues:
                if issue['type'] == 'inaccurate_answer':
                    outdated.append({
                        'type': 'outdated_knowledge',
                        'description': issue['detail'],
                        'priority': 'high'
                    })
        
        return outdated
    
    def _generate_action(self, pattern: Dict) -> str:
        """生成规则动作"""
        actions = {
            'slow_response': 'trigger_fast_response_training',
            'uncertain_answer': 'update_knowledge_base',
            'impolite_expression': 'send_etiquette_reminder',
            'unconfirmed_resolution': 'enforce_closure_checklist',
            'lack_proactive': 'promote_proactive_service',
            'indirect_answer': 'improve_communication_training'
        }
        
        return actions.get(pattern['type'], 'notify_supervisor')
    
    def _calculate_priority(self, pattern: Dict) -> int:
        """计算规则优先级"""
        # 基于频率和严重程度
        base_priority = pattern['frequency']
        
        # 如果有高严重度问题，提高优先级
        severity_boost = pattern['severity_distribution'].get('high', 0) * 2
        
        return min(10, base_priority + severity_boost)
    
    def _calculate_performance(self, inspection_results: List) -> Dict[str, float]:
        """计算性能指标"""
        if not inspection_results:
            return {}
        
        scores = [r.score for r in inspection_results]
        
        return {
            'average_score': sum(scores) / len(scores),
            'score_variance': np.var(scores) if len(scores) > 1 else 0,
            'improvement_rate': (scores[-1] - scores[0]) / len(scores) if len(scores) > 1 else 0
        }