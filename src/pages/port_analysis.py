"""港口吞吐量分析页"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.data_loader import load_traffic_volume, get_freight_summary


def render_port_analysis():
    st.markdown("## 🚢 港口吞吐量分析")

    with st.spinner("加载数据..."):
        df = load_traffic_volume()
        summary = get_freight_summary(df)
        total = summary.get('total_df')

    if total is None or total.empty:
        st.error("数据加载失败")
        return

    # 找到港口相关列
    port_col = None
    port_yoy_col = None
    foreign_col = None
    foreign_yoy_col = None

    for col in total.columns:
        if '港口' in col and '吞吐量' in col and '同比' not in col:
            port_col = col
        if '港口' in col and '同比' in col:
            port_yoy_col = col
        if '外贸' in col and '同比' not in col:
            foreign_col = col
        if '外贸' in col and '同比' in col:
            foreign_yoy_col = col

    # 只保留有港口数据的行
    if port_col:
        port_data = total.dropna(subset=[port_col]).copy()
    else:
        st.error("未找到港口吞吐量数据列")
        return

    # 关键指标
    latest = port_data.iloc[-1]
    cols = st.columns(4)
    with cols[0]:
        st.metric(f"港口吞吐量 ({latest['统计时间']})",
                  f"{latest[port_col]:.1f} 亿吨" if port_col else "—")
    with cols[1]:
        if port_yoy_col and pd.notna(latest.get(port_yoy_col)):
            st.metric("同比增速", f"{latest[port_yoy_col]:.1f}%")
        else:
            st.metric("同比增速", "—")
    with cols[2]:
        if foreign_col and pd.notna(latest.get(foreign_col)):
            st.metric("外贸吞吐量", f"{latest[foreign_col]:.1f} 亿吨")
        else:
            st.metric("外贸吞吐量", "—")
    with cols[3]:
        if foreign_yoy_col and pd.notna(latest.get(foreign_yoy_col)):
            st.metric("外贸同比", f"{latest[foreign_yoy_col]:.1f}%")
        else:
            st.metric("外贸同比", "—")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 港口货物吞吐量趋势")
        # 时间范围过滤
        port_data = port_data.sort_values('统计时间_dt')

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=port_data['统计时间'].astype(str), y=port_data[port_col],
            mode='lines+markers', name='港口吞吐量',
            line=dict(color='#2563eb', width=2),
        ))
        fig.update_layout(height=400, xaxis_title="", yaxis_title="亿吨",
                          hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if port_yoy_col:
            st.markdown("#### 港口吞吐量同比增速")
            colors = ['#ef4444' if v < 0 else '#10b981' for v in port_data[port_yoy_col].fillna(0)]
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=port_data['统计时间'].astype(str),
                y=port_data[port_yoy_col],
                marker_color=colors,
                name='同比 (%)',
            ))
            fig.add_hline(y=0, line_color="gray", line_width=0.5)
            fig.update_layout(height=400, xaxis_title="", yaxis_title="%")
            st.plotly_chart(fig, use_container_width=True)

    # 外贸 vs 总量对比
    if foreign_col:
        st.markdown("#### 外贸货物吞吐量 vs 总吞吐量")
        # 只选同时有外贸和总量的行
        comp_data = port_data.dropna(subset=[port_col, foreign_col])
        if not comp_data.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=comp_data['统计时间'].astype(str), y=comp_data[port_col],
                mode='lines', name='总吞吐量', line=dict(color='#2563eb', width=2),
            ))
            fig.add_trace(go.Scatter(
                x=comp_data['统计时间'].astype(str), y=comp_data[foreign_col],
                mode='lines', name='外贸吞吐量', line=dict(color='#10b981', width=2),
            ))
            fig.update_layout(height=400, xaxis_title="", yaxis_title="亿吨",
                              hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)

            # 外贸占比
            comp_data['外贸占比'] = (comp_data[foreign_col] / comp_data[port_col] * 100)
            recent = comp_data.tail(24)
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=recent['统计时间'].astype(str), y=recent['外贸占比'],
                mode='lines+markers', name='外贸占比',
                line=dict(color='#f59e0b', width=2),
            ))
            fig2.update_layout(height=350, xaxis_title="", yaxis_title="%",
                               title="近24个月外贸吞吐量占比 (%)",
                               hovermode="x unified")
            st.plotly_chart(fig2, use_container_width=True)
