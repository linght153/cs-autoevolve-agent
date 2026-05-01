"""
NLP处理工具
"""
import re
import jieba
import jieba.analyse
from typing import List, Dict, Any, Tuple
import numpy as np


class NLPProcessor:
    """自然语言处理工具类"""
    
    def __init__(self):
        # 加载自定义词典（如果有）
        self.stopwords = self._load_stopwords()
    
    def _load_stopwords(self) -> set:
        """加载停用词"""
        default_stopwords = {
            '的', '了', '是', '在', '我', '有', '和', '就', '不', '人', 
            '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
            '你', '会', '着', '没有', '看', '好', '自己', '这', '那',
            '啊', '呢', '吧', '吗', '哦', '嗯', '哈'
        }
        return default_stopwords
    
    def segment(self, text: str) -> List[str]:
        """
        分词
        
        Args:
            text: 输入文本
            
        Returns:
            List[str]: 分词结果
        """
        words = jieba.lcut(text)
        return [w for w in words if w.strip() and w not in self.stopwords]
    
    def extract_keywords(self, text: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        提取关键词
        
        Args:
            text: 输入文本
            top_k: 返回关键词数量
            
        Returns:
            List[Tuple[str, float]]: 关键词及其权重
        """
        keywords = jieba.analyse.extract_tags(
            text, 
            topK=top_k, 
            withWeight=True
        )
        return keywords
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """
        提取命名实体（简化版）
        
        Args:
            text: 输入文本
            
        Returns:
            List[Dict]: 实体列表
        """
        entities = []
        
        # 简单的规则匹配（实际应用中使用NER模型）
        # 电话号码
        phone_pattern = r'1[3-9]\d{9}'
        phones = re.findall(phone_pattern, text)
        for phone in phones:
            entities.append({
                'text': phone,
                'type': 'PHONE',
                'start': text.index(phone),
                'end': text.index(phone) + len(phone)
            })
        
        # 邮箱
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, text)
        for email in emails:
            entities.append({
                'text': email,
                'type': 'EMAIL',
                'start': text.index(email),
                'end': text.index(email) + len(email)
            })
        
        # 订单号（示例模式）
        order_pattern = r'[A-Z]{2}\d{10,12}'
        orders = re.findall(order_pattern, text)
        for order in orders:
            entities.append({
                'text': order,
                'type': 'ORDER_ID',
                'start': text.index(order),
                'end': text.index(order) + len(order)
            })
        
        return entities
    
    def calculate_similarity(self, text1: str, text2: str, method: str = 'cosine') -> float:
        """
        计算文本相似度
        
        Args:
            text1: 文本1
            text2: 文本2
            method: 相似度计算方法
            
        Returns:
            float: 相似度分数 (0-1)
        """
        if method == 'cosine':
            return self._cosine_similarity(text1, text2)
        elif method == 'jaccard':
            return self._jaccard_similarity(text1, text2)
        else:
            raise ValueError(f"不支持的相似度计算方法: {method}")
    
    def _cosine_similarity(self, text1: str, text2: str) -> float:
        """计算余弦相似度"""
        # 分词
        words1 = set(self.segment(text1))
        words2 = set(self.segment(text2))
        
        # 构建词向量
        all_words = words1 | words2
        vec1 = [1 if word in words1 else 0 for word in all_words]
        vec2 = [1 if word in words2 else 0 for word in all_words]
        
        # 计算余弦相似度
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """计算Jaccard相似度"""
        words1 = set(self.segment(text1))
        words2 = set(self.segment(text2))
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def sentiment_analysis(self, text: str) -> Dict[str, Any]:
        """
        情感分析（简化版）
        
        Args:
            text: 输入文本
            
        Returns:
            Dict: 情感分析结果
        """
        # 简单的情感词典方法
        positive_words = {
            '好', '棒', '优秀', '满意', '感谢', '喜欢', '不错', '完美',
            '赞', '给力', '专业', '耐心', '贴心', '周到', '快速', '高效'
        }
        negative_words = {
            '差', '糟糕', '失望', '慢', '差劲', '生气', '愤怒', '不满',
            '不好', '垃圾', '无语', '郁闷', '麻烦', '困难', '问题', '错误'
        }
        
        words = set(self.segment(text))
        
        positive_count = len(words & positive_words)
        negative_count = len(words & negative_words)
        
        total = positive_count + negative_count
        if total == 0:
            sentiment = 'neutral'
            score = 0.5
        else:
            score = positive_count / total
            if score > 0.6:
                sentiment = 'positive'
            elif score < 0.4:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'score': score,
            'positive_count': positive_count,
            'negative_count': negative_count
        }
    
    def intent_classification(self, text: str) -> Dict[str, Any]:
        """
        意图分类（简化版）
        
        Args:
            text: 输入文本
            
        Returns:
            Dict: 意图分类结果
        """
        # 定义意图关键词
        intents = {
            'inquiry': ['怎么', '如何', '什么', '为什么', '请问', '咨询'],
            'complaint': ['投诉', '举报', '不满', '太差', '有问题', '不好'],
            'praise': ['感谢', '谢谢', '好评', '满意', '不错', '很棒'],
            'request': ['请帮我', '需要', '想要', '要求', '申请'],
            'urgent': ['紧急', '马上', '立刻', '尽快', '着急', '急']]
        }
        
        text_lower = text.lower()
        scores = {}
        
        for intent, keywords in intents.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            scores[intent] = score
        
        # 获取最高分的意图
        if scores:
            max_intent = max(scores, key=scores.get)
            max_score = scores[max_intent]
            
            if max_score > 0:
                return {
                    'intent': max_intent,
                    'confidence': min(1.0, max_score / 3),
                    'all_scores': scores
                }
        
        return {
            'intent': 'unknown',
            'confidence': 0.0,
            'all_scores': scores
        }
    
    def text_summary(self, text: str, max_length: int = 100) -> str:
        """
        文本摘要（简化版）
        
        Args:
            text: 输入文本
            max_length: 最大长度
            
        Returns:
            str: 摘要
        """
        # 提取关键句子
        sentences = re.split(r'[。！？]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return text[:max_length]
        
        # 基于关键词密度选择关键句子
        keywords = self.extract_keywords(text, top_k=5)
        keyword_set = set(kw[0] for kw in keywords)
        
        sentence_scores = []
        for sent in sentences:
            words = set(self.segment(sent))
            score = len(words & keyword_set)
            sentence_scores.append((sent, score))
        
        # 选择得分最高的句子
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        
        summary = ''
        for sent, _ in sentence_scores:
            if len(summary) + len(sent) <= max_length:
                summary += sent + '。'
            else:
                break
        
        return summary if summary else text[:max_length]
    
    def detect_language(self, text: str) -> str:
        """
        检测语言类型
        
        Args:
            text: 输入文本
            
        Returns:
            str: 语言代码
        """
        # 简单的语言检测
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        if chinese_chars > english_chars:
            return 'zh'
        elif english_chars > chinese_chars:
            return 'en'
        else:
            return 'unknown'
    
    def clean_text(self, text: str) -> str:
        """
        清洗文本
        
        Args:
            text: 输入文本
            
        Returns:
            str: 清洗后的文本
        """
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text)
        # 去除特殊字符
        text = re.sub(r'[^\u4e00-\u9fff\u3000-\u303fa-zA-Z0-9\s.,!?;:"''()-]', '', text)
        # 去除重复标点
        text = re.sub(r'([。！？，、；：""''（）])\1+', r'\1', text)
        
        return text.strip()


# 全局NLP处理器实例
_nlp_processor = None

def get_nlp_processor() -> NLPProcessor:
    """获取全局NLP处理器实例"""
    global _nlp_processor
    if _nlp_processor is None:
        _nlp_processor = NLPProcessor()
    return _nlp_processor
