"""货运量趋势分析页"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.data_loader import load_traffic_volume, get_freight_summary


def render_freight_trend():
    st.markdown("## 📦 货运量趋势分析")

    with st.spinner("加载数据..."):
        df = load_traffic_volume()
        summary = get_freight_summary(df)
        total = summary.get('total_df')

    if total is None or total.empty:
        st.error("数据加载失败")
        return

    # 时间范围选择
    col1, col2 = st.columns([2, 1])
    with col2:
        years = sorted(total['统计时间_dt'].dt.year.unique())
        range_option = st.selectbox(
            "时间范围",
            ["近5年", "近10年", "近20年", "全部"],
            index=1,
            key="ft_range",
        )

    range_map = {"近5年": 5, "近10年": 10, "近20年": 20, "全部": 100}
    cutoff_year = years[-1] - range_map[range_option]
    filtered = total[total['统计时间_dt'].dt.year >= cutoff_year]

    # 找到同比增速列名
    yoy_col = None
    for col in filtered.columns:
        if '货运量' in col and '同比' in col:
            yoy_col = col
            break

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 月度货运量")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=filtered['统计时间'].astype(str),
            y=filtered['货运量'],
            marker_color='#2563eb',
            name='货运量（亿吨）',
        ))
        fig.update_layout(height=400, xaxis_title="", yaxis_title="亿吨",
                          hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if yoy_col:
            st.markdown("#### 货运量同比增长率")
            colors = ['#ef4444' if v < 0 else '#10b981' for v in filtered[yoy_col]]
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=filtered['统计时间'].astype(str),
                y=filtered[yoy_col],
                marker_color=colors,
                name='同比增长 (%)',
            ))
            fig.add_hline(y=0, line_color="gray", line_width=0.5)
            fig.update_layout(height=400, xaxis_title="", yaxis_title="%",
                              hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)

    # 年度汇总
    st.markdown("#### 年度货运量汇总")
    yearly = filtered.groupby(filtered['统计时间_dt'].dt.year).agg(
        年货运量=('货运量', 'sum'),
        平均月度货运量=('货运量', 'mean'),
    ).reset_index()
    yearly.columns = ['年份', '年货运量（亿吨·月累计）', '平均月度货运量（亿吨）']

    # 年度柱状图
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=yearly['年份'].astype(str),
        y=yearly['平均月度货运量（亿吨）'],
        marker_color='#2563eb',
        text=yearly['平均月度货运量（亿吨）'].round(1),
        textposition='outside',
    ))
    fig.update_layout(height=350, xaxis_title="", yaxis_title="亿吨",
                      title="年均货运量趋势")
    st.plotly_chart(fig, use_container_width=True)

    # 数据表
    with st.expander("📋 查看原始数据", expanded=False):
        st.dataframe(filtered[['统计时间', '货运量', yoy_col] if yoy_col else ['统计时间', '货运量']],
                     use_container_width=True, hide_index=True)
