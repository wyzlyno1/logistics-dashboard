"""app.py — 主入口 + 首页"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.data_loader import load_traffic_volume, load_lpi_index, get_freight_summary


def render_overview():
    """概览页"""
    st.markdown("## 📊 中国物流数据概览")

    with st.spinner("正在获取最新数据..."):
        df = load_traffic_volume()
        lpi_df = load_lpi_index()
        summary = get_freight_summary(df)

    if not summary:
        st.error("数据加载失败，请稍后重试")
        return

    # 关键指标卡片
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        val = summary.get('latest_freight')
        st.metric(
            f"📦 货运量 ({summary['latest_time']})",
            f"{val:.1f} 亿吨" if val else "—",
            delta=f"{summary.get('latest_freight_yoy', 0):.1f}%" if summary.get('latest_freight_yoy') else None,
        )

    with col2:
        lpi_latest = lpi_df.iloc[-1] if not lpi_df.empty else None
        if lpi_latest is not None:
            lpi_val = lpi_latest['最新值']
            lpi_delta = lpi_latest['涨跌幅']
            status = "🟢 扩张" if lpi_val > 50 else "🔴 收缩" if lpi_val < 50 else "⚪ 持平"
            st.metric(
                f"📈 物流景气指数 ({lpi_latest['日期'].strftime('%Y-%m')})",
                f"{lpi_val:.1f}%",
                delta=f"{lpi_delta:.1f}%" if pd.notna(lpi_delta) else None,
            )
            st.caption(status)
        else:
            st.metric("📈 物流景气指数", "—")

    with col3:
        port_val = summary.get('latest_port')
        st.metric(
            f"🚢 港口吞吐量 ({summary['latest_time']})",
            f"{port_val:.1f} 亿吨" if port_val else "—",
        )

    with col4:
        # 货运量同比增速
        yoy = summary.get('latest_freight_yoy')
        if yoy is not None:
            direction = "📈" if yoy > 0 else "📉" if yoy < 0 else "➡️"
            st.metric("货运量同比", f"{yoy:.1f}%", delta=direction)
        else:
            st.metric("货运量同比", "—")

    st.divider()

    # 趋势图
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 货运量趋势（近12个月）")
        recent = summary.get('recent_12_months')
        if recent is not None and not recent.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=recent['统计时间'].astype(str),
                y=recent['货运量'],
                marker_color='#2563eb',
                text=recent['货运量'].round(1),
                textposition='outside',
            ))
            fig.update_layout(height=350, margin=dict(t=10, b=10), xaxis_title="",
                              yaxis_title="亿吨")
            st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("#### 物流景气指数")
        if not lpi_df.empty:
            recent_lpi = lpi_df.tail(24)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=recent_lpi['日期'], y=recent_lpi['最新值'],
                mode='lines+markers', name='LPI',
                line=dict(color='#2563eb', width=2),
            ))
            fig.add_hline(y=50, line_dash="dash", line_color="red",
                          annotation_text="荣枯线 50")
            fig.update_layout(height=350, margin=dict(t=10, b=10),
                              xaxis_title="", yaxis_title="指数值 (%)")
            st.plotly_chart(fig, use_container_width=True)


def main():
    st.set_page_config(
        page_title="中国物流数据分析仪表板",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.sidebar.title("📊 物流数据仪表板")
    st.sidebar.caption("数据来源：国家统计局、中国物流与采购联合会")
    st.sidebar.caption("Powered by AkShare")
    st.sidebar.divider()

    # 导航
    pages = {
        "概览": "overview",
        "货运量趋势": "freight_trend",
        "运输结构": "modal_split",
        "港口分析": "port_analysis",
        "物流景气指数": "lpi_analysis",
    }

    if "current_page" not in st.session_state:
        st.session_state.current_page = "overview"

    for label, page_id in pages.items():
        if st.sidebar.button(label, key=f"nav_{page_id}", use_container_width=True):
            st.session_state.current_page = page_id

    st.sidebar.divider()
    st.sidebar.caption("© 2026 湫 · 物流工程")

    # 页面路由
    current = st.session_state.current_page

    if current == "overview":
        render_overview()
    elif current == "freight_trend":
        from src.pages.freight_trend import render_freight_trend
        render_freight_trend()
    elif current == "modal_split":
        from src.pages.modal_split import render_modal_split
        render_modal_split()
    elif current == "port_analysis":
        from src.pages.port_analysis import render_port_analysis
        render_port_analysis()
    elif current == "lpi_analysis":
        from src.pages.lpi_analysis import render_lpi_analysis
        render_lpi_analysis()


if __name__ == "__main__":
    main()
