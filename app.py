import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

# 配置页面
st.set_page_config(
    page_title="城市气温可视化看板",
    page_icon="🌡️",
    layout="wide"
)

# 定义城市和季节
CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安"]
SEASONS = {
    "春季": [3, 4, 5],
    "夏季": [6, 7, 8],
    "秋季": [9, 10, 11],
    "冬季": [12, 1, 2]
}

# 城市基础气温配置（基于真实气候数据的模拟）
CITY_BASE_TEMP = {
    "北京": {"avg_base": 12, "summer_peak": 28, "winter_low": -5, "variance": 8},
    "上海": {"avg_base": 16, "summer_peak": 32, "winter_low": 3, "variance": 7},
    "广州": {"avg_base": 22, "summer_peak": 34, "winter_low": 10, "variance": 6},
    "深圳": {"avg_base": 23, "summer_peak": 33, "winter_low": 12, "variance": 5},
    "杭州": {"avg_base": 17, "summer_peak": 31, "winter_low": 2, "variance": 7},
    "成都": {"avg_base": 16, "summer_peak": 28, "winter_low": 4, "variance": 6},
    "武汉": {"avg_base": 17, "summer_peak": 32, "winter_low": 0, "variance": 8},
    "西安": {"avg_base": 13, "summer_peak": 29, "winter_low": -3, "variance": 7}
}

# 生成虚拟气温数据函数
@st.cache_data
def generate_temperature_data():
    """生成多城市全年气温虚拟数据"""
    np.random.seed(42)  # 确保可复现
    
    all_data = []
    months = list(range(1, 13))
    
    for city in CITIES:
        config = CITY_BASE_TEMP[city]
        
        for month in months:
            # 计算月度平均气温（使用正弦函数模拟季节变化）
            # 7月为夏季峰值，1月为冬季低谷
            month_offset = (month - 7) * 30  # 转换为角度
            seasonal_factor = np.cos(np.radians(month_offset))
            
            # 平均气温
            avg_temp = config["avg_base"] + (config["summer_peak"] - config["avg_base"]) * (1 - seasonal_factor) / 2
            
            # 最高气温 = 平均 + 随机波动
            high_temp = avg_temp + np.random.uniform(3, 8) + np.random.normal(0, config["variance"]/4)
            
            # 最低气温 = 平均 - 随机波动
            low_temp = avg_temp - np.random.uniform(3, 8) + np.random.normal(0, config["variance"]/4)
            
            # 确保最高 >= 平均 >= 最低
            high_temp = max(high_temp, avg_temp + 1)
            low_temp = min(low_temp, avg_temp - 1)
            
            # 确定季节
            if month in SEASONS["春季"]:
                season = "春季"
            elif month in SEASONS["夏季"]:
                season = "夏季"
            elif month in SEASONS["秋季"]:
                season = "秋季"
            else:
                season = "冬季"
            
            all_data.append({
                "城市": city,
                "月份": month,
                "月份名称": f"{month}月",
                "季节": season,
                "平均气温": round(avg_temp, 1),
                "最高气温": round(high_temp, 1),
                "最低气温": round(low_temp, 1),
                "温差": round(high_temp - low_temp, 1)
            })
    
    return pd.DataFrame(all_data)

