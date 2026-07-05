import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # 无界面模式
import matplotlib.pyplot as plt
import os

# 设置中文字体
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False

# ==================== 1. 加载数据 ====================
def load_stock_data(file_path, stock_name):
    """加载单个股票的历史数据"""
    df = pd.read_csv(file_path)
    # 重命名列名为代码中使用的中文名
    df = df.rename(columns={
        '交易日期': '日期',
        '开盘价': '开盘',
        '最高价': '最高',
        '最低价': '最低',
        '收盘价': '收盘',
        '成交量(手)': '成交量'
    })
    df['日期'] = pd.to_datetime(df['日期'])
    df = df.sort_values('日期')
    df.set_index('日期', inplace=True)
    print(f"加载{stock_name}数据完成，共{len(df)}条记录，时间范围：{df.index[0].date()} 至 {df.index[-1].date()}")
    return df

# 加载招商银行数据
cmb_df = load_stock_data('D:/BA_Quant_Workshop/task2/600036.SH_daily.csv', '招商银行(600036)')

# ==================== 2. 数据基础诊断 ====================
def data_diagnosis(df, stock_name):
    """数据缺失值检查 + 描述性统计"""
    print(f"\n===== {stock_name} 数据基础诊断 =====")
    # 缺失值检查
    missing = df.isnull().sum()
    missing_cols = missing[missing > 0]
    if len(missing_cols) > 0:
        print("1. 缺失值检查结果：")
        print(missing_cols)
    else:
        print("1. 缺失值检查结果：无缺失值")
    
    # 描述性统计量
    print("\n2. 描述性统计量：")
    desc_stats = df[['开盘', '收盘', '最高', '最低', '成交量']].describe()
    print(desc_stats)
    return missing, desc_stats

# 执行诊断
cmb_missing, cmb_desc = data_diagnosis(cmb_df, '招商银行(600036)')

# ==================== 3. 基础指标计算 ====================
# （1）RSI相对强弱指标
def calculate_rsi(df, period=14):
    """计算RSI指标"""
    delta = df['收盘'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))
    return df

# （2）MACD指标
def calculate_macd(df, fast=12, slow=26, signal=9):
    """计算MACD指标"""
    ema_fast = df['收盘'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['收盘'].ewm(span=slow, adjust=False).mean()
    df['MACD'] = ema_fast - ema_slow
    df['MACD_Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
    return df

# （3）布林带指标
def calculate_bollinger(df, period=20, std_dev=2):
    """计算布林带指标"""
    df['BB_Middle'] = df['收盘'].rolling(window=period).mean()
    std = df['收盘'].rolling(window=period).std()
    df['BB_Upper'] = df['BB_Middle'] + std * std_dev
    df['BB_Lower'] = df['BB_Middle'] - std * std_dev
    return df

# 计算基础指标
cmb_df = calculate_rsi(cmb_df)
cmb_df = calculate_macd(cmb_df)
cmb_df = calculate_bollinger(cmb_df)

# ==================== 4. 可视化绘图 ====================
# 创建图表保存目录
os.makedirs('D:/BA_Quant_Workshop/task2/figures', exist_ok=True)

def plot_bollinger(df, stock_name, stock_code):
    """绘制布林带指标图"""
    plt.figure(figsize=(12, 6))
    plt.plot(df.index[-60:], df['收盘'].iloc[-60:], label='收盘价', color='#1f77b4', linewidth=2)
    plt.plot(df.index[-60:], df['BB_Upper'].iloc[-60:], label='上轨', color='#ff7f0e', linestyle='--')
    plt.plot(df.index[-60:], df['BB_Middle'].iloc[-60:], label='中轨(20MA)', color='#2ca02c', linestyle='--')
    plt.plot(df.index[-60:], df['BB_Lower'].iloc[-60:], label='下轨', color='#ff7f0e', linestyle='--')
    plt.fill_between(df.index[-60:], df['BB_Upper'].iloc[-60:], df['BB_Lower'].iloc[-60:], color='gray', alpha=0.1)
    plt.title(f'图1 {stock_name}({stock_code})布林带指标（近60日）')
    plt.xlabel('日期')
    plt.ylabel('价格(元)')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_bollinger.png', dpi=300)
    plt.close()
    print(f"已生成{stock_name}布林带指标图")

def plot_rsi(df, stock_name, stock_code):
    """绘制RSI指标图"""
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['收盘'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code})近60日收盘价')
    axes[0].set_ylabel('价格(元)')
    axes[0].grid(alpha=0.3)
    # 下子图：RSI
    axes[1].plot(df.index[-60:], df['RSI'].iloc[-60:], color='#d62728', linewidth=2)
    axes[1].axhline(y=70, color='#ff7f0e', linestyle='--', label='超买线(70)')
    axes[1].axhline(y=30, color='#2ca02c', linestyle='--', label='超卖线(30)')
    axes[1].set_title('图2 RSI相对强弱指标')
    axes[1].set_xlabel('日期')
    axes[1].set_ylabel('RSI值')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_rsi.png', dpi=300)
    plt.close()
    print(f"已生成{stock_name}RSI指标图")

def plot_macd(df, stock_name, stock_code):
    """绘制MACD指标图"""
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['收盘'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code})近60日收盘价')
    axes[0].set_ylabel('价格(元)')
    axes[0].grid(alpha=0.3)
    # 下子图：MACD
    axes[1].plot(df.index[-60:], df['MACD'].iloc[-60:], color='#1f77b4', label='MACD线', linewidth=2)
    axes[1].plot(df.index[-60:], df['MACD_Signal'].iloc[-60:], color='#ff7f0e', label='信号线', linewidth=2)
    colors = ['#2ca02c' if x >= 0 else '#d62728' for x in df['MACD_Hist'].iloc[-60:]]
    axes[1].bar(df.index[-60:], df['MACD_Hist'].iloc[-60:], color=colors, alpha=0.7, label='柱状图')
    axes[1].axhline(y=0, color='black', linewidth=0.8)
    axes[1].set_title('图3 MACD指标')
    axes[1].set_xlabel('日期')
    axes[1].set_ylabel('MACD值')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_macd.png', dpi=300)
    plt.close()
    print(f"已生成{stock_name}MACD指标图")

