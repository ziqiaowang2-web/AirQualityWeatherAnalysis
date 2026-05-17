# (start streamlit run src/openmeteo_dashboard.py)


# AirQualityWeatherAnalysis

基于多源数据融合的首尔空气质量风险预测与可视化分析系统。

## 项目功能
- 读取空气质量数据和天气数据
- 数据清洗：缺失值、重复值、异常值、日期格式统一
- 数据整合：按日期合并空气质量与天气数据
- EDA 分析：趋势图、相关性热力图、等级分布图
- 机器学习：RandomForest 预测空气质量等级
- Streamlit 可视化页面

## PyCharm 运行步骤
1. 解压本项目到 `E:\PythonProject\AirQualityWeatherAnalysis`，或把压缩包里的文件复制到你已经创建好的项目目录。
2. 打开 PyCharm Terminal，安装依赖：

```bash
pip install -r requirements.txt
```

3. 运行主程序：

```bash
python src/main.py
```

4. 查看输出：
- 清洗整合后的数据：`data/processed/seoul_air_weather_merged.csv`
- 图表：`output/figures/`
- 模型：`output/models/air_quality_model.pkl`
- 文本报告：`output/reports/project_summary.txt`

5. 运行可视化页面：

```bash
streamlit run src/app.py
```

## 替换真实数据
当前项目自带 sample 数据，保证你可以直接运行。以后下载真实数据后，可以替换：
- `data/raw/air/seoul_air_quality_sample.csv`
- `data/raw/weather/seoul_weather_sample.csv`

只要字段保持一致即可：
空气质量：`date, pm10, pm25, o3, no2, co, so2`
天气：`date, avg_temp, humidity, wind_speed, rainfall`
