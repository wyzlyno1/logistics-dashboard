"""
数据获取模块 — 通过 AkShare 获取中国物流宏观数据，缓存处理。

数据来源：
1. 国家统计局 — 全社会客货运输量 (1952年至今)
2. 中国物流与采购联合会 — 物流景气指数 LPI (2013年至今)

使用 @st.cache_data 缓存，避免每次刷新重新请求。
"""
import pandas as pd
import streamlit as st


@st.cache_data(ttl=3600)
def load_traffic_volume() -> pd.DataFrame:
    """
    加载全社会客货运输量数据。
    返回 DataFrame 包含：统计时间、统计对象、货运量、货运量同比增长、
    货物周转量、客运量、港口吞吐量（含外贸）等。

    统计对象包括：民航/公路/铁路/水运/合计 等。
    """
    import akshare as ak
    df = ak.macro_china_society_traffic_volume()

    # 列名映射（AkShare 返回中文列名）
    # 已经包含中文列名，直接使用
    return df


@st.cache_data(ttl=3600)
def load_lpi_index() -> pd.DataFrame:
    """
    加载物流景气指数 (LPI) 数据。
    返回 DataFrame 包含：日期、最新值、涨跌幅、近3/6/12/24/36月涨跌幅。

    50 为荣枯线，>50 表示物流行业扩张，<50 表示收缩。
    """
    import akshare as ak
    df = ak.macro_china_lpi_index()

    # 日期列转为 datetime
    df['日期'] = pd.to_datetime(df['日期'])
    df = df.sort_values('日期').reset_index(drop=True)

    return df


def get_freight_summary(df: pd.DataFrame) -> dict:
    """
    从货运数据中提取关键指标用于概览页。
    返回：最新月货运量、同比增速、港口吞吐量等。
    """
    # 筛选"合计"行
    total = df[df['统计对象'] == '合计'].copy()
    total['统计时间_dt'] = pd.to_datetime(
        total['统计时间'].astype(str).str.replace('.', '-') + '-01',
        errors='coerce'
    )
    total = total.dropna(subset=['统计时间_dt']).sort_values('统计时间_dt')

    if total.empty:
        return {}

    latest = total.iloc[-1]

    # 处理同比增速列名可能有空格
    freight_yoy_col = None
    for col in total.columns:
        if '货运量' in col and '同比' in col:
            freight_yoy_col = col
            break

    port_col = None
    for col in total.columns:
        if '港口' in col and '吞吐量' in col and '同比' not in col:
            port_col = col
            break

    port_yoy_col = None
    for col in total.columns:
        if '港口' in col and '同比' in col:
            port_yoy_col = col
            break

    # 最近12个月的数据
    recent_12 = total.tail(12)

    return {
        'latest_freight': latest['货运量'] if '货运量' in latest.index else None,
        'latest_freight_yoy': latest[freight_yoy_col] if freight_yoy_col else None,
        'latest_port': latest[port_col] if port_col else None,
        'latest_port_yoy': latest[port_yoy_col] if port_yoy_col else None,
        'recent_12_months': recent_12,
        'latest_time': latest['统计时间'],
        'total_df': total,
    }


def get_transport_modes(df: pd.DataFrame) -> pd.DataFrame:
    """
    提取各运输方式（铁路/公路/水运/民航）的货运数据。
    """
    modes = ['铁路', '公路', '水运', '民航']
    mode_df = df[df['统计对象'].isin(modes)].copy()
    # 过滤掉 NaN 货运量
    mode_df = mode_df.dropna(subset=['货运量'])
    mode_df['统计时间_dt'] = pd.to_datetime(
        mode_df['统计时间'].astype(str).str.replace('.', '-') + '-01',
        errors='coerce'
    )
    return mode_df


def get_port_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    提取港口吞吐量相关数据。
    """
    total = df[df['统计对象'] == '合计'].copy()
    total['统计时间_dt'] = pd.to_datetime(
        total['统计时间'].astype(str).str.replace('.', '-') + '-01',
        errors='coerce'
    )
    total = total.dropna(subset=['统计时间_dt', '货运量']).sort_values('统计时间_dt')

    # 找到港口相关列
    port_col = None
    for col in total.columns:
        if '港口' in col and '吞吐量' in col and '同比' not in col:
            port_col = col
            break

    foreign_col = None
    for col in total.columns:
        if '外贸' in col and '同比' not in col:
            foreign_col = col
            break

    result_cols = ['统计时间', '统计时间_dt']
    if port_col:
        result_cols.append(port_col)
    if foreign_col:
        result_cols.append(foreign_col)

    return total[result_cols] if len(result_cols) > 2 else total
