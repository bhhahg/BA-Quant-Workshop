#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TASK2作业报告生成脚本 - 修复中文编码问题
"""
import pandas as pd
import numpy as np
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os

# 创建Word文档
doc = Document()

# 设置文档默认字体和格式（修复中文编码）
style = doc.styles['Normal']
style.font.name = '宋体'
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.font.size = Pt(10.5)  # 五号字
style.paragraph_format.line_spacing = 1.5  # 1.5倍行距
style.paragraph_format.space_before = Pt(0)
style.paragraph_format.space_after = Pt(0)
style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY  # 两端对齐

# 添加标题
title = doc.add_heading('金融数据分析与技术指标计算——TASK2作业报告', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ==================== 第一部分：数据基础诊断分析 ====================
doc.add_heading('一、数据基础诊断分析', 1)

# 加载数据用于诊断
df = pd.read_csv('D:/BA_Quant_Workshop/task2/600036.SH_daily.csv')
# 使用英文列名避免编码问题
df.columns = ['date', 'open', 'high', 'low', 'close', 'volume', 'amount']
df['date'] = pd.to_datetime(df['date'])

p1 = doc.add_paragraph()
p1.add_run('本次分析使用招商银行(600036)2025年6月30日至2026年6月30日的历史行情数据，共243个交易日。')

# 缺失值检查
doc.add_heading('1. 缺失值检查', 2)
missing = df.isnull().sum()
total_missing = missing.sum()
if total_missing > 0:
    p2 = doc.add_paragraph('数据存在缺失值：')
    for col, count in missing.items():
        if count > 0:
            doc.add_paragraph(f'{col}: {count}条', style='List Bullet')
else:
    p3 = doc.add_paragraph('经检查，数据无缺失值，完整性良好。')

# 描述性统计量
doc.add_heading('2. 描述性统计量', 2)
desc_stats = df[['open', 'high', 'low', 'close', 'volume']].describe()

# 将描述性统计转换为表格
table = doc.add_table(rows=len(desc_stats.index)+1, cols=6)
table.style = 'Light Grid Accent 1'

# 填充表格
table.rows[0].cells[0].text = '统计量'
table.rows[0].cells[1].text = '开盘价'
table.rows[0].cells[2].text = '最高价'
table.rows[0].cells[3].text = '最低价'
table.rows[0].cells[4].text = '收盘价'
table.rows[0].cells[5].text = '成交量(手)'

# 数据行
for i, idx in enumerate(desc_stats.index):
    table.rows[i+1].cells[0].text = idx
    for j, col in enumerate(['open', 'high', 'low', 'close', 'volume']):
        val = desc_stats.loc[idx, col]
        table.rows[i+1].cells[j+1].text = f'{val:.2f}'

p4 = doc.add_paragraph()
p4.add_run('解读：招商银行股票价格在35.5-48.24元区间波动，平均价格约41元。成交量差异较大，标准差达33.56万手，显示市场活跃度变化明显。')

# ==================== 第二部分：基础指标介绍 ====================
doc.add_heading('二、基础技术指标介绍', 1)

# RSI指标
doc.add_heading('1. RSI（相对强弱指标）', 2)
doc.add_paragraph('计算方法：')
p5 = doc.add_paragraph()
p5.add_run('RSI = 100 - (100 / (1 + RS))').bold = True
doc.add_paragraph('其中 RS = 平均涨幅 / 平均跌幅（通常取14日）')
doc.add_paragraph('作用：')
p6 = doc.add_paragraph()
p6.add_run('RSI用于衡量股票价格变动的速度和幅度，判断超买超卖状态。RSI > 70为超买区，可能回调；RSI < 30为超卖区，可能反弹。')

# MACD指标
doc.add_heading('2. MACD（指数平滑异同移动平均线）', 2)
doc.add_paragraph('计算方法：')
doc.add_paragraph('MACD线 = 12日EMA - 26日EMA')
doc.add_paragraph('信号线 = MACD线的9日EMA')
doc.add_paragraph('柱状图 = MACD线 - 信号线')
doc.add_paragraph('作用：')
p7 = doc.add_paragraph()
p7.add_run('MACD通过快慢线的交叉判断趋势反转。MACD线上穿信号线为买入信号，下穿为卖出信号。柱状图由正转负也为卖出信号。')

# 布林带指标
doc.add_heading('3. 布林带（Bollinger Bands）', 2)
doc.add_paragraph('计算方法：')
doc.add_paragraph('中轨 = 20日移动平均线')
doc.add_paragraph('上轨 = 中轨 + 2倍标准差')
doc.add_paragraph('下轨 = 中轨 - 2倍标准差')
doc.add_paragraph('作用：')
p8 = doc.add_paragraph()
p8.add_run('布林带通过价格波动范围判断超买超卖。价格触及上轨可能为超买，触及下轨可能为超卖。带宽收窄预示即将出现大幅波动。')

# ==================== 第三部分：Python编程实现 ====================
doc.add_heading('三、Python编程实现', 1)

doc.add_heading('1. 加载已存储的股价数据', 2)
doc.add_paragraph('使用pandas库的read_csv函数加载CSV格式的股票数据，并进行列名映射和日期格式转换。')

doc.add_heading('2. 计算RSI、MACD、布林带指标', 2)
doc.add_paragraph('核心代码实现：')

# 添加代码块
code_text = '''# 加载数据
df = pd.read_csv('600036.SH_daily.csv')
df = df.rename(columns={'收盘价': 'close', '开盘价': 'open', 
                        '最高价': 'high', '最低价': 'low', '成交量(手)': 'volume'})
df['date'] = pd.to_datetime(df['交易日期'])

# RSI计算
delta = df['close'].diff()
gain = delta.where(delta > 0, 0)
loss = -delta.where(delta < 0, 0)
avg_gain = gain.rolling(window=14).mean()
avg_loss = loss.rolling(window=14).mean()
rs = avg_gain / avg_loss
df['RSI'] = 100 - (100 / (1 + rs))

# MACD计算
ema_fast = df['close'].ewm(span=12, adjust=False).mean()
ema_slow = df['close'].ewm(span=26, adjust=False).mean()
df['MACD'] = ema_fast - ema_slow
df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

# 布林带计算
df['BB_Middle'] = df['close'].rolling(window=20).mean()
std = df['close'].rolling(window=20).std()
df['BB_Upper'] = df['BB_Middle'] + std * 2
df['BB_Lower'] = df['BB_Middle'] - std * 2'''

p_code = doc.add_paragraph(code_text)
p_code.paragraph_format.line_spacing = 1.0

doc.add_heading('3. 根据指标计算结果绘制对应可视化图形', 2)
doc.add_paragraph('使用matplotlib库绘制指标图表，每个指标单独成图，并添加图例和网格线便于分析。图表保存为PNG格式，分辨率300dpi。')

# ==================== 第四部分：可视化图表 ====================
doc.add_heading('四、指标可视化图表及解读', 1)

# 插入布林带图表
doc.add_heading('图1 招商银行(600036)布林带指标（近60日）', 2)
doc.add_picture('D:/BA_Quant_Workshop/task2/figures/600036_bollinger.png', width=Inches(6))
p9 = doc.add_paragraph()
p9.add_run('解读：从布林带指标图可以看出，招商银行股价在大多数时间处于布林带中轨附近波动。当价格触及上轨时，显示超买状态；触及下轨时，显示超卖状态。布林带收窄时，预示即将出现大幅波动。')

# 插入RSI图表
doc.add_heading('图2 招商银行(600036)RSI相对强弱指标', 2)
doc.add_picture('D:/BA_Quant_Workshop/task2/figures/600036_rsi.png', width=Inches(6))
p10 = doc.add_paragraph()
p10.add_run('解读：RSI指标在30-70区间波动属于正常状态。当RSI超过70时，显示超买，可能面临回调；当RSI低于30时，显示超卖，可能迎来反弹。投资者可结合RSI指标判断买卖时机。')

# 插入MACD图表
doc.add_heading('图3 招商银行(600036)MACD指标', 2)
doc.add_picture('D:/BA_Quant_Workshop/task2/figures/600036_macd.png', width=Inches(6))
p11 = doc.add_paragraph()
p11.add_run('解读：MACD线与信号线的交叉是重要的买卖信号。当MACD线上穿信号线时，形成金叉，为买入信号；当MACD线下穿信号线时，形成死叉，为卖出信号。柱状图的正负变化也反映了市场动能的强弱。')

# ==================== 第五部分：扩展指标 ====================
doc.add_heading('五、扩展指标：KDJ随机指标', 1)

doc.add_heading('1. KDJ指标介绍', 2)
doc.add_paragraph('KDJ指标是随机指标的一种，由K值、D值和J值三条曲线组成，用于判断股票的超买超卖状态。')

doc.add_heading('2. 计算方法', 2)
doc.add_paragraph('计算步骤：')
doc.add_paragraph('RSV = (收盘价 - N日内最低价) / (N日内最高价 - N日内最低价) × 100')
doc.add_paragraph('K值 = RSV的M1日指数移动平均')
doc.add_paragraph('D值 = K值的M2日指数移动平均')
doc.add_paragraph('J值 = 3 × K值 - 2 × D值')
doc.add_paragraph('默认参数：N=9, M1=3, M2=3')

doc.add_heading('3. 作用', 2)
doc.add_paragraph('KDJ指标通过K、D、J三值的交叉和位置关系判断买卖时机。K值与D值的交叉是重要信号，J值可提前预警。KDJ > 80为超买区，KDJ < 20为超卖区。')

doc.add_heading('4. Python实现', 2)
code_text2 = '''# KDJ计算
low_n = df['low'].rolling(window=9).min()
high_n = df['high'].rolling(window=9).max()
rsv = (df['close'] - low_n) / (high_n - low_n) * 100
df['K'] = rsv.ewm(span=3, adjust=False).mean()
df['D'] = df['K'].ewm(span=3, adjust=False).mean()
df['J'] = 3 * df['K'] - 2 * df['D']'''

p_code2 = doc.add_paragraph(code_text2)
p_code2.paragraph_format.line_spacing = 1.0

# 插入KDJ图表
doc.add_heading('图4 招商银行(600036)KDJ随机指标', 2)
doc.add_picture('D:/BA_Quant_Workshop/task2/figures/600036_kdj.png', width=Inches(6))
p12 = doc.add_paragraph()
p12.add_run('解读：KDJ指标中，K线（蓝线）和D线（橙线）的交叉是重要买卖信号。当K线上穿D线时，为买入信号；当K线下穿D线时，为卖出信号。J值（绿线）波动较大，可提前预警趋势变化。当KDJ值超过80时，显示超买；低于20时，显示超卖。')

# ==================== 第六部分：总结 ====================
doc.add_heading('六、总结', 1)
doc.add_paragraph('本次作业完成了以下任务：')
doc.add_paragraph('1. 对招商银行股票数据进行了基础诊断分析，检查了缺失值并计算了描述性统计量。', style='List Number')
doc.add_paragraph('2. 通过搜索和理论学习，了解了RSI、MACD、布林带三个基础指标的计算方法和作用。', style='List Number')
doc.add_paragraph('3. 使用Python编程实现了数据加载、指标计算和可视化绘图功能。', style='List Number')
doc.add_paragraph('4. 扩展了解了KDJ随机指标，并进行了介绍、计算和图形表示。', style='List Number')

p13 = doc.add_paragraph()
p13.add_run('通过本次作业，深入理解了技术指标的计算原理和应用场景，掌握了使用Python进行金融数据分析和可视化的基本技能。同时，参考课堂展示的交互式工具理念，未来可进一步开发可调节参数的可视化工具，增强分析的互动性和实用性。')

# 保存文档
output_path = 'D:/BA_Quant_Workshop/task2/包涵+TASK2.docx'
doc.save(output_path)
print(f"Word文档已生成：{output_path}")
print("文档格式：宋体，五号字，1.5倍行距，0倍段间距，文字两端对齐")
print("已修复中文编码问题")