import pandas as pd
import numpy as np

# ==========================================
# 1. 读取准备好的 U1 和 U2 数据表
# ==========================================
# 请替换为你的实际文件路径
file_u1 = 'U1.xlsx' 
file_u2 = 'U2.xlsx'

df_u1 = pd.read_excel(file_u1)
df_u2 = pd.read_excel(file_u2)
print(df_u1['年份'].dtype)               # 很可能是 float64
print(df_u1['年份'].isna().sum())        # NaN 的数量
print((~np.isfinite(df_u1['年份'])).sum())  # 包含 NaN 和 inf 的行数
# ==========================================
# 2. 数据对齐与合并 (Inner Join 完美解决错配问题)
# ==========================================
# 统一关键列的数据类型，防止 440100 和 '440100' 匹配失败
df_u1['行政区划代码'] = df_u1['行政区划代码'].astype(str)
df_u2['CITY_ID'] = df_u2['CITY_ID'].astype(str)
df_u1['年份'] = df_u1['年份'].astype(int)
df_u2['年份'] = df_u2['年份'].astype(int)

# 执行内连接合并：只保留两个表里年份和代码都对得上的行
df_ccd = pd.merge(
    df_u1, 
    df_u2, 
    left_on=['行政区划代码', '年份'], 
    right_on=['CITY_ID', '年份'], 
    how='inner'
)

# 清理冗余列（因为合成了新表，行政区划代码和CITY_ID重复了，地区和CITY也重复了）
cols_to_keep = ['PR', 'CITY', 'CITY_ID', '年份', '市政设施综合得分_U1', '夜间灯光指数_U2']
df_ccd = df_ccd[cols_to_keep]

# ==========================================
# 3. 核心：计算耦合协调度 (CCD Model)
# ==========================================
U1 = df_ccd['市政设施综合得分_U1']
U2 = df_ccd['夜间灯光指数_U2']

# 防御性编程：加上 1e-9 防止 U1+U2 为 0 时出现除以零的错误 (NaN)
epsilon = 1e-9

# 计算耦合度 C (取值范围 0~1)
df_ccd['耦合度_C'] = (2 * np.sqrt(U1 * U2)) / (U1 + U2 + epsilon)

# 计算综合协调指数 T (取 alpha=0.5, beta=0.5)
alpha = 0.5
beta = 0.5
df_ccd['综合协调指数_T'] = alpha * U1 + beta * U2

# 计算耦合协调度 D (取值范围 0~1)
df_ccd['耦合协调度_D'] = np.sqrt(df_ccd['耦合度_C'] * df_ccd['综合协调指数_T'])

# ==========================================
# 4. 学术赋能：耦合协调度等级划分
# ==========================================
def classify_ccd(d_value):
    """标准的十分位空间评价等级划分"""
    if pd.isna(d_value): return '数据缺失'
    elif d_value < 0.1: return '1. 严重失调'
    elif d_value < 0.2: return '2. 中度失调'
    elif d_value < 0.3: return '3. 轻度失调'
    elif d_value < 0.4: return '4. 勉强协调'
    elif d_value < 0.5: return '5. 勉强协调'
    elif d_value < 0.6: return '6. 中级协调'
    elif d_value < 0.7: return '7. 良好协调'
    elif d_value < 0.8: return '8. 良好协调'
    elif d_value < 0.9: return '9. 优质协调'
    else:               return '10.优质协调'

# 应用分类函数生成新列
df_ccd['协调等级标签'] = df_ccd['耦合协调度_D'].apply(classify_ccd)

# ==========================================
# 5. 评价相对发展类型 (谁拖了谁的后腿？)
# ==========================================
def relative_development(row):
    """判断是设施滞后还是光影滞后"""
    u1, u2 = row['市政设施综合得分_U1'], row['夜间灯光指数_U2']
    diff = u1 - u2
    # 设定一个 0.1 的阈值，差异在这个范围内算同步发展
    if diff > 0.1: return '灯光滞后型 (设施超前)'
    elif diff < -0.1: return '设施滞后型 (灯光超前)'
    else: return '光影与设施同步型'

df_ccd['发展类型'] = df_ccd.apply(relative_development, axis=1)

# ==========================================
# 6. 导出最终高质量面板数据
# ==========================================
output_filename = '最终面板_地级市光影耦合协调度_CCD_2002_2022.xlsx'
df_ccd.to_excel(output_filename, index=False)
print(f"✅ CCD模型计算与评级完美收官！数据已导出至: {output_filename}")