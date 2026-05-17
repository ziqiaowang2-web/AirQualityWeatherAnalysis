def generate_summary(df, report_dir):
    text = []
    text.append("基于多源数据融合的首尔空气质量风险预测与可视化分析系统\n")
    text.append("1. 项目目标：融合空气质量数据与天气数据，分析天气因素对空气质量的影响，并预测空气质量等级。\n")
    text.append(f"2. 数据规模：整合后共 {len(df)} 条日级记录。\n")
    text.append("3. 数据处理：完成日期统一、字段标准化、缺失值填补、异常值处理、按日期合并。\n")
    text.append("4. 创新点：多源数据融合、自定义风险指数、机器学习预测、可视化辅助决策。\n")
    text.append("5. 主要字段：pm10, pm25, o3, no2, co, so2, avg_temp, humidity, wind_speed, rainfall, air_grade, risk_score。\n")
    text.append("6. 后续改进：接入真实 OpenAPI、扩展到韩国多个城市、加入小时级预测。\n")
    path = report_dir / "project_summary.txt"
    path.write_text("\n".join(text), encoding="utf-8")
    print("[9] Summary report saved to", path)