# 主应用
def main():
    # 标题
    st.title("🌡️ 城市气温可视化看板")
    st.markdown("---")
    
    # 生成数据
    df = generate_temperature_data()
    
    # 侧边栏
    st.sidebar.header("📊 筛选条件")
    
    # 城市选择
    selected_cities = st.sidebar.multiselect(
        "选择城市",
        options=CITIES,
        default=CITIES[:3]  # 默认选择前3个城市
    )
    
    # 季节筛选
    selected_seasons = st.sidebar.multiselect(
        "选择季节",
        options=list(SEASONS.keys()),
        default=list(SEASONS.keys())  # 默认选择所有季节
    )
    
    # 温度范围筛选
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔍 温度范围")
    
    # 温度筛选依据选项
    temp_filter_type = st.sidebar.radio(
        "筛选依据",
        options=["平均气温", "所有温度列", "最高气温", "最低气温"],
        index=0,
        help="选择温度筛选的依据列"
    )
    
    # 根据筛选依据确定温度范围
    if temp_filter_type == "平均气温":
        temp_col = "平均气温"
        min_temp_val = df["平均气温"].min()
        max_temp_val = df["平均气温"].max()
    elif temp_filter_type == "最高气温":
        temp_col = "最高气温"
        min_temp_val = df["最高气温"].min()
        max_temp_val = df["最高气温"].max()
    elif temp_filter_type == "最低气温":
        temp_col = "最低气温"
        min_temp_val = df["最低气温"].min()
        max_temp_val = df["最低气温"].max()
    else:  # 所有温度列
        min_temp_val = df[["平均气温", "最高气温", "最低气温"]].min().min()
        max_temp_val = df[["平均气温", "最高气温", "最低气温"]].max().max()
    
    # 温度范围滑块
    temp_range = st.sidebar.slider(
        f"{temp_filter_type}范围 (°C)",
        min_value=int(min_temp_val),
        max_value=int(max_temp_val),
        value=(int(min_temp_val), int(max_temp_val))
    )
    
    # 应用筛选条件
    if temp_filter_type == "所有温度列":
        # 所有温度列都必须在范围内
        filtered_df = df[
            (df["城市"].isin(selected_cities)) &
            (df["季节"].isin(selected_seasons)) &
            (df["平均气温"].between(temp_range[0], temp_range[1])) &
            (df["最高气温"].between(temp_range[0], temp_range[1])) &
            (df["最低气温"].between(temp_range[0], temp_range[1]))
        ]
    else:
        # 基于单个温度列筛选
        filtered_df = df[
            (df["城市"].isin(selected_cities)) &
            (df["季节"].isin(selected_seasons)) &
            (df[temp_col].between(temp_range[0], temp_range[1]))
        ]
    
    # 检查是否有数据
    if filtered_df.empty:
        st.warning("⚠️ 没有符合筛选条件的数据，请调整筛选条件。")
        return
    
    # 统计指标
    st.header("📈 统计指标")
    
    # 计算统计数据
    avg_temp = filtered_df["平均气温"].mean()
    max_temp = filtered_df["最高气温"].max()
    min_temp = filtered_df["最低气温"].min()
    temp_range_total = max_temp - min_temp
    avg_temp_diff = filtered_df["温差"].mean()
    
    # 显示统计指标
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("平均气温", f"{avg_temp:.1f}°C", delta=f"基于{len(filtered_df)}条记录")
    
    with col2:
        st.metric("最高气温", f"{max_temp:.1f}°C")
    
    with col3:
        st.metric("最低气温", f"{min_temp:.1f}°C")
    
    with col4:
        st.metric("温度区间", f"{temp_range_total:.1f}°C")
    
    with col5:
        st.metric("平均温差", f"{avg_temp_diff:.1f}°C")
    
    st.markdown("---")
    
    # 图表部分
    st.header("📊 气温趋势分析")
    
    # 创建两列布局
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("月度气温趋势折线图")
        
        # 准备折线图数据
        line_df = filtered_df.groupby(["城市", "月份"]).agg({
            "平均气温": "mean",
            "最高气温": "mean",
            "最低气温": "mean"
        }).reset_index()
        
        # 绘制折线图
        fig_line = px.line(
            line_df,
            x="月份",
            y="平均气温",
            color="城市",
            markers=True,
            labels={"平均气温": "平均气温 (°C)", "月份": "月份"},
            title="各城市月度平均气温趋势"
        )
        
        # 添加最高和最低气温的区域
        for city in selected_cities:
            city_data = line_df[line_df["城市"] == city]
            fig_line.add_scatter(
                x=city_data["月份"],
                y=city_data["最高气温"],
                mode="lines",
                line=dict(dash="dot"),
                name=f"{city} 最高",
                showlegend=False
            )
            fig_line.add_scatter(
                x=city_data["月份"],
                y=city_data["最低气温"],
                mode="lines",
                line=dict(dash="dot"),
                name=f"{city} 最低",
                fill="tonexty",
                showlegend=False
            )
        
        fig_line.update_layout(xaxis=dict(tickmode="linear", tick0=1, dtick=1))
        st.plotly_chart(fig_line, use_container_width=True)
    
    with col_chart2:
        st.subheader("温度区间分布柱状图")
        
        # 定义温度区间
        temp_bins = [-10, 0, 10, 20, 30, 40]
        temp_labels = ["-10~0°C", "0~10°C", "10~20°C", "20~30°C", "30~40°C"]
        
        # 准备柱状图数据
        filtered_df["温度区间"] = pd.cut(
            filtered_df["平均气温"],
            bins=temp_bins,
            labels=temp_labels,
            right=False
        )
        
        bar_df = filtered_df.groupby(["城市", "温度区间"]).size().reset_index(name="记录数")
        
        # 绘制柱状图
        fig_bar = px.bar(
            bar_df,
            x="温度区间",
            y="记录数",
            color="城市",
            barmode="group",
            labels={"记录数": "月份数量", "温度区间": "温度区间"},
            title="各城市温度区间分布"
        )
        
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.markdown("---")
    
    # 数据表格
    st.header("📋 气温数据详情")
    
    # 准备显示的数据
    display_df = filtered_df[
        ["城市", "月份", "月份名称", "季节", "平均气温", "最高气温", "最低气温", "温差"]
    ].sort_values(by=["城市", "月份"])
    
    # 显示表格
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "平均气温": st.column_config.NumberColumn("平均气温 (°C)", format="%.1f"),
            "最高气温": st.column_config.NumberColumn("最高气温 (°C)", format="%.1f"),
            "最低气温": st.column_config.NumberColumn("最低气温 (°C)", format="%.1f"),
            "温差": st.column_config.NumberColumn("温差 (°C)", format="%.1f")
        }
    )
    
    # 添加下载按钮
    csv = display_df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 下载数据为CSV",
        data=csv,
        file_name=f"城市气温数据_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    # 页脚
    st.markdown("---")
    st.markdown(
        f"<div style='text-align: center; color: gray;'>"
        f"数据更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
        f"共 {len(display_df)} 条记录"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
