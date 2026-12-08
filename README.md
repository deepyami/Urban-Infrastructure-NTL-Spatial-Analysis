# Municipal infrastructure and nighttime lights in Chinese cities, 2002–2022

[English](#english) · [简体中文](#简体中文)

## English

Where did municipal services and nighttime activity grow together? This study compares Chinese prefecture-level cities over 21 years. It uses mean nighttime brightness as a proxy for socioeconomic activity and asks whether neighboring cities show similar levels of coordination. [Study report (Chinese)](基于夜间灯光“光影投射”与市政公用设施水平的社会效益评估.docx)

### Building the city-year measure

The infrastructure index (U1) combines municipal statistics using entropy weights. The implementation covers street lighting, drainage density, water and gas access, sewage treatment, road area and park green space. The nighttime light index (U2) uses city means from a harmonized DMSP-OLS-like series spanning 1992–2023. The study matches both indices for 2002–2022 and gives them equal weight in the composite used to calculate the coupling coordination degree (CCD).

### Where did cities cluster?

![Annual global Moran’s I for city-level CCD](figures/Moran's_I_trend.png)

*Using five nearest neighbors per city, global Moran’s I reached about 0.59 in 2005 and fell to 0.47 in 2022. Even at that low point, cities with similar CCD values still clustered.*

![Local clusters of high and low CCD in 2022](figures/2022_CCD_LISA_Map.png)

*The local spatial association (LISA) map locates those clusters. High–high marks a high-CCD city surrounded by high values, a pattern seen along the eastern coast. Low–low clusters appear across parts of central and western China.* [Annual maps](figures/)

### How did the local fit change?

| 2002 | 2012 | 2022 |
|---|---|---|
| ![Local R² in 2002](figures/GWR_local_r2_2002.png) | ![Local R² in 2012](figures/GWR_local_r2_2012.png) | ![Local R² in 2022](figures/GWR_local_r2_2022.png) |

Geographically weighted regression (GWR) relates CCD to log-transformed population density and urban construction land area in each benchmark year. A higher local R² indicates a closer local fit. The report describes a shift in high-fit areas toward the northeast and weaker fits in several developed coastal clusters. These maps measure spatial association. The social benefits attributable to a particular investment would require separate evidence.

### Explore or reproduce the analysis

The included spreadsheets contain municipal indicators, the standardized light index and the final CCD panel. To start from the panel, install the dependencies from the project directory and run the spatial scripts from the data directory. Both require a city boundary layer named `中国_市2.shp`, its companion files and a matching `CITY_ID` field. Supply that layer before running. [Sample data](sample_data/)

```bash
python -m pip install -r requirements.txt openpyxl
cd sample_data
python ../src/02_spatial_moran.py
python ../src/03_gwr_modeling.py
```

To rebuild the panel, run `01_entropy_U1.py` and `01_entropy_U2.py` in [src](src/). The latter also requires the raw city-mean light workbook. Point `01_CDD.py` to the resulting index files, or give them its expected names, `U1.xlsx` and `U2.xlsx`.

## 简体中文

哪些城市的市政服务与夜间活动同步发展？本研究以中国地级市为单位，用平均夜间灯光亮度表征社会经济活动，考察 2002—2022 年两者的协调程度，以及相邻城市是否呈现相近的协调水平。[研究报告原文](基于夜间灯光“光影投射”与市政公用设施水平的社会效益评估.docx)

### 构建城市年度指标

市政公用设施指数（U1）采用熵权法汇总市政统计指标。脚本涵盖道路照明、排水管道密度、供水与燃气普及率、污水处理率、人均道路面积和人均公园绿地面积。夜间灯光指数（U2）来自 1992—2023 年跨传感器校准的类 DMSP-OLS 灯光序列，按城市提取平均亮度。研究匹配 2002—2022 年的数据，在计算耦合协调度（CCD）的综合指数时，赋予 U1 和 U2 相同权重。

### 协调度在哪些地方集聚？

![城市耦合协调度的年度全局莫兰指数](figures/Moran's_I_trend.png)

*每个城市取 5 个最近邻。全局莫兰指数在 2005 年达到约 0.59，2022 年降至 0.47。即使在最低点，协调度相近的城市仍有空间集聚特征。*

![2022 年城市耦合协调度的局部空间集聚](figures/2022_CCD_LISA_Map.png)

*局部空间关联指标（LISA）进一步标出集聚的位置。东部沿海可见“高—高”集聚，即高协调度城市的邻近城市也普遍取高值；中西部部分地区则出现“低—低”集聚。* [历年地图](figures/)

### 局部拟合程度如何变化？

| 2002 年 | 2012 年 | 2022 年 |
|---|---|---|
| ![2002 年局部 R²](figures/GWR_local_r2_2002.png) | ![2012 年局部 R²](figures/GWR_local_r2_2012.png) | ![2022 年局部 R²](figures/GWR_local_r2_2022.png) |

地理加权回归（GWR）在三个代表年份分别估计人口密度、城市建设用地面积与 CCD 的局部关系，两个解释变量均作对数变换。局部 R² 越高，表示当地的模型拟合越好。报告观察到高拟合区逐渐向东北转移，部分发达沿海城市群的拟合程度有所下降。地图刻画的是空间关联，量化某项投资带来的社会效益仍需要独立证据。

### 查看数据与复现分析

仓库附有市政指标、标准化灯光指数和最终 CCD 面板。若从现成面板开始，在项目目录安装依赖后，进入数据目录运行空间分析脚本。请先自行提供地级市边界文件 `中国_市2.shp` 及其配套文件，并确保含有可与面板匹配的 `CITY_ID` 字段。[示例数据](sample_data/)

```bash
python -m pip install -r requirements.txt openpyxl
cd sample_data
python ../src/02_spatial_moran.py
python ../src/03_gwr_modeling.py
```

如需重建面板，依次使用源码目录中的 `01_entropy_U1.py` 和 `01_entropy_U2.py` 计算指数，后者还需要原始城市平均灯光工作簿。将 `01_CDD.py` 的输入路径指向这两份指数文件，或将输入文件命名为脚本预期的 `U1.xlsx` 和 `U2.xlsx`。[源码目录](src/)
