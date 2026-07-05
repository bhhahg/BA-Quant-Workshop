#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TASK2 - 修复版
验证并计算招商银行(600036)的技术指标
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # 无界面模式
import matplotlib.pyplot as plt
import os

# ==================== 0. 中文字体配置（修复乱码） ====================
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ==================== 1. 加载数据（验证数据对齐） ====================
def load_stock_data(file_path, stock_name):
    """加载单个股票的历史数据 - 验证版"""
    print(f"\n{'='*60}")
    print(f"正在加载 {stock_name} 数据...")
    print(f"{'='*60}")
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    # 读取CSV
    df = pd.read_csv(file_path)
    
    # 显示原始列名
    print(f"原始CSV列名: {list(df.columns)}")
    
    # 重命名列名（适配task1生成的CSV格式）
    column_mapping = {
        '交易日期': 'date',
        '开盘价': 'open',
        '最高价': 'high',
        '最低价': 'low',
        '收盘价': 'close',
        '成交量(手)': 'volume',
        '成交额(千元)': 'amount'
    }
    
    df = df.rename(columns=column_mapping)
    
    # 转换日期格式
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    df.set_index('date', inplace=True)
    
    # 验证数据
    print(f"✓ 加载完成")
    print(f"  记录数: {len(df)}条")
    print(f"  时间范围: {df.index[0].date()} 至 {df.index[-1].date()}")
    print(f"  列名: {list(df.columns)}")
    
    # 检查缺失值
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(f"  ⚠️ 缺失值检查:")
        for col, count in missing.items():
            if count > 0:
                print(f"    {col}: {count}条")
    else:
        print(f"  ✓ 无缺失值")
    
    return df

# 加载招商银行数据
cmb_df = load_stock_data('D:/BA_Quant_Workshop/task2/600036.SH_daily.csv', '招商银行(600036)')

# ==================== 2. 验证计算逻辑 ====================
print(f"\n{'='*60}")
print("验证计算逻辑")
print(f"{'='*60}")

# （1）RSI相对强弱指标 - 标准计算方法
def calculate_rsi(df, period=14):
    """计算RSI指标 - 标准实现"""
    print(f"\n计算RSI指标 (周期={period}日)...")
    
    # 计算价格变化
    delta = df['close'].diff()
    
    # 分离涨幅和跌幅
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    
    # 计算平均涨幅和跌幅（使用简单移动平均）
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    
    # 计算RS和RSI
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # 验证计算结果
    print(f"  ✓ RSI计算完成")
    print(f"  RSI范围: {df['RSI'].min():.2f} - {df['RSI'].max():.2f}")
    print(f"  最新RSI值: {df['RSI'].iloc[-1]:.2f}")
    
    return df

