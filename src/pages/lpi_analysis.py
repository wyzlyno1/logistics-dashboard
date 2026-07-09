"""物流景气指数 (LPI) 分析页"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from src.data_loader import load_lpi_index


def render_lpi_analysis():
    st.markdown("## 📈 物流景气指数 (LPI) 分析")
    st.caption("物流景气指数 (Logistics Prosperity Index) 是衡量物流行业活跃度的核心指标。"
               "50 为荣枯线——高于 50 表示行业扩张，低于 50 表示收缩。")

    with st.spinner("加载数据..."):
        lpi_df = load_lpi_index()

    if lpi_df.empty:
        st.error("数据加载失败")
        return

    # 最新指标
    latest = lpi_df.iloc[-1]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        status = "🟢 扩张" if latest['最新值'] > 50 else "🔴 收缩"
        st.metric(
            f"当前 LPI ({latest['日期'].strftime('%Y-%m')})",
            f"{latest['最新值']:.1f}%",
            delta=f"{latest['涨跌幅']:.1f}%" if pd.notna(latest['涨跌幅']) else None,
        )
        st.caption(status)
    with col2:
        st.metric("近3月涨跌幅", f"{latest['近3月涨跌幅']:.1f}%" if pd.notna(latest.get('近3月涨跌幅')) else "—")
    with col3:
        st.metric("近6月涨跌幅", f"{latest['近6月涨跌幅']:.1f}%" if pd.notna(latest.get('近6月涨跌幅')) else "—")
    with col4:
        st.metric("近1年涨跌幅", f"{latest['近1年涨跌幅']:.1f}%" if pd.notna(latest.get('近1年涨跌幅')) else "—")

    st.divider()

    # LPI 走势图
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 物流景气指数走势")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=lpi_df['日期'], y=lpi_df['最新值'],
            mode='lines+markers', name='LPI',
            line=dict(color='#2563eb', width=1.5),
            marker=dict(size=4),
        ))
        fig.add_hline(y=50, line_dash="dash", line_color="red", line_width=1,
                      annotation_text="荣枯线 50")
        # 着色区域
        fig.add_hrect(y0=50, y1=lpi_df['最新值'].max() + 2,
                      fillcolor="green", opacity=0.05,
                      annotation_text="扩张区间")
        fig.add_hrect(y0=lpi_df['最新值'].min() - 2, y1=50,
                      fillcolor="red", opacity=0.05,
                      annotation_text="收缩区间")
        fig.update_layout(height=450, xaxis_title="", yaxis_title="指数值 (%)",
                          hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("#### 扩张/收缩月数统计")
        expansion = (lpi_df['最新值'] > 50).sum()
        contraction = (lpi_df['最新值'] < 50).sum()
        neutral = (lpi_df['最新值'] == 50).sum()

        fig = go.Figure(data=[go.Pie(
            labels=['扩张 (>50)', '收缩 (<50)', '持平 (=50)'],
            values=[expansion, contraction, neutral],
            hole=0.5,
            marker=dict(colors=['#10b981', '#ef4444', '#94a3b8']),
            textinfo='label+percent+value',
        )])
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

        # 统计文字
        total_months = len(lpi_df)
        st.markdown(f"""
        | 指标 | 数值 |
        |------|------|
        | 数据起止 | {lpi_df['日期'].iloc[0].strftime('%Y-%m')} ~ {lpi_df['日期'].iloc[-1].strftime('%Y-%m')} |
        | 总月数 | {total_months} |
        | 扩张月数 | {expansion} ({expansion/total_months*100:.1f}%) |
        | 收缩月数 | {contraction} ({contraction/total_months*100:.1f}%) |
        | 最高值 | {lpi_df['最新值'].max():.1f} ({lpi_df.loc[lpi_df['最新值'].idxmax(), '日期'].strftime('%Y-%m')}) |
        | 最低值 | {lpi_df['最新值'].min():.1f} ({lpi_df.loc[lpi_df['最新值'].idxmin(), '日期'].strftime('%Y-%m')}) |
        """)

    # 涨跌幅分析
    st.markdown("#### 月度涨跌幅")
    recent = lpi_df.tail(36).copy()
    colors = ['#ef4444' if v < 0 else '#10b981' for v in recent['涨跌幅'].fillna(0)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=recent['日期'], y=recent['涨跌幅'],
        marker_color=colors,
        name='环比涨跌幅 (%)',
    ))
    fig.add_hline(y=0, line_color="gray", line_width=0.5)
    fig.update_layout(height=350, xaxis_title="", yaxis_title="%",
                      title="近36个月 LPI 环比涨跌幅")
    st.plotly_chart(fig, use_container_width=True)

    # 年度平均
    st.markdown("#### 年度 LPI 均值")
    lpi_df['年份'] = lpi_df['日期'].dt.year
    yearly = lpi_df.groupby('年份')['最新值'].agg(['mean', 'min', 'max', 'std']).reset_index()
    yearly.columns = ['年份', '均值', '最小值', '最大值', '标准差']

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=yearly['年份'].astype(str), y=yearly['均值'],
        marker_color='#2563eb',
        text=yearly['均值'].round(1),
        textposition='outside',
        name='年度均值',
    ))
    fig.add_hline(y=50, line_dash="dash", line_color="red", line_width=1)
    fig.update_layout(height=350, xaxis_title="", yaxis_title="指数值 (%)")
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 原始数据", expanded=False):
        st.dataframe(lpi_df[['日期', '最新值', '涨跌幅']], use_container_width=True, hide_index=True)
