# 智能客服质检与知识库自进化 Agent

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

一个智能化的客服质检系统，具备实时监控、自动评分、知识库管理和自进化能力。

## 🌟 核心特性

### 1. 智能质检
- **多维度评估**：响应时间、准确性、礼貌程度、解决率、沟通技巧
- **实时监控**：7×24小时不间断质检
- **自动评分**：基于AI的智能评分系统
- **问题识别**：自动识别服务中的问题点

### 2. 知识库管理
- **自动更新**：从优质对话中自动提取知识
- **智能检索**：基于语义的知识检索
- **有效性评估**：持续追踪知识的使用效果
- **自动优化**：定期清理低效知识，合并相似内容

### 3. 自进化系统
- **模式学习**：从质检结果中学习改进模式
- **规则生成**：自动生成优化规则
- **持续改进**：系统性能随时间自动提升
- **趋势预测**：预测潜在问题并提前预警

### 4. 可视化监控
- **实时仪表盘**：Web界面实时展示关键指标
- **趋势分析**：历史数据趋势可视化
- **报告导出**：支持多种格式的报告导出
- **告警通知**：异常情况及时通知

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip 或 conda

### 安装

1. 克隆仓库
```bash
git clone https://github.com/linght153/cs-autoevolve-agent.git
cd cs-autoevolve-agent
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 下载NLTK数据（首次运行）
```python
import nltk
nltk.download('punkt')
```

### 运行

#### 模式1: API服务器
```bash
python main.py --mode api
```
API文档将自动在 http://localhost:8000/docs 可用

#### 模式2: Web仪表盘
```bash
python main.py --mode web
```
仪表盘将在 http://localhost:8501 启动

#### 模式3: 同时运行API和Web
```bash
python main.py --mode all
```

#### 模式4: 仅运行Agent核心
```bash
python main.py --mode agent
```

## 📖 API文档

### 核心接口

#### 1. 对话质检
```http
POST /inspect
Content-Type: application/json

{
  "conversation_id": "conv_001",
  "customer_id": "cust_001",
  "agent_id": "agent_001",
  "messages": [
    {"role": "customer", "content": "你好，我想咨询一下退货流程"},
    {"role": "agent", "content": "您好！很高兴为您服务。退货流程如下：..."}
  ]
}
```

#### 2. 批量质检
```http
POST /inspect/batch
Content-Type: application/json

[
  {
    "conversation_id": "conv_001",
    "customer_id": "cust_001",
    "agent_id": "agent_001",
    "messages": [...]
  }
]
```

#### 3. 查询知识库
```http
POST /knowledge/query
Content-Type: application/json

{
  "query": "退货流程",
  "top_k": 5
}
```

#### 4. 获取统计信息
```http
GET /statistics
```

#### 5. 导出报告
```http
POST /report/export
Content-Type: application/json

{
  "start_date": "2024-01-01T00:00:00",
  "end_date": "2024-01-31T23:59:59"
}
```

## ⚙️ 配置说明

配置文件位于 `config/default.yaml`，主要配置项：

### 质检配置
```yaml
quality:
  response_time_threshold: 30  # 响应时间阈值（秒）
  quality_threshold: 0.7       # 质量分数阈值
  batch_size: 10               # 批处理大小
  check_interval: 5            # 检查间隔（秒）
```

### 知识库配置
```yaml
knowledge_base:
  storage_path: "./data/knowledge_base"
  effectiveness_threshold: 0.3  # 知识有效性阈值
  similarity_threshold: 0.85    # 相似度阈值
```

### 自进化配置
```yaml
evolution:
  learning_rate: 0.1            # 学习率
  min_samples: 100              # 最小样本数
  confidence_threshold: 0.7     # 置信度阈值
  evolution_interval: 86400     # 进化间隔（秒）
```

## 📊 项目结构

```
cs-autoevolve-agent/
├── src/
│   ├── core/              # 核心模块
│   │   ├── agent.py       # 主Agent
│   │   ├── quality_inspector.py  # 质检模块
│   │   ├── knowledge_base.py     # 知识库模块
│   │   └── evolution_engine.py   # 自进化引擎
│   ├── utils/             # 工具模块
│   │   ├── nlp.py         # NLP处理
│   │   ├── scoring.py     # 评分工具
│   │   └── logger.py      # 日志工具
│   ├── api/               # API模块
│   │   └── server.py      # FastAPI服务器
│   └── web/               # Web界面
│       └── dashboard.py   # Streamlit仪表盘
├── config/                # 配置文件
│   └── default.yaml       # 默认配置
├── data/                  # 数据存储
│   └── knowledge_base/    # 知识库数据
├── logs/                  # 日志文件
├── tests/                 # 测试文件
├── main.py                # 主入口
├── requirements.txt       # 依赖包
└── README.md              # 项目说明
```

## 🔧 开发指南

### 运行测试
```bash
pytest tests/
```

### 代码格式化
```bash
black src/
```

### 类型检查
```bash
mypy src/
```

## 📝 使用示例

### 示例1: 基础质检
```python
import asyncio
from src.core.agent import CustomerServiceAgent, Conversation

async def main():
    # 创建Agent
    config = {
        'response_time_threshold': 30,
        'quality_threshold': 0.7
    }
    agent = CustomerServiceAgent(config)
    
    # 创建对话
    conversation = Conversation(
        id="conv_001",
        customer_id="cust_001",
        agent_id="agent_001",
        messages=[
            {"role": "customer", "content": "你好，我想退货"},
            {"role": "agent", "content": "您好！请问是什么原因需要退货呢？"},
            {"role": "customer", "content": "商品有质量问题"},
            {"role": "agent", "content": "非常抱歉给您带来不便。请您提供订单号，我帮您处理退货。"}
        ],
        timestamp=datetime.now(),
        metadata={}
    )
    
    # 质检
    result = await agent.process_conversation(conversation)
    
    print(f"质检分数: {result.score:.2%}")
    print(f"发现问题: {len(result.issues)}个")
    print(f"改进建议: {result.suggestions}")

asyncio.run(main())
```

### 示例2: 知识库查询
```python
from src.core.knowledge_base import KnowledgeBase

async def main():
    kb = KnowledgeBase({})
    
    # 添加知识
    entry_id = await kb.add_knowledge(
        content="退货流程：1.登录账户 2.进入订单 3.申请退货 4.填写原因 5.等待审核",
        category="policy",
        source="manual"
    )
    
    # 查询知识
    results = await kb.query("怎么退货？", top_k=3)
    for result in results:
        print(f"相似度: {result['similarity']:.2%}")
        print(f"内容: {result['content']}")

asyncio.run(main())
```

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能Web框架
- [Streamlit](https://streamlit.io/) - 数据应用框架
- [Jieba](https://github.com/fxsjy/jieba) - 中文分词工具

## 📞 联系方式

- 项目主页: https://github.com/linght153/cs-autoevolve-agent
- 问题反馈: https://github.com/linght153/cs-autoevolve-agent/issues

---

**如果这个项目对你有帮助，请给个 ⭐️ Star！**
