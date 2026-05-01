"""
知识库管理模块
"""
import json
import hashlib
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import aiofiles
from pathlib import Path


class KnowledgeEntry:
    """知识条目"""
    
    def __init__(self, content: str, source: str, category: str = 'general', metadata: Dict = None):
        self.id = hashlib.md5(content.encode()).hexdigest()[:12]
        self.content = content
        self.source = source
        self.category = category
        self.metadata = metadata or {}
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.usage_count = 0
        self.effectiveness_score = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'content': self.content,
            'source': self.source,
            'category': self.category,
            'metadata': self.metadata,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'usage_count': self.usage_count,
            'effectiveness_score': self.effectiveness_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'KnowledgeEntry':
        entry = cls(
            content=data['content'],
            source=data['source'],
            category=data['category'],
            metadata=data.get('metadata', {})
        )
        entry.id = data['id']
        entry.created_at = datetime.fromisoformat(data['created_at'])
        entry.updated_at = datetime.fromisoformat(data['updated_at'])
        entry.usage_count = data.get('usage_count', 0)
        entry.effectiveness_score = data.get('effectiveness_score', 0.0)
        return entry


class KnowledgeBase:
    """
    知识库管理器
    
    功能：
    1. 知识条目的增删改查
    2. 知识分类管理
    3. 知识检索与匹配
    4. 知识有效性评估
    5. 知识库自优化
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.storage_path = Path(config.get('storage_path', './data/knowledge_base'))
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # 内存中的知识库
        self.entries: Dict[str, KnowledgeEntry] = {}
        self.categories: set = set()
        
        # 索引
        self.keyword_index: Dict[str, List[str]] = {}
        self.category_index: Dict[str, List[str]] = {}
        
        # 加载已有知识
        asyncio.create_task(self._load_knowledge())
    
    async def _load_knowledge(self):
        """从存储加载知识"""
        knowledge_file = self.storage_path / 'knowledge.json'
        if knowledge_file.exists():
            try:
                async with aiofiles.open(knowledge_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    data = json.loads(content)
                    
                    for entry_data in data.get('entries', []):
                        entry = KnowledgeEntry.from_dict(entry_data)
                        self.entries[entry.id] = entry
                        self.categories.add(entry.category)
                        self._update_index(entry)
                        
            except Exception as e:
                print(f"加载知识库失败: {e}")
    
    async def save(self):
        """保存知识库到存储"""
        knowledge_file = self.storage_path / 'knowledge.json'
        data = {
            'entries': [entry.to_dict() for entry in self.entries.values()],
            'categories': list(self.categories),
            'last_updated': datetime.now().isoformat()
        }
        
        async with aiofiles.open(knowledge_file, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=2))
    
    async def add_knowledge(self, content: str, source: str = 'manual', 
                          category: str = 'general', metadata: Dict = None) -> str:
        """
        添加新知识
        
        Args:
            content: 知识内容
            source: 知识来源
            category: 知识分类
            metadata: 元数据
            
        Returns:
            str: 知识条目ID
        """
        # 检查是否已存在相似知识
        similar = await self._find_similar(content)
        if similar and similar[0]['similarity'] > 0.95:
            # 更新现有知识
            existing_id = similar[0]['id']
            self.entries[existing_id].updated_at = datetime.now()
            self.entries[existing_id].metadata.update(metadata or {})
            return existing_id
        
        # 创建新条目
        entry = KnowledgeEntry(content, source, category, metadata)
        self.entries[entry.id] = entry
        self.categories.add(category)
        self._update_index(entry)
        
        # 保存
        await self.save()
        
        return entry.id
    
    async def update_knowledge(self, entry_id: str, **kwargs) -> bool:
        """更新知识条目"""
        if entry_id not in self.entries:
            return False
        
        entry = self.entries[entry_id]
        
        if 'content' in kwargs:
            entry.content = kwargs['content']
            # 重新索引
            self._remove_from_index(entry_id)
            self._update_index(entry)
        
        if 'category' in kwargs:
            entry.category = kwargs['category']
            self.categories.add(entry.category)
        
        if 'metadata' in kwargs:
            entry.metadata.update(kwargs['metadata'])
        
        entry.updated_at = datetime.now()
        await self.save()
        
        return True
    
    async def delete_knowledge(self, entry_id: str) -> bool:
        """删除知识条目"""
        if entry_id not in self.entries:
            return False
        
        self._remove_from_index(entry_id)
        del self.entries[entry_id]
        await self.save()
        
        return True
    
    async def query(self, query: str, category: Optional[str] = None, 
                   top_k: int = 5) -> List[Dict[str, Any]]:
        """
        查询知识库
        
        Args:
            query: 查询内容
            category: 指定分类
            top_k: 返回结果数量
            
        Returns:
            List[Dict]: 匹配的知识条目
        """
        results = []
        
        # 提取查询关键词
        query_keywords = self._extract_keywords(query)
        
        # 候选条目
        candidates = set()
        for keyword in query_keywords:
            if keyword in self.keyword_index:
                candidates.update(self.keyword_index[keyword])
        
        # 按分类过滤
        if category:
            candidates = candidates & set(self.category_index.get(category, []))
        
        # 计算相似度
        for entry_id in candidates:
            entry = self.entries[entry_id]
            similarity = self._calculate_similarity(query, entry.content)
            
            if similarity > 0.3:  # 阈值
                results.append({
                    'id': entry.id,
                    'content': entry.content,
                    'category': entry.category,
                    'similarity': similarity,
                    'effectiveness': entry.effectiveness_score,
                    'usage_count': entry.usage_count
                })
        
        # 排序并返回top_k
        results.sort(key=lambda x: (x['similarity'], x['effectiveness']), reverse=True)
        
        # 更新使用计数
        for result in results[:top_k]:
            self.entries[result['id']].usage_count += 1
        
        return results[:top_k]
    
    async def update_effectiveness(self, entry_id: str, feedback: float):
        """
        更新知识有效性评分
        
        Args:
            entry_id: 知识条目ID
            feedback: 反馈分数 (0-1)
        """
        if entry_id in self.entries:
            entry = self.entries[entry_id]
            # 移动平均
            entry.effectiveness_score = (
                entry.effectiveness_score * 0.8 + feedback * 0.2
            )
            await self.save()
    
    async def get_statistics(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        total_entries = len(self.entries)
        
        category_stats = {}
        for category in self.categories:
            count = len(self.category_index.get(category, []))
            category_stats[category] = count
        
        effectiveness_scores = [e.effectiveness_score for e in self.entries.values()]
        avg_effectiveness = sum(effectiveness_scores) / len(effectiveness_scores) if effectiveness_scores else 0
        
        return {
            'total_entries': total_entries,
            'categories': category_stats,
            'average_effectiveness': avg_effectiveness,
            'total_usage': sum(e.usage_count for e in self.entries.values()),
            'last_updated': max((e.updated_at for e in self.entries.values()), default=None)
        }
    
    async def optimize(self):
        """优化知识库"""
        # 移除低效知识
        low_effectiveness_threshold = self.config.get('effectiveness_threshold', 0.3)
        to_remove = [
            entry_id for entry_id, entry in self.entries.items()
            if entry.effectiveness_score < low_effectiveness_threshold 
            and entry.usage_count > 10  # 使用次数足够多才判断
        ]
        
        for entry_id in to_remove:
            await self.delete_knowledge(entry_id)
        
        # 合并相似知识
        await self._merge_similar_knowledge()
        
        await self.save()
    
    async def _merge_similar_knowledge(self):
        """合并相似知识"""
        merged = set()
        
        for entry_id, entry in self.entries.items():
            if entry_id in merged:
                continue
            
            similar = await self._find_similar(entry.content, exclude_id=entry_id)
            
            for sim in similar:
                if sim['similarity'] > 0.85 and sim['id'] not in merged:
                    # 合并内容
                    entry.content += f"\n\n补充: {self.entries[sim['id']].content}"
                    entry.updated_at = datetime.now()
                    merged.add(sim['id'])
        
        # 删除已合并的条目
        for entry_id in merged:
            await self.delete_knowledge(entry_id)
    
    async def _find_similar(self, content: str, exclude_id: str = None) -> List[Dict]:
        """查找相似知识"""
        results = []
        
        for entry_id, entry in self.entries.items():
            if entry_id == exclude_id:
                continue
            
            similarity = self._calculate_similarity(content, entry.content)
            if similarity > 0.5:
                results.append({
                    'id': entry_id,
                    'similarity': similarity
                })
        
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results
    
    def _update_index(self, entry: KnowledgeEntry):
        """更新索引"""
        # 关键词索引
        keywords = self._extract_keywords(entry.content)
        for keyword in keywords:
            if keyword not in self.keyword_index:
                self.keyword_index[keyword] = []
            if entry.id not in self.keyword_index[keyword]:
                self.keyword_index[keyword].append(entry.id)
        
        # 分类索引
        if entry.category not in self.category_index:
            self.category_index[entry.category] = []
        if entry.id not in self.category_index[entry.category]:
            self.category_index[entry.category].append(entry.id)
    
    def _remove_from_index(self, entry_id: str):
        """从索引中移除"""
        # 从关键词索引移除
        for keyword, ids in self.keyword_index.items():
            if entry_id in ids:
                ids.remove(entry_id)
        
        # 从分类索引移除
        for category, ids in self.category_index.items():
            if entry_id in ids:
                ids.remove(entry_id)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取（实际应用中可以使用更复杂的NLP方法）
        import jieba
        words = jieba.lcut(text)
        # 过滤停用词和短词
        stopwords = {'的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        keywords = [w for w in words if len(w) > 1 and w not in stopwords]
        return list(set(keywords))[:20]  # 限制关键词数量
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        # 使用简单的Jaccard相似度
        set1 = set(self._extract_keywords(text1))
        set2 = set(self._extract_keywords(text2))
        
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def size(self) -> int:
        """获取知识库大小"""
        return len(self.entries)
    
    async def export(self, format: str = 'json') -> str:
        """导出知识库"""
        if format == 'json':
            return json.dumps(
                [entry.to_dict() for entry in self.entries.values()],
                ensure_ascii=False,
                indent=2
            )
        elif format == 'csv':
            import csv
            import io
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(['ID', 'Content', 'Category', 'Source', 'Created At', 'Usage Count', 'Effectiveness'])
            for entry in self.entries.values():
                writer.writerow([
                    entry.id, entry.content, entry.category, 
                    entry.source, entry.created_at.isoformat(),
                    entry.usage_count, entry.effectiveness_score
                ])
            return output.getvalue()
        else:
            raise ValueError(f"不支持的格式: {format}")
    
    async def import_knowledge(self, data: str, format: str = 'json'):
        """导入知识"""
        if format == 'json':
            entries_data = json.loads(data)
            for entry_data in entries_data:
                await self.add_knowledge(
                    content=entry_data['content'],
                    source=entry_data.get('source', 'import'),
                    category=entry_data.get('category', 'general'),
                    metadata=entry_data.get('metadata', {})
                )
        else:
            raise ValueError(f"不支持的格式: {format}")