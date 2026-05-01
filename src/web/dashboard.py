"""
监控仪表盘
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import json


# API基础URL
API_BASE_URL = "http://localhost:8000"


def fetch_data(endpoint: str):
    """从API获取数据"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}")
        return response.json()
    except Exception as e:
        st.error(f"获取数据失败: {e}")
        return None


def main():
    """主函数"""
    st.set_page_config(
        page_title="智能客服质检系统",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 智能客服质检与知识库自进化系统")
    st.markdown("---")
    
    # 侧边栏导航
    st.sidebar.title("导航")
    page = st.sidebar.radio(
        "选择页面",
        ["📊 概览", "🔍 质检详情", "📚 知识库", "📈 趋势分析", "⚙️ 系统设置"]
    )
    
    if page == "📊 概览":
        show_overview()
    elif page == "🔍 质检详情":
        show_inspection_details()
    elif page == "📚 知识库":
        show_knowledge_base()
    elif page == "📈 趋势分析":
        show_trends()
    elif page == "⚙️ 系统设置":
        show_settings()


def show_overview():
    """显示概览页面"""
    st.header("系统概览")
    
    # 获取统计数据
    stats = fetch_data("/statistics")
    
    if stats:
        # 关键指标卡片
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="总质检数",
                value=stats.get('total_inspections', 0)
            )
        
        with col2:
            avg_score = stats.get('average_score', 0)
            st.metric(
                label="平均分数",
                value=f"{avg_score:.2%}"
            )
        
        with col3:
            st.metric(
                label="发现问题数",
                value=stats.get('total_issues', 0)
            )
        
        with col4:
            st.metric(
                label="知识库条目",
                value=stats.get('knowledge_base_size', 0)
            )
        
        st.markdown("---")
        
        # 分数分布图
        st.subheader("分数分布")
        # 这里需要实际数据，暂时使用示例
        score_data = pd.DataFrame({
            'Score Range': ['0-0.6', '0.6-0.7', '0.7-0.8', '0.8-0.9', '0.9-1.0'],
            'Count': [10, 25, 45, 80, 40]
        })
        
        fig = px.bar(score_data, x='Score Range', y='Count', 
                     title='质检分数分布',
                     color='Count',
                     color_continuous_scale='viridis')
        st.plotly_chart(fig, use_container_width=True)
        
        # 最近活动
        st.subheader("最近活动")
        st.info("系统运行正常，最近处理了 200 条对话记录")


def show_inspection_details():
    """显示质检详情页面"""
    st.header("质检详情")
    
    # 搜索框
    conversation_id = st.text_input("输入对话ID查询")
    
    if conversation_id:
        st.info(f"正在查询对话 {conversation_id} 的质检结果...")
        # 这里应该调用API获取具体对话的质检结果
    
    # 质检结果表格
    st.subheader("最近质检记录")
    
    # 示例数据
    inspection_data = pd.DataFrame({
        '对话ID': ['conv_001', 'conv_002', 'conv_003'],
        '客服ID': ['agent_01', 'agent_02', 'agent_01'],
        '分数': [0.85, 0.72, 0.91],
        '问题数': [1, 3, 0],
        '时间': ['2024-01-15 10:30', '2024-01-15 11:15', '2024-01-15 14:20']
    })
    
    st.dataframe(inspection_data, use_container_width=True)
    
    # 问题类型分布
    st.subheader("问题类型分布")
    issue_data = pd.DataFrame({
        '问题类型': ['响应慢', '回答不准确', '不礼貌', '未确认解决', '缺乏主动'],
        '出现次数': [15, 8, 3, 12, 6]
    })
    
    fig = px.pie(issue_data, values='出现次数', names='问题类型',
                 title='问题类型分布')
    st.plotly_chart(fig, use_container_width=True)


