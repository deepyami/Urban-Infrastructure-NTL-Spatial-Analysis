import pandas as pd
import numpy as np

# ==========================================
# 1. 读取你的夜间灯光数据 (请将文件名替换为实际文件)
# ==========================================
file_path = '地级市等级的灯光值_平均值.xlsx' 
df = pd.read_excel(file_path)

# 将所有列名统一转换为字符串格式，防止 1992 被 Pandas 误读为整数引发报错
df.columns = df.columns.astype(str)

# 定义需要处理的年份列名列表 ['1992', '1993', ..., '2023']
year_cols = [str(year) for year in range(2002, 2024)]

# ==========================================
# 2. 计算全局极值 (Global Min & Max)
# ==========================================
# .min().min() 的作用是先求出每一列的最小值，再从这些最小值中求出绝对全局最小值
global_min = df[year_cols].min().min()
global_max = df[year_cols].max().max()

print(f"📊 数据透视: 1992-2023年间的全局最低灯光值为 {global_min}, 最高值为 {global_max}")

# ==========================================
# 3. 全局极差标准化 (计算 U2 指数)
# ==========================================
# 创建一个新的 DataFrame 用于存储标准化后的灯光值
df_normalized = df[['PR', 'PR_ID', 'PR_TYPE', 'CITY', 'CITY_ID', 'CITY_TYPE']].copy()

for col in year_cols:
    # 加上 0.0001 的微小常数，是为了防止后续在 CCD 模型中相乘时出现纯 0 导致死算
    df_normalized[col] = (df[col] - global_min) / (global_max - global_min) + 0.0001

# ==========================================
# 4. 【关键步骤】宽表转长表 (Wide to Long) 
# ==========================================
# 为什么要做这一步？因为你之前的市政数据是长表（包含“地区”和“年份”两列）。
# 只有把灯光数据也变成同样的结构，才能用 Pandas 的 merge 无缝拼接到一起。

# 对原始数据进行转置（保留原值备用）
df_long_raw = pd.melt(df, 
                      id_vars=['PR', 'CITY', 'CITY_ID'], # 保留作为维度的列
                      value_vars=year_cols, 
                      var_name='年份', 
                      value_name='夜间灯光平均值_原始')

# 对标准化后的数据进行转置（这就是你的 U2 指数）
df_long_norm = pd.melt(df_normalized, 
                       id_vars=['PR', 'CITY', 'CITY_ID'], 
                       value_vars=year_cols, 
                       var_name='年份', 
                       value_name='夜间灯光指数_U2')

# 将原值和标准化后的值合并
df_final = pd.merge(df_long_raw, df_long_norm, on=['PR', 'CITY', 'CITY_ID', '年份'])

# 将“年份”列转回整数型，方便后续匹配
df_final['年份'] = df_final['年份'].astype(int)

# ==========================================
# 5. 导出最终数据
# ==========================================
output_filename = '计算结果_夜间灯光标准化U2指数_长表_2002_2023.xlsx'
df_final.to_excel(output_filename, index=False)

print(f"✅ 处理完成！全局标准化并转为长表的数据已导出至: {output_filename}")
print(df_final.head()) # 打印前几行预览一下