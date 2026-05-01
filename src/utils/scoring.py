"""
评分工具
"""
from typing import List, Dict, Any
import numpy as np


class ScoringEngine:
    """评分引擎"""
    
    def __init__(self):
        self.weights = {
            'accuracy': 0.3,
            'completeness': 0.2,
            'timeliness': 0.15,
            'politeness': 0.2,
            'effectiveness': 0.15
        }
    
    def calculate_weighted_score(self, scores: Dict[str, float]) -> float:
        """
        计算加权分数
        
        Args:
            scores: 各维度分数
            
        Returns:
            float: 加权总分
        """
        total_weight = 0
        weighted_sum = 0
        
        for dimension, score in scores.items():
            weight = self.weights.get(dimension, 0.1)
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0
    
    def normalize_score(self, score: float, min_val: float = 0, max_val: float = 100) -> float:
        """
        标准化分数到0-1范围
        
        Args:
            score: 原始分数
            min_val: 最小值
            max_val: 最大值
            
        Returns:
            float: 标准化后的分数
        """
        if max_val == min_val:
            return 0.5
        return (score - min_val) / (max_val - min_val)
    
    def calculate_percentile(self, score: float, all_scores: List[float]) -> float:
        """
        计算百分位数
        
        Args:
            score: 当前分数
            all_scores: 所有分数列表
            
        Returns:
            float: 百分位数 (0-100)
        """
        if not all_scores:
            return 50.0
        
        below_count = sum(1 for s in all_scores if s < score)
        return (below_count / len(all_scores)) * 100
    
    def detect_outliers(self, scores: List[float], threshold: float = 2.0) -> List[int]:
        """
        检测异常值
        
        Args:
            scores: 分数列表
            threshold: 标准差阈值
            
        Returns:
            List[int]: 异常值的索引列表
        """
        if len(scores) < 3:
            return []
        
        mean = np.mean(scores)
        std = np.std(scores)
        
        outliers = []
        for i, score in enumerate(scores):
            z_score = abs(score - mean) / std if std > 0 else 0
            if z_score > threshold:
                outliers.append(i)
        
        return outliers
    
    def trend_analysis(self, scores: List[float], window_size: int = 5) -> Dict[str, Any]:
        """
        趋势分析
        
        Args:
            scores: 分数时间序列
            window_size: 移动平均窗口大小
            
        Returns:
            Dict: 趋势分析结果
        """
        if len(scores) < 2:
            return {
                'trend': 'insufficient_data',
                'slope': 0,
                'moving_average': scores
            }
        
        # 计算移动平均
        moving_avg = []
        for i in range(len(scores)):
            start = max(0, i - window_size + 1)
            window = scores[start:i+1]
            moving_avg.append(sum(window) / len(window))
        
        # 计算趋势线斜率
        x = np.arange(len(scores))
        slope = np.polyfit(x, scores, 1)[0]
        
        # 判断趋势
        if slope > 0.01:
            trend = 'improving'
        elif slope < -0.01:
            trend = 'declining'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'slope': float(slope),
            'moving_average': moving_avg,
            'current_vs_average': scores[-1] - np.mean(scores) if scores else 0
        }
    
    def calculate_consistency(self, scores: List[float]) -> float:
        """
        计算一致性（稳定性）
        
        Args:
            scores: 分数列表
            
        Returns:
            float: 一致性分数 (0-1)，越高越稳定
        """
        if len(scores) < 2:
            return 1.0
        
        std = np.std(scores)
        mean = np.mean(scores)
        
        if mean == 0:
            return 1.0
        
        # 变异系数
        cv = std / mean
        
        # 转换为一致性分数
        consistency = max(0, 1 - cv)
        
        return consistency
    
    def benchmark_comparison(self, score: float, benchmarks: Dict[str, float]) -> Dict[str, Any]:
        """
        与基准值比较
        
        Args:
            score: 当前分数
            benchmarks: 基准值字典，如 {'industry_avg': 75, 'top_performer': 95}
            
        Returns:
            Dict: 比较结果
        """
        comparisons = {}
        
        for benchmark_name, benchmark_value in benchmarks.items():
            diff = score - benchmark_value
            diff_percent = (diff / benchmark_value * 100) if benchmark_value != 0 else 0
            
            comparisons[benchmark_name] = {
                'benchmark_value': benchmark_value,
                'difference': diff,
                'difference_percent': diff_percent,
                'status': 'above' if diff > 0 else 'below' if diff < 0 else 'equal'
            }
        
        return comparisons
    
    def calculate_quality_grade(self, score: float) -> str:
        """
        计算质量等级
        
        Args:
            score: 分数 (0-1)
            
        Returns:
            str: 质量等级
        """
        if score >= 0.9:
            return 'A'
        elif score >= 0.8:
            return 'B'
        elif score >= 0.7:
            return 'C'
        elif score >= 0.6:
            return 'D'
        else:
            return 'F'
    
    def generate_score_report(self, scores: List[float]) -> Dict[str, Any]:
        """
        生成评分报告
        
        Args:
            scores: 分数列表
            
        Returns:
            Dict: 评分报告
        """
        if not scores:
            return {}
        
        return {
            'count': len(scores),
            'mean': float(np.mean(scores)),
            'median': float(np.median(scores)),
            'std': float(np.std(scores)),
            'min': float(np.min(scores)),
            'max': float(np.max(scores)),
            'range': float(np.max(scores) - np.min(scores)),
            'consistency': self.calculate_consistency(scores),
            'trend': self.trend_analysis(scores),
            'outliers': self.detect_outliers(scores),
            'grade_distribution': self._calculate_grade_distribution(scores)
        }
    
    def _calculate_grade_distribution(self, scores: List[float]) -> Dict[str, int]:
        """计算等级分布"""
        distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
        
        for score in scores:
            grade = self.calculate_quality_grade(score)
            distribution[grade] += 1
        
        return distribution