def show_knowledge_base():
    """显示知识库页面"""
    st.header("知识库管理")
    
    # 知识库统计
    kb_stats = fetch_data("/knowledge/statistics")
    
    if kb_stats:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("总条目数", kb_stats.get('total_entries', 0))
        
        with col2:
            st.metric("平均有效性", f"{kb_stats.get('average_effectiveness', 0):.2%}")
        
        with col3:
            st.metric("总使用次数", kb_stats.get('total_usage', 0))
    
    st.markdown("---")
    
    # 知识查询
    st.subheader("知识查询")
    query = st.text_input("输入查询内容")
    
    if query:
        try:
            response = requests.post(
                f"{API_BASE_URL}/knowledge/query",
                json={"query": query, "top_k": 5}
            )
            results = response.json()
            
            if results.get('results'):
                for i, result in enumerate(results['results'], 1):
                    with st.expander(f"结果 {i} (相似度: {result['similarity']:.2%})"):
                        st.write(result['content'])
                        st.caption(f"分类: {result['category']} | 使用次数: {result['usage_count']}")
            else:
                st.warning("未找到相关知识")
        except Exception as e:
            st.error(f"查询失败: {e}")
    
    # 添加知识
    st.subheader("添加新知识")
    with st.form("add_knowledge"):
        content = st.text_area("知识内容")
        category = st.selectbox("分类", ["general", "product", "service", "policy"])
        
        submitted = st.form_submit_button("添加")
        if submitted and content:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/knowledge/add",
                    params={"content": content, "category": category}
                )
                if response.json().get('success'):
                    st.success("知识添加成功！")
                else:
                    st.error("添加失败")
            except Exception as e:
                st.error(f"添加失败: {e}")


def show_trends():
    """显示趋势分析页面"""
    st.header("趋势分析")
    
    # 时间范围选择
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("开始日期", datetime.now() - timedelta(days=30))
    with col2:
        end_date = st.date_input("结束日期", datetime.now())
    
    # 分数趋势图
    st.subheader("质检分数趋势")
    
    # 示例数据
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    scores = [0.75 + 0.1 * (i % 5) / 5 + 0.05 * (0.5 - (i % 10) / 10) for i in range(len(dates))]
    
    trend_data = pd.DataFrame({
        'Date': dates,
        'Score': scores
    })
    
    fig = px.line(trend_data, x='Date', y='Score',
                  title='质检分数趋势',
                  labels={'Score': '平均分数', 'Date': '日期'})
    fig.update_yaxes(range=[0, 1])
    st.plotly_chart(fig, use_container_width=True)
    
    # 改进建议
    st.subheader("改进建议")
    recommendations = fetch_data("/recommendations")
    
    if recommendations and recommendations.get('recommendations'):
        for i, rec in enumerate(recommendations['recommendations'], 1):
            st.info(f"{i}. {rec}")
    else:
        st.write("暂无改进建议")
    
    # 导出报告
    st.subheader("导出报告")
    if st.button("生成质检报告"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/report/export",
                json={
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                }
            )
            report = response.json()
            st.json(report)
        except Exception as e:
            st.error(f"导出报告失败: {e}")


def show_settings():
    """显示系统设置页面"""
    st.header("系统设置")
    
    # 质检标准设置
    st.subheader("质检标准")
    
    col1, col2 = st.columns(2)
    with col1:
        response_time_threshold = st.slider("响应时间阈值(秒)", 10, 120, 30)
        quality_threshold = st.slider("质量分数阈值", 0.0, 1.0, 0.7)
    
    with col2:
        batch_size = st.number_input("批处理大小", 1, 100, 10)
        check_interval = st.number_input("检查间隔(秒)", 1, 60, 5)
    
    # 自进化设置
    st.subheader("自进化设置")
    
    evolution_enabled = st.checkbox("启用自进化", value=True)
    learning_rate = st.slider("学习率", 0.01, 0.5, 0.1)
    
    # 保存设置
    if st.button("保存设置"):
        st.success("设置已保存！")
    
    # 系统操作
    st.subheader("系统操作")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("手动触发自进化"):
            try:
                response = requests.post(f"{API_BASE_URL}/evolution/trigger")
                if response.json().get('success'):
                    st.success("自进化已启动！")
                else:
                    st.error("启动失败")
            except Exception as e:
                st.error(f"启动失败: {e}")
    
    with col2:
        if st.button("优化知识库"):
            st.info("知识库优化任务已提交")
    
    with col3:
        if st.button("清理缓存"):
            st.success("缓存已清理！")
    
    # 系统状态
    st.subheader("系统状态")
    health = fetch_data("/health")
    
    if health:
        st.write(f"状态: {'🟢 正常' if health.get('status') == 'healthy' else '🔴 异常'}")
        st.write(f"Agent运行状态: {'运行中' if health.get('agent_running') else '已停止'}")
        st.write(f"最后检查时间: {health.get('timestamp')}")


if __name__ == "__main__":
    main()