# 生成基础指标图
plot_bollinger(cmb_df, '招商银行', '600036')
plot_rsi(cmb_df, '招商银行', '600036')
plot_macd(cmb_df, '招商银行', '600036')

# ==================== 5. 扩展指标：KDJ ====================
def calculate_kdj(df, n=9, m1=3, m2=3):
    """计算KDJ指标"""
    low_n = df['最低'].rolling(window=n).min()
    high_n = df['最高'].rolling(window=n).max()
    rsv = (df['收盘'] - low_n) / (high_n - low_n) * 100
    df['K'] = rsv.ewm(span=m1, adjust=False).mean()
    df['D'] = df['K'].ewm(span=m2, adjust=False).mean()
    df['J'] = 3 * df['K'] - 2 * df['D']
    return df

def plot_kdj(df, stock_name, stock_code):
    """绘制KDJ指标图"""
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    # 上子图：收盘价
    axes[0].plot(df.index[-60:], df['收盘'].iloc[-60:], color='#1f77b4', linewidth=2)
    axes[0].set_title(f'{stock_name}({stock_code})近60日收盘价')
    axes[0].set_ylabel('价格(元)')
    axes[0].grid(alpha=0.3)
    # 下子图：KDJ
    axes[1].plot(df.index[-60:], df['K'].iloc[-60:], color='#1f77b4', label='K值', linewidth=2)
    axes[1].plot(df.index[-60:], df['D'].iloc[-60:], color='#ff7f0e', label='D值', linewidth=2)
    axes[1].plot(df.index[-60:], df['J'].iloc[-60:], color='#2ca02c', label='J值', linewidth=2)
    axes[1].axhline(y=80, color='#d62728', linestyle='--', label='超买线(80)')
    axes[1].axhline(y=20, color='#9467bd', linestyle='--', label='超卖线(20)')
    axes[1].set_title('图4 KDJ随机指标')
    axes[1].set_xlabel('日期')
    axes[1].set_ylabel('KDJ值')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'D:/BA_Quant_Workshop/task2/figures/{stock_code}_kdj.png', dpi=300)
    plt.close()
    print(f"已生成{stock_name}KDJ指标图")

# 计算并绘制KDJ指标
cmb_df = calculate_kdj(cmb_df)
plot_kdj(cmb_df, '招商银行', '600036')

print("\n===== 所有图表生成完成 =====")
print("图表保存在: D:/BA_Quant_Workshop/task2/figures/")
print("生成的图表包括：")
print("1. 布林带指标图")
print("2. RSI指标图")
print("3. MACD指标图")
print("4. KDJ指标图")