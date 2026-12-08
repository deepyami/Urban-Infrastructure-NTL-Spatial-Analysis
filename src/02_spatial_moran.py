import geopandas as gpd
import libpysal
from esda.moran import Moran, Moran_Local
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import matplotlib.patches as mpatches

# 1. 读取你的地级市 Shapefile 地图文件，并融合你算好的 CCD Excel 数据
# 确保地图的城市代码和Excel的CITY_ID对齐
gdf = gpd.read_file("中国_市2.shp", encoding='gbk')
df_ccd = pd.read_excel("最终面板_地级市光影耦合协调度_CCD_2002_2022.xlsx")

# 统一 CITY_ID 类型为字符串
gdf['CITY_ID'] = gdf['CITY_ID'].astype(str)
df_ccd['CITY_ID'] = df_ccd['CITY_ID'].astype(str)

# 筛选 2022 年并合并
df_2022 = df_ccd[df_ccd['年份'] == 2022]
gdf_2022 = gdf.merge(df_2022, on="CITY_ID")

# 后续构建 KNN 权重
#w = libpysal.weights.KNN.from_dataframe(gdf_2022, k=5)

# 2. 以某一年（如2022年）为例进行演示
#df_2022 = df_ccd[df_ccd['年份'] == 2022]
#gdf_2022 = gdf.merge(df_2022, left_on="CITY_ID", right_on="CITY_ID")

# 3. 构建 KNN 空间权重矩阵 (k=5，防止海岛断裂)
w = libpysal.weights.KNN.from_dataframe(gdf_2022, k=5)
w.transform = 'R' # 行标准化

# 4. 计算全局 Moran's I
y = gdf_2022['耦合协调度_D'].values
lm = Moran(y, w)
print(f"2022年全局Moran's I值: {lm.I:.4f}, p值: {lm.p_sim:.4f}")

# 5. 计算局部 Moran's I (LISA)
lm_local = Moran_Local(y, w)
gdf_2022['LISA_quadrant'] = lm_local.q # 1:HH, 2:LH, 3:LL, 4:HL
gdf_2022['LISA_p'] = lm_local.p_sim

# 将显著的象限打上学术标签
def get_lisa_label(row):
    if row['LISA_p'] > 0.05: return "不显著"
    mapping = {1: "High-High (热点)", 2: "Low-High", 3: "Low-Low (冷点)", 4: "High-Low"}
    return mapping.get(row['LISA_quadrant'], "不显著")

gdf_2022['LISA_标签'] = gdf_2022.apply(get_lisa_label, axis=1)
# 1. 定义经典的 LISA 学术配色字典
# HH(高高集聚): 红色, LL(低低集聚): 蓝色
# HL(高低虹吸): 浅红/粉色, LH(低高追赶): 浅蓝
# 不显著: 浅灰色
# ========== 新增：设置中文字体 ==========
plt.rcParams['font.sans-serif'] = ['SimHei']   # 使用黑体，支持中文
plt.rcParams['axes.unicode_minus'] = False     # 解决负号显示异常

# 颜色字典
lisa_colors = {
    "High-High (热点)": "#d7191c",
    "Low-Low (冷点)": "#2c7bb6",
    "High-Low": "#fdae61",
    "Low-High": "#abd9e9",
    "不显著": "#eeeeee"
}

# 创建画布
fig, ax = plt.subplots(1, 1, figsize=(12, 10))

# 循环绘制每个类别
for label, color in lisa_colors.items():
    subset = gdf_2022[gdf_2022['LISA_标签'] == label]
    if not subset.empty:
        subset.plot(
            ax=ax,
            color=color,
            edgecolor='white',
            linewidth=0.3,
            label=label       # 仍然保留，但图例不依赖它
        )

# 图面美化
ax.set_title("2022年中国地级市光影耦合协调度(CCD) LISA 空间聚集图"+f"，全局Moran's I值: {lm.I:.4f}, p值: {lm.p_sim:.4f}", fontsize=16, pad=20)
ax.set_axis_off()

# ========== 修改：手动创建图例句柄 ==========
# 根据 lisa_colors 生成 Patch 对象列表
handles = [mpatches.Patch(color=color, label=label) for label, color in lisa_colors.items()]
# 传入 handles，不再自动收集
ax.legend(
    handles=handles,
    title="LISA 聚集类型",
    loc='lower left',
    frameon=True,
    fontsize=10
)

# 导出图片
plt.savefig("2022_CCD_LISA_Map.png", dpi=300, bbox_inches='tight')
print("✅ LISA 空间格局图已成功渲染并保存为图片！")
plt.show()
# 之后可以直接用 GeoPandas 或 ArcGIS 导出该年份的 LISA 空间格局图