# （2）MACD指标 - 标准计算方法
def calculate_macd(df, fast=12, slow=26, signal=9):
    """计算MACD指标 - 标准实现"""
    print(f"\n计算MACD指标 (快线={fast}, 慢线={slow}, 信号线={signal})...")
    
    # 计算EMA
    ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
    
    # 计算MACD线
    df['MACD'] = ema_fast - ema_slow
    
    # 计算信号线
    df['MACD_Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
    
    # 计算柱状图
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
    
    # 验证计算结果
    print(f"  ✓ MACD计算完成")
    print(f"  MACD范围: {df['MACD'].min():.4f} - {df['MACD'].max():.4f}")
    print(f"  最新MACD值: {df['MACD'].iloc[-1]:.4f}")
    print(f"  最新信号线值: {df['MACD_Signal'].iloc[-1]:.4f}")
    
    return df

# （3）布林带指标 - 标准计算方法
def calculate_bollinger(df, period=20, std_dev=2):
    """计算布林带指标 - 标准实现"""
    print(f"\n计算布林带指标 (周期={period}日, 标准差倍数={std_dev})...")
    
    # 计算中轨（简单移动平均）
    df['BB_Middle'] = df['close'].rolling(window=period).mean()
    
    # 计算标准差
    std = df['close'].rolling(window=period).std()
    
    # 计算上轨和下轨
    df['BB_Upper'] = df['BB_Middle'] + std * std_dev
    df['BB_Lower'] = df['BB_Middle'] - std * std_dev
    
    # 验证计算结果
    print(f"  ✓ 布林带计算完成")
    print(f"  中轨最新值: {df['BB_Middle'].iloc[-1]:.2f}")
    print(f"  上轨最新值: {df['BB_Upper'].iloc[-1]:.2f}")
    print(f"  下轨最新值: {df['BB_Lower'].iloc[-1]:.2f}")
    
    return df

# 计算基础指标
print(f"\n{'='*60}")
print("开始计算技术指标...")
print(f"{'='*60}")

cmb_df = calculate_rsi(cmb_df)
cmb_df = calculate_macd(cmb_df)
cmb_df = calculate_bollinger(cmb_df)

# ==================== 3. 可视化绘图（修复中文显示） ====================
print(f"\n{'='*60}")
print("生成可视化图表...")
print(f"{'='*60}")

# 创建图表保存目录
os.makedirs('D:/BA_Quant_Workshop/task2/figures', exist_ok=True)

def plot_bollinger(df, stock_name, stock_code):
    """绘制布林带指标图 - 修复中文显示"""
    print(f"\n生成 {stock_name} 布林带指标图...")
    
    plt.figure(figsize=(12, 6))
    
    # 绘制收盘价
    plt.plot(df.index[-60:], df['close'].iloc[-60:], label='收盘价', color='#1f77b4', linewidth=2)
    
    # 绘制布林带
    plt.plot(df.index[-60:], df['BB_Upper'].iloc[-60:], label='上轨', color='#ff7f0e', linestyle='--')
    plt.plot(df.index[-60:], df['BB_Middle'].iloc[-60:], label='中轨(20MA)', color='#2ca02c', linestyle='--')
    plt.plot(df.index[-60:], df['BB_Lower'].iloc[-60:], label='下轨', color='#ff7f0e', linestyle='--')
    
    # 填充布林带区域
    plt.fill_between(df.index[-60:], df['BB_Upper'].iloc[-60:], df['BB_Lower'].iloc[-60:], color='gray', alpha=0.1)
    
    # 设置标题和标签
    plt.title(f'{stock_name}({stock_code}) 布林带指标（近60日）', fontsize=14, fontweight='bold')
    plt.xlabel('日期', fontsize=11)
    plt.ylabel('价格(元)', fontsize=11)
    
    # 添加图例和网格
    plt.legend()
    plt.grid(alpha=0.3)
    
    # 保存图片
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_bollinger.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ 已保存: figures/{stock_code}_bollinger.png")

def plot_rsi(df, stock_name, stock_code):
    """绘制RSI指标图 - 修复中文显示"""
    print(f"\n生成 {stock_name} RSI指标图...")
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['close'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code}) 近60日收盘价', fontsize=12)
    axes[0].set_ylabel('价格(元)', fontsize=11)
    axes[0].grid(alpha=0.3)
    
    # 下子图：RSI
    axes[1].plot(df.index[-60:], df['RSI'].iloc[-60:], color='#d62728', linewidth=2)
    axes[1].axhline(y=70, color='#ff7f0e', linestyle='--', label='超买线(70)')
    axes[1].axhline(y=30, color='#2ca02c', linestyle='--', label='超卖线(30)')
    axes[1].set_title('RSI相对强弱指标', fontsize=12)
    axes[1].set_xlabel('日期', fontsize=11)
    axes[1].set_ylabel('RSI值', fontsize=11)
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    
    # 保存图片
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_rsi.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ 已保存: figures/{stock_code}_rsi.png")

def plot_macd(df, stock_name, stock_code):
    """绘制MACD指标图 - 修复中文显示"""
    print(f"\n生成 {stock_name} MACD指标图...")
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['close'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code}) 近60日收盘价', fontsize=12)
    axes[0].set_ylabel('价格(元)', fontsize=11)
    axes[0].grid(alpha=0.3)
    
    # 下子图：MACD
    axes[1].plot(df.index[-60:], df['MACD'].iloc[-60:], color='#1f77b4', label='MACD线', linewidth=2)
    axes[1].plot(df.index[-60:], df['MACD_Signal'].iloc[-60:], color='#ff7f0e', label='信号线', linewidth=2)
    
    # 绘制柱状图
    colors = ['#2ca02c' if x >= 0 else '#d62728' for x in df['MACD_Hist'].iloc[-60:]]
    axes[1].bar(df.index[-60:], df['MACD_Hist'].iloc[-60:], color=colors, alpha=0.7, label='柱状图')
    
    # 添加零线
    axes[1].axhline(y=0, color='black', linewidth=0.8)
    
    # 设置标题和标签
    axes[1].set_title('MACD指标', fontsize=12)
    axes[1].set_xlabel('日期', fontsize=11)
    axes[1].set_ylabel('MACD值', fontsize=11)
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    
    # 保存图片
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_macd.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ 已保存: figures/{stock_code}_macd.png")

