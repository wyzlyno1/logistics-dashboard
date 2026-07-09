# CLAUDE.md — 中国物流数据分析仪表板

## 项目概述

基于 AkShare 获取中国物流宏观公开数据，用 Streamlit + Plotly 构建的交互式分析仪表板。

## 环境

- Python: D:/anconda/python.exe
- 运行: `streamlit run app.py`

## 架构

- `app.py` — 主入口 + 概览页 + 侧边栏路由
- `src/data_loader.py` — 数据获取 + `@st.cache_data` 缓存
- `src/pages/*.py` — 4个分析页面

## 数据源

- AkShare `macro_china_society_traffic_volume()` — 全社会客货运输量
- AkShare `macro_china_lpi_index()` — 物流景气指数

## 验证

`streamlit run app.py` 启动后检查所有页面正常渲染、图表显示正确。
