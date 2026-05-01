"""
质检模块测试
"""
import pytest
from datetime import datetime
from src.core.quality_inspector import QualityInspector
from src.core.agent import Conversation


@pytest.fixture
def inspector():
    """创建质检器实例"""
    config = {
        'response_time_threshold': 30,
        'quality_threshold': 0.7
    }
    return QualityInspector(config)


@pytest.fixture
def sample_conversation():
    """创建示例对话"""
    return Conversation(
        id="test_001",
        customer_id="cust_001",
        agent_id="agent_001",
        messages=[
            {
                "role": "customer",
                "content": "你好，我想咨询一下退货流程",
                "timestamp": 1705312800
            },
            {
                "role": "agent",
                "content": "您好！很高兴为您服务。退货流程如下：1.登录账户 2.进入订单 3.申请退货",
                "timestamp": 1705312810
            },
            {
                "role": "customer",
                "content": "好的，谢谢",
                "timestamp": 1705312820
            },
            {
                "role": "agent",
                "content": "不客气！请问还有其他问题吗？",
                "timestamp": 1705312830
            }
        ],
        timestamp=datetime.now(),
        metadata={}
    )


@pytest.mark.asyncio
async def test_inspect_conversation(inspector, sample_conversation):
    """测试对话质检"""
    result = await inspector.inspect(sample_conversation)
    
    assert result.conversation_id == "test_001"
    assert 0 <= result.score <= 1
    assert isinstance(result.issues, list)
    assert isinstance(result.suggestions, list)


@pytest.mark.asyncio
async def test_response_time_check(inspector, sample_conversation):
    """测试响应时间检查"""
    score, issues, suggestions = await inspector._check_response_time(sample_conversation)
    
    assert 0 <= score <= 1
    assert isinstance(issues, list)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_accuracy_check(inspector, sample_conversation):
    """测试准确性检查"""
    score, issues, suggestions = await inspector._check_accuracy(sample_conversation)
    
    assert 0 <= score <= 1
    assert isinstance(issues, list)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_politeness_check(inspector, sample_conversation):
    """测试礼貌程度检查"""
    score, issues, suggestions = await inspector._check_politeness(sample_conversation)
    
    assert 0 <= score <= 1
    assert isinstance(issues, list)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_resolution_check(inspector, sample_conversation):
    """测试问题解决检查"""
    score, issues, suggestions = await inspector._check_resolution(sample_conversation)
    
    assert 0 <= score <= 1
    assert isinstance(issues, list)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_communication_skill_check(inspector, sample_conversation):
    """测试沟通技巧检查"""
    score, issues, suggestions = await inspector._check_communication_skill(sample_conversation)
    
    assert 0 <= score <= 1
    assert isinstance(issues, list)
    assert isinstance(suggestions, list)
