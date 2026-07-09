# 📊 中国物流数据分析仪表板

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.37-FF4B4B)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.22-3F4F75)](https://plotly.com/)
[![AkShare](https://img.shields.io/badge/AkShare-1.18-green)](https://akshare.akfamily.xyz/)

基于国家统计局和中国物流与采购联合会的公开数据，构建的**中国物流宏观数据交互式分析仪表板**。自动获取最新数据，覆盖货运量、运输结构、港口吞吐量、物流景气指数五大分析维度。

## 🚀 在线体验

> 🌐 **在线体验**：https://logistics-dashboard-9fkcaqmv2hsyacwgz4mtnh.streamlit.app

本地运行：
```bash
pip install -r requirements.txt
streamlit run app.py
```

首次运行会自动从 AkShare 下载数据（约需 15 秒），之后使用缓存秒开。

## 📊 功能模块

| 页面 | 数据 | 图表类型 |
|------|------|----------|
| 📊 概览 | 货运量、LPI、港口吞吐量关键指标 | 指标卡片 + 趋势迷你图 |
| 📦 货运量趋势 | 全社会货运量（月度/年度） | 柱状图 + 同比增长率 |
| 🚛 运输结构 | 铁路/公路/水运/民航占比 | 饼图 + 堆叠面积图 + 趋势线 |
| 🚢 港口分析 | 沿海港口吞吐量、外贸吞吐量 | 趋势线 + 同比柱状图 + 外贸占比 |
| 📈 物流景气指数 | LPI 时间序列（2013至今） | 折线图 + 扩张/收缩统计 |

## 📁 项目结构

```
物流数据分析仪表板/
├── app.py                    # 主入口（概览页 + 侧边栏路由）
├── requirements.txt
└── src/
    ├── data_loader.py        # AkShare 数据获取 + Streamlit 缓存
    └── pages/
        ├── freight_trend.py  # 货运量趋势分析
        ├── modal_split.py    # 运输方式结构分析
        ├── port_analysis.py  # 港口吞吐量分析
        └── lpi_analysis.py   # 物流景气指数分析
```

## 🛠 技术栈

| 层 | 技术 | 用途 |
|----|------|------|
| 数据获取 | **AkShare** | 免费获取国家统计局、CFLP 公开数据 |
| Web框架 | **Streamlit** | 零前端代码构建仪表板 |
| 可视化 | **Plotly** | 交互式图表（饼图/柱状图/折线图/面积图） |
| 数据处理 | **Pandas + NumPy** | 数据清洗、聚合、统计分析 |

## 📈 数据来源

- **全社会客货运输量**：国家统计局，1952年至今
- **物流景气指数 (LPI)**：中国物流与采购联合会，2013年至今

数据通过 AkShare 库自动获取，无需手动下载、无需 API Key。

## 👤 作者

**湫** · 营口理工学院 · 物流工程专业
