"""运输方式结构分析页"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from src.data_loader import load_traffic_volume, get_transport_modes


def render_modal_split():
    st.markdown("## 🚛 运输方式结构分析")

    with st.spinner("加载数据..."):
        df = load_traffic_volume()
        mode_df = get_transport_modes(df)

    if mode_df.empty:
        st.error("未找到运输方式数据")
        return

    # 最新一个月
    latest_time = mode_df['统计时间'].iloc[-1]
    latest_data = mode_df[mode_df['统计时间'] == latest_time]
    latest_data = latest_data.dropna(subset=['货运量'])

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"#### 运输方式占比 ({latest_time})")
        if not latest_data.empty:
            fig = go.Figure(data=[go.Pie(
                labels=latest_data['统计对象'],
                values=latest_data['货运量'],
                hole=0.4,
                marker=dict(colors=['#2563eb', '#ef4444', '#10b981', '#f59e0b']),
                textinfo='label+percent',
            )])
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

        # 数值表
        for _, row in latest_data.iterrows():
            pct = (row['货运量'] / latest_data['货运量'].sum() * 100)
            st.metric(row['统计对象'], f"{row['货运量']:.1f} 亿吨", delta=f"{pct:.1f}%")

    with col2:
        st.markdown("#### 各运输方式货运量对比")
        # 按年度聚合
        mode_df['年份'] = mode_df['统计时间_dt'].dt.year
        yearly_mode = mode_df.groupby(['年份', '统计对象'])['货运量'].sum().reset_index()

        pivot = yearly_mode.pivot(index='年份', columns='统计对象', values='货运量').fillna(0)

        fig = go.Figure()
        colors_map = {'铁路': '#2563eb', '公路': '#ef4444', '水运': '#10b981', '民航': '#f59e0b'}
        for mode_name in ['公路', '水运', '铁路', '民航']:
            if mode_name in pivot.columns:
                fig.add_trace(go.Scatter(
                    x=pivot.index.astype(str), y=pivot[mode_name],
                    mode='lines+markers', name=mode_name,
                    line=dict(color=colors_map.get(mode_name, '#94a3b8'), width=2),
                ))

        fig.update_layout(height=400, xaxis_title="", yaxis_title="货运量（亿吨）",
                          hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

    # 占比堆叠图
    st.markdown("#### 运输结构演变（占比堆叠）")
    pct_pivot = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig = go.Figure()
    for mode_name in ['公路', '水运', '铁路', '民航']:
        if mode_name in pct_pivot.columns:
            fig.add_trace(go.Scatter(
                x=pct_pivot.index.astype(str), y=pct_pivot[mode_name],
                mode='lines', name=mode_name, stackgroup='one',
                line=dict(width=0.5),
                fillcolor=colors_map.get(mode_name, '#94a3b8'),
                hovertemplate='%{y:.1f}%',
            ))
    fig.update_layout(height=400, xaxis_title="", yaxis_title="占比 (%)",
                      hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    # 长期趋势对比
    st.markdown("#### 公路 vs 铁路 货运量趋势")
    col_a, col_b = st.columns(2)
    with col_a:
        if '公路' in pivot.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=pivot.index.astype(str), y=pivot['公路'],
                                 marker_color='#ef4444', name='公路'))
            fig.update_layout(height=300, title="公路货运量", xaxis_title="", yaxis_title="亿吨")
            st.plotly_chart(fig, use_container_width=True)

    with col_b:
        if '铁路' in pivot.columns:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=pivot.index.astype(str), y=pivot['铁路'],
                                 marker_color='#2563eb', name='铁路'))
            fig.update_layout(height=300, title="铁路货运量", xaxis_title="", yaxis_title="亿吨")
            st.plotly_chart(fig, use_container_width=True)
