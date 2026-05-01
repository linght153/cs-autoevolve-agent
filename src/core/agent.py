"""
智能客服质检与知识库自进化 Agent - 核心模块
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import json

from .quality_inspector import QualityInspector
from .knowledge_base import KnowledgeBase
from .evolution_engine import EvolutionEngine


@dataclass
class Conversation:
    """对话记录"""
    id: str
    customer_id: str
    agent_id: str
    messages: List[Dict[str, Any]]
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class InspectionResult:
    """质检结果"""
    conversation_id: str
    score: float
    issues: List[Dict[str, Any]]
    suggestions: List[str]
    timestamp: datetime


class CustomerServiceAgent:
    """
    智能客服质检与知识库自进化 Agent
    
    主要功能：
    1. 实时监控客服对话质量
    2. 自动识别问题并提供改进建议
    3. 知识库自动更新与优化
    4. 持续学习与自我进化
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 初始化核心组件
        self.quality_inspector = QualityInspector(config.get('quality', {}))
        self.knowledge_base = KnowledgeBase(config.get('knowledge_base', {}))
        self.evolution_engine = EvolutionEngine(config.get('evolution', {}))
        
        # 状态管理
        self.is_running = False
        self.conversation_buffer: List[Conversation] = []
        self.inspection_results: List[InspectionResult] = []
        
    async def start(self):
        """启动 Agent"""
        self.logger.info("正在启动智能客服质检 Agent...")
        self.is_running = True
        
        # 启动各个模块
        await asyncio.gather(
            self._quality_monitor_loop(),
            self._knowledge_update_loop(),
            self._evolution_loop()
        )
    
    async def stop(self):
        """停止 Agent"""
        self.logger.info("正在停止智能客服质检 Agent...")
        self.is_running = False
    
    async def process_conversation(self, conversation: Conversation) -> InspectionResult:
        """
        处理单条对话并进行质检
        
        Args:
            conversation: 对话记录
            
        Returns:
            InspectionResult: 质检结果
        """
        # 添加到缓冲区
        self.conversation_buffer.append(conversation)
        
        # 执行质检
        result = await self.quality_inspector.inspect(conversation)
        
        # 存储结果
        self.inspection_results.append(result)
        
        # 如果发现问题，触发知识库更新
        if result.issues:
            await self._handle_quality_issues(conversation, result)
        
        return result
    
    async def _quality_monitor_loop(self):
        """质检监控循环"""
        while self.is_running:
            try:
                # 批量处理对话记录
                if len(self.conversation_buffer) >= self.config.get('batch_size', 10):
                    await self._process_batch()
                
                await asyncio.sleep(self.config.get('check_interval', 5))
            except Exception as e:
                self.logger.error(f"质检监控循环出错: {e}")
    
    async def _knowledge_update_loop(self):
        """知识库更新循环"""
        while self.is_running:
            try:
                # 定期更新知识库
                await self.knowledge_base.update()
                await asyncio.sleep(self.config.get('kb_update_interval', 3600))
            except Exception as e:
                self.logger.error(f"知识库更新循环出错: {e}")
    
    async def _evolution_loop(self):
        """自进化循环"""
        while self.is_running:
            try:
                # 执行自我进化
                await self.evolution_engine.evolve(
                    self.inspection_results,
                    self.knowledge_base
                )
                await asyncio.sleep(self.config.get('evolution_interval', 86400))
            except Exception as e:
                self.logger.error(f"自进化循环出错: {e}")
    
    async def _process_batch(self):
        """批量处理对话"""
        batch = self.conversation_buffer[:self.config.get('batch_size', 10)]
        self.conversation_buffer = self.conversation_buffer[self.config.get('batch_size', 10):]
        
        # 批量质检
        results = await self.quality_inspector.inspect_batch(batch)
        
        # 分析趋势
        await self._analyze_trends(results)
    
    async def _handle_quality_issues(self, conversation: Conversation, result: InspectionResult):
        """处理质量问题"""
        # 提取新知识
        new_knowledge = await self.evolution_engine.extract_knowledge(
            conversation, 
            result
        )
        
        # 更新知识库
        if new_knowledge:
            await self.knowledge_base.add_knowledge(new_knowledge)
    
    async def _analyze_trends(self, results: List[InspectionResult]):
        """分析质量趋势"""
        if not results:
            return
        
        avg_score = sum(r.score for r in results) / len(results)
        
        # 如果平均分低于阈值，触发深度分析
        if avg_score < self.config.get('quality_threshold', 0.7):
            self.logger.warning(f"检测到质量下降趋势，平均分: {avg_score:.2f}")
            await self.evolution_engine.deep_analysis(results)
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.inspection_results:
            return {}
        
        scores = [r.score for r in self.inspection_results]
        return {
            'total_inspections': len(self.inspection_results),
            'average_score': sum(scores) / len(scores),
            'min_score': min(scores),
            'max_score': max(scores),
            'total_issues': sum(len(r.issues) for r in self.inspection_results),
            'knowledge_base_size': self.knowledge_base.size(),
        }
    
    async def query_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """查询知识库"""
        return await self.knowledge_base.query(query)
    
    async def export_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """导出质检报告"""
        filtered_results = [
            r for r in self.inspection_results
            if start_date <= r.timestamp <= end_date
        ]
        
        return {
            'period': {'start': start_date.isoformat(), 'end': end_date.isoformat()},
            'summary': self._generate_summary(filtered_results),
            'trends': self._generate_trends(filtered_results),
            'recommendations': await self._generate_recommendations(filtered_results)
        }
    
    def _generate_summary(self, results: List[InspectionResult]) -> Dict[str, Any]:
        """生成摘要"""
        if not results:
            return {}
        
        scores = [r.score for r in results]
        return {
            'total': len(results),
            'average_score': sum(scores) / len(scores),
            'issue_count': sum(len(r.issues) for r in results),
            'suggestion_count': sum(len(r.suggestions) for r in results)
        }
    
    def _generate_trends(self, results: List[InspectionResult]) -> List[Dict[str, Any]]:
        """生成趋势分析"""
        # 按时间分组
        from collections import defaultdict
        daily_scores = defaultdict(list)
        
        for r in results:
            day = r.timestamp.date().isoformat()
            daily_scores[day].append(r.score)
        
        return [
            {'date': day, 'average_score': sum(scores) / len(scores)}
            for day, scores in sorted(daily_scores.items())
        ]
    
    async def _generate_recommendations(self, results: List[InspectionResult]) -> List[str]:
        """生成改进建议"""
        return await self.evolution_engine.generate_recommendations(results)