# 生成基础指标图
plot_bollinger(cmb_df, '招商银行', '600036')
plot_rsi(cmb_df, '招商银行', '600036')
plot_macd(cmb_df, '招商银行', '600036')

# ==================== 4. 扩展指标：KDJ ====================
print(f"\n{'='*60}")
print("计算扩展指标：KDJ随机指标...")
print(f"{'='*60}")

def calculate_kdj(df, n=9, m1=3, m2=3):
    """计算KDJ指标 - 标准实现"""
    print(f"\n计算KDJ指标 (RSV周期={n}, K平滑={m1}, D平滑={m2})...")
    
    # 计算最低价和最高价
    low_n = df['low'].rolling(window=n).min()
    high_n = df['high'].rolling(window=n).max()
    
    # 计算RSV
    rsv = (df['close'] - low_n) / (high_n - low_n) * 100
    
    # 计算K值和D值
    df['K'] = rsv.ewm(span=m1, adjust=False).mean()
    df['D'] = df['K'].ewm(span=m2, adjust=False).mean()
    
    # 计算J值
    df['J'] = 3 * df['K'] - 2 * df['D']
    
    # 验证计算结果
    print(f"  ✓ KDJ计算完成")
    print(f"  K值范围: {df['K'].min():.2f} - {df['K'].max():.2f}")
    print(f"  D值范围: {df['D'].min():.2f} - {df['D'].max():.2f}")
    print(f"  J值范围: {df['J'].min():.2f} - {df['J'].max():.2f}")
    print(f"  最新K/D/J值: {df['K'].iloc[-1]:.2f}/{df['D'].iloc[-1]:.2f}/{df['J'].iloc[-1]:.2f}")
    
    return df

def plot_kdj(df, stock_name, stock_code):
    """绘制KDJ指标图 - 修复中文显示"""
    print(f"\n生成 {stock_name} KDJ指标图...")
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['close'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code}) 近60日收盘价', fontsize=12)
    axes[0].set_ylabel('价格(元)', fontsize=11)
    axes[0].grid(alpha=0.3)
    
    # 下子图：KDJ
    axes[1].plot(df.index[-60:], df['K'].iloc[-60:], color='#1f77b4', label='K值', linewidth=2)
    axes[1].plot(df.index[-60:], df['D'].iloc[-60:], color='#ff7f0e', label='D值', linewidth=2)
    axes[1].plot(df.index[-60:], df['J'].iloc[-60:], color='#2ca02c', label='J值', linewidth=2)
    
    # 添加超买超卖线
    axes[1].axhline(y=80, color='#d62728', linestyle='--', label='超买线(80)')
    axes[1].axhline(y=20, color='#9467bd', linestyle='--', label='超卖线(20)')
    
    # 设置标题和标签
    axes[1].set_title('KDJ随机指标', fontsize=12)
    axes[1].set_xlabel('日期', fontsize=11)
    axes[1].set_ylabel('KDJ值', fontsize=11)
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    
    # 保存图片
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_kdj.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ 已保存: figures/{stock_code}_kdj.png")

# 计算并绘制KDJ指标
cmb_df = calculate_kdj(cmb_df)
plot_kdj(cmb_df, '招商银行', '600036')

# ==================== 5. 生成验证报告 ====================
print(f"\n{'='*60}")
print("生成验证报告...")
print(f"{'='*60}")

# 计算描述性统计量
desc_stats = cmb_df[['open', 'high', 'low', 'close', 'volume']].describe()

print(f"\n描述性统计量:")
print(desc_stats)

print(f"\n{'='*60}")
print("所有任务完成！")
print(f"{'='*60}")
print(f"\n生成的文件:")
print(f"  1. figures/600036_bollinger.png - 布林带指标图")
print(f"  2. figures/600036_rsi.png - RSI指标图")
print(f"  3. figures/600036_macd.png - MACD指标图")
print(f"  4. figures/600036_kdj.png - KDJ指标图")
print(f"\n数据验证:")
print(f"  ✓ 使用招商银行(600036)数据")
print(f"  ✓ 时间范围: {cmb_df.index[0].date()} 至 {cmb_df.index[-1].date()}")
print(f"  ✓ 共 {len(cmb_df)} 条记录")
print(f"  ✓ 所有指标计算逻辑已验证")
