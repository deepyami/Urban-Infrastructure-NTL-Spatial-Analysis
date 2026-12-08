import pandas as pd
import numpy as np
import geopandas as gpd
from mgwr.gwr import GWR
from mgwr.sel_bw import Sel_BW
import warnings
warnings.filterwarnings('ignore') # 忽略一些不影响结果的警告

# ==========================================
# 1. 数据读取与预处理
# ==========================================
print("⏳ 正在读取数据并进行合并...")
df_ccd = pd.read_excel("最终面板_地级市光影耦合协调度_CCD_2002_2022.xlsx")
df_factors = pd.read_excel("新市政公用设施水平.xlsx")

print(df_factors['年份'].dtype)               # 当前类型
print(df_factors['年份'].isna().sum())        # 有多少个缺失值
print(df_factors.loc[df_factors['年份'].isna()])  # 缺失值所在的行

# 统一关键列的数据类型，确保可以完美 Join
df_ccd['CITY_ID'] = df_ccd['CITY_ID'].astype(str)
df_factors['CITY_ID'] = df_factors['CITY_ID'].astype(str)
df_ccd['年份'] = df_ccd['年份'].astype(int)
df_factors['年份'] = df_factors['年份'].astype(int)

# 双键合并（按城市ID和年份同时匹配）
# 使用 inner join 确保只有两张表都有的数据才会被保留
df_merged = pd.merge(df_ccd, df_factors, on=['CITY_ID', '年份'], how='inner')

print(f"✅ 数据合并完成！合并后共 {len(df_merged)} 条记录。")

# ==========================================
# 2. 定义自变量 (X) 并进行标准化处理
# ==========================================
# ⚠️ 请将下面列表中的字符串替换为你“新市政公用设施水平.xlsx”中真实的列名
x_cols = [
    '人口密度_人/平方公里', # 举例：驱动变量 2
    '城市建设用地面积_平方公里' # 举例：驱动变量 3
]

# 在空间回归中，极其强烈的建议对所有 X 进行 Z-score 标准化或对数化
# 否则“万元”级别的庞大数字会吞噬“百分比”级别的小数字，导致矩阵无法求解
for col in x_cols:
    # 这里采用对数化处理（加1防止ln(0)报错），你也可以根据需要改为标准化
    df_merged[f'{col}_ln'] = np.log1p(df_merged[col])

# 更新用于回归的 X 列名列表
x_cols_model = [f'{col}_ln' for col in x_cols]

# ==========================================
# 3. 读取矢量地图并准备循环
# ==========================================
# 读取底图（请确保地图的城市代码列名，比如 'city_code'，与你的 CITY_ID 格式一致）
# 确保地图的城市代码和Excel的CITY_ID对齐
gdf_base = gpd.read_file("中国_市2.shp", encoding='gbk')


# 统一 CITY_ID 类型为字符串
gdf_base['CITY_ID'] = gdf_base['CITY_ID'].astype(str)
df_ccd['CITY_ID'] = df_ccd['CITY_ID'].astype(str)

# 定义你想要探究回归结果的关键年份（比如每隔10年看一次空间格局的演变）
target_years = [2002, 2012, 2022] 

# ==========================================
# 4. 核心：分年份执行 GWR 空间异质性回归
# ==========================================
for year in target_years:
    print(f"\n🚀 开始处理 {year} 年的 GWR 模型...")
    
    # 提取当年数据
    df_year = df_merged[df_merged['年份'] == year].copy()
    
    # 将属性数据合并到地图上 (左连接地图，确保几何图形不丢失)
    gdf_year = gdf_base.merge(df_year, left_on='CITY_ID', right_on='CITY_ID', how='inner')
    
    # 如果有缺失值，直接剔除（GWR不允许带有空值的坐标点参与计算）
    gdf_year = gdf_year.dropna(subset=['耦合协调度_D'] + x_cols_model)
    
    # 提取坐标 (X, Y 必须是经纬度或投影坐标)
    coords = np.column_stack((gdf_year.geometry.centroid.x, gdf_year.geometry.centroid.y))
    
    # 提取因变量 Y (形状需为 N x 1)
    Y = gdf_year['耦合协调度_D'].values.reshape(-1, 1)
    
    # 提取自变量 X (形状需为 N x K)
    X = gdf_year[x_cols_model].values
    
    # ---- GWR 带宽计算与回归 ----
    print(f"  🔍 正在寻找 {year} 年的最佳空间带宽...")
    # sphere=True 适用于经纬度坐标，如果是投影坐标体系（如Web Mercator）请设为 False
    # 1. 在创建 Sel_BW 对象时设置模型参数
    # spherical=True 表示你的 coords 是经纬度坐标
    gwr_selector = Sel_BW(coords, Y, X, 
                      kernel='gaussian',  # 核函数类型
                      fixed=True,         # True 为固定带宽 (Fixed)，False 为自适应 (Adaptive)
                      spherical=True)     # True 为经纬度坐标，False 为投影坐标

    # 2. 在 search() 方法中只指定搜索相关的参数
    best_bw = gwr_selector.search(criterion='AICc')  # 只需要指定准则
    print(f"  ✅ {year} 年最佳带宽 (Bandwidth): {best_bw:.2f}")
    
    print(f"  ⚙️ 正在拟合 {year} 年 GWR 模型...")
    gwr_model = GWR(coords, Y, X, best_bw, spherical=True).fit()
    
    # 打印全局诊断信息（如 R方、AICc）
    print(f"  📊 {year} 年模型全局 R²: {gwr_model.R2:.4f}")
    
    # ---- 提取回归系数并写回地图 ----
    # gwr_model.params 返回一个矩阵：第0列是截距(Intercept)，第1列是第一个X的系数，以此类推
    gdf_year[f'截距_{year}'] = gwr_model.params[:, 0]
    for i, col in enumerate(x_cols_model):
        gdf_year[f'{col}_系数'] = gwr_model.params[:, i + 1]
    
    # 保存局部R方 (衡量各城市模型解释力的强弱)
    gdf_year['Local_R2'] = gwr_model.localR2
    
    # ---- 导出该年份的回归结果图层 ----
    output_shp = f"GWR_Result_{year}.shp"
    gdf_year.to_file(output_shp, driver="ESRI Shapefile", encoding='utf-8')
    print(f"  💾 {year} 年回归结果已成功导出为: {output_shp}")

print("\n🎉 所有指定年份的 GWR 空间异质性分析全部完成！")