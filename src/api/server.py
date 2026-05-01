"""
API服务器
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
import uvicorn

from ..core.agent import CustomerServiceAgent, Conversation, InspectionResult
from ..utils.logger import setup_logger


# 请求/响应模型
class ConversationRequest(BaseModel):
    conversation_id: str
    customer_id: str
    agent_id: str
    messages: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = {}


class InspectionResponse(BaseModel):
    conversation_id: str
    score: float
    issues: List[Dict[str, Any]]
    suggestions: List[str]
    timestamp: str


class QueryRequest(BaseModel):
    query: str
    category: Optional[str] = None
    top_k: int = 5


class ReportRequest(BaseModel):
    start_date: str
    end_date: str


# 全局Agent实例
agent: Optional[CustomerServiceAgent] = None
logger = setup_logger('api_server')


def create_app(config: Dict[str, Any]) -> FastAPI:
    """创建FastAPI应用"""
    global agent
    
    app = FastAPI(
        title="智能客服质检与知识库自进化 Agent API",
        description="提供对话质检、知识库管理、自进化等功能",
        version="1.0.0"
    )
    
    # CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 初始化Agent
    agent = CustomerServiceAgent(config)
    
    @app.on_event("startup")
    async def startup_event():
        """启动事件"""
        logger.info("正在启动Agent...")
        asyncio.create_task(agent.start())
    
    @app.on_event("shutdown")
    async def shutdown_event():
        """关闭事件"""
        logger.info("正在停止Agent...")
        await agent.stop()
    
    @app.get("/")
    async def root():
        """根路径"""
        return {
            "message": "智能客服质检与知识库自进化 Agent API",
            "version": "1.0.0",
            "status": "running"
        }
    
    @app.get("/health")
    async def health_check():
        """健康检查"""
        return {
            "status": "healthy",
            "agent_running": agent.is_running if agent else False,
            "timestamp": datetime.now().isoformat()
        }
    
    @app.post("/inspect", response_model=InspectionResponse)
    async def inspect_conversation(request: ConversationRequest):
        """
        质检单条对话
        
        - **conversation_id**: 对话ID
        - **customer_id**: 客户ID
        - **agent_id**: 客服ID
        - **messages**: 消息列表
        """
        try:
            conversation = Conversation(
                id=request.conversation_id,
                customer_id=request.customer_id,
                agent_id=request.agent_id,
                messages=request.messages,
                timestamp=datetime.now(),
                metadata=request.metadata
            )
            
            result = await agent.process_conversation(conversation)
            
            return InspectionResponse(
                conversation_id=result.conversation_id,
                score=result.score,
                issues=result.issues,
                suggestions=result.suggestions,
                timestamp=result.timestamp.isoformat()
            )
        except Exception as e:
            logger.error(f"质检失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/inspect/batch")
    async def inspect_batch(conversations: List[ConversationRequest]):
        """批量质检对话"""
        try:
            results = []
            for req in conversations:
                conversation = Conversation(
                    id=req.conversation_id,
                    customer_id=req.customer_id,
                    agent_id=req.agent_id,
                    messages=req.messages,
                    timestamp=datetime.now(),
                    metadata=req.metadata
                )
                result = await agent.process_conversation(conversation)
                results.append({
                    "conversation_id": result.conversation_id,
                    "score": result.score,
                    "issues_count": len(result.issues),
                    "timestamp": result.timestamp.isoformat()
                })
            
            return {"results": results, "total": len(results)}
        except Exception as e:
            logger.error(f"批量质检失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/statistics")
    async def get_statistics():
        """获取统计信息"""
        try:
            stats = agent.get_statistics()
            return stats
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/knowledge/query")
    async def query_knowledge(request: QueryRequest):
        """查询知识库"""
        try:
            results = await agent.query_knowledge(request.query)
            return {
                "query": request.query,
                "results": results[:request.top_k],
                "total": len(results)
            }
        except Exception as e:
            logger.error(f"知识库查询失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/knowledge/add")
    async def add_knowledge(
        content: str,
        category: str = "general",
        source: str = "api",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """添加知识到知识库"""
        try:
            entry_id = await agent.knowledge_base.add_knowledge(
                content=content,
                source=source,
                category=category,
                metadata=metadata or {}
            )
            return {
                "success": True,
                "entry_id": entry_id,
                "message": "知识添加成功"
            }
        except Exception as e:
            logger.error(f"添加知识失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/knowledge/statistics")
    async def get_knowledge_statistics():
        """获取知识库统计"""
        try:
            stats = await agent.knowledge_base.get_statistics()
            return stats
        except Exception as e:
            logger.error(f"获取知识库统计失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/report/export")
    async def export_report(request: ReportRequest):
        """导出质检报告"""
        try:
            start_date = datetime.fromisoformat(request.start_date)
            end_date = datetime.fromisoformat(request.end_date)
            
            report = await agent.export_report(start_date, end_date)
            return report
        except Exception as e:
            logger.error(f"导出报告失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/recommendations")
    async def get_recommendations():
        """获取改进建议"""
        try:
            from ..core.evolution_engine import EvolutionEngine
            engine = EvolutionEngine({})
            recommendations = await engine.generate_recommendations(
                agent.inspection_results[-100:]  # 最近100条
            )
            return {
                "recommendations": recommendations,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"生成建议失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/evolution/trigger")
    async def trigger_evolution(background_tasks: BackgroundTasks):
        """手动触发自进化"""
        try:
            background_tasks.add_task(
                agent.evolution_engine.evolve,
                agent.inspection_results,
                agent.knowledge_base
            )
            return {
                "success": True,
                "message": "自进化任务已启动"
            }
        except Exception as e:
            logger.error(f"触发自进化失败: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    return app


def run_server(config: Dict[str, Any], host: str = "0.0.0.0", port: int = 8000):
    """运行服务器"""
    app = create_app(config)
    uvicorn.run(app, host=host, port=port)
