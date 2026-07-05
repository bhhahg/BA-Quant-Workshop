# -*- coding: utf-8 -*-
"""
TASK1 量化交易初体验
标的：600036.SH 招商银行
"""
import sys
import subprocess

# ============ -1. 自检并自动安装依赖（双 Python 兼容）============
REQUIRED = ['tushare', 'pandas', 'matplotlib', 'numpy']
def _ensure(pkg):
    try:
        __import__(pkg)
        return True
    except ImportError:
        print(f"⏳ 正在安装 {pkg} ...")
        subprocess.check_call(
            [sys.executable, '-m', 'pip', 'install', pkg, '--quiet', '--disable-pip-version-check']
        )
        try:
            __import__(pkg)
            return True
        except Exception:
            return False

for p in REQUIRED:
    if not _ensure(p):
        print(f"❌ {p} 安装失败，请手动执行：{sys.executable} -m pip install {p}")
        sys.exit(1)

import tushare as ts
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 无 GUI 也能存图
import matplotlib.pyplot as plt
import numpy as np
import os

print(f"✅ Python: {sys.executable.split(chr(92))[-1]}")

# ============ 0. 中文显示配置 ============
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ============ 1. 配置 token 与标的 ============
TOKEN = "37c373fd87bceae6897aa2a90a3ef383ee39fe5137e3dc74a908dd84"   # ← 建议重置后填新 token
TS_CODE = "600036.SH"            # 招商银行
STOCK_NAME = "招商银行"
# 关键改动：输出目录 = 脚本所在目录（与 .py 同级），不再受 PowerShell 当前路径影响
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "task1_cmb_output")

os.makedirs(OUT_DIR, exist_ok=True)
print(f"📁 输出目录：{OUT_DIR}")

# ============ 2. 初始化接口 ============
ts.set_token(TOKEN)
pro = ts.pro_api()

# ============ 3. 拉取过去一年数据 ============
end_date   = pd.Timestamp.today().strftime("%Y%m%d")
start_date = (pd.Timestamp.today() - pd.DateOffset(years=1)).strftime("%Y%m%d")

df = pro.daily(
    ts_code=TS_CODE,
    start_date=start_date,
    end_date=end_date
)
df = df.sort_values('trade_date').reset_index(drop=True)
df['trade_date'] = pd.to_datetime(df['trade_date'])

print(f"✅ 成功获取 {STOCK_NAME} ({TS_CODE}) 数据")
print(f"   区间：{df['trade_date'].min().date()} ~ {df['trade_date'].max().date()}")
print(f"   共 {len(df)} 个交易日\n")
print(df.head())

# ============ 4. 画收盘价曲线（主图：图1） ============
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(df['trade_date'], df['close'], linewidth=1.4, color='#1f77b4', label='每日收盘价')

# 标注区间最高最低
idx_max = df['close'].idxmax()
idx_min = df['close'].idxmin()
ax.scatter(df.loc[idx_max, 'trade_date'], df.loc[idx_max, 'close'],
           color='red', s=80, zorder=5, label=f"最高 {df.loc[idx_max, 'close']:.2f}")
ax.scatter(df.loc[idx_min, 'trade_date'], df.loc[idx_min, 'close'],
           color='green', s=80, zorder=5, label=f"最低 {df.loc[idx_min, 'close']:.2f}")

ax.set_title(f"图1  {STOCK_NAME}（{TS_CODE}）过去一年每日收盘价走势",
             fontsize=14, fontweight='bold')
ax.set_xlabel("日期", fontsize=11)
ax.set_ylabel("收盘价（元，前复权）", fontsize=11)
ax.grid(True, alpha=0.3, linestyle='--')
ax.legend(loc='best')
fig.tight_layout()

fig_path = os.path.join(OUT_DIR, "图1_收盘价走势.png")
fig.savefig(fig_path, dpi=150, bbox_inches='tight')
plt.show()
print(f"\n📊 图1 已保存：{fig_path}")

# ============ 5. 关键指标（写到报告里直接用） ============
ret_total   = (df['close'].iloc[-1] / df['close'].iloc[0] - 1) * 100
ret_avg_d   = df['close'].pct_change().mean() * 100
vol_daily   = df['close'].pct_change().std() * 100
vol_annual  = vol_daily * np.sqrt(252)  # 年化波动率

# 最大回撤
roll_max = df['close'].cummax()
drawdown = (df['close'] - roll_max) / roll_max
max_dd = drawdown.min() * 100
mdd_end_idx = drawdown.idxmin()

# 起止价
p_start = df['close'].iloc[0]
p_end   = df['close'].iloc[-1]
p_max   = df['close'].max()
p_min   = df['close'].min()
date_start = df['trade_date'].iloc[0].date()
date_end   = df['trade_date'].iloc[-1].date()
date_max   = df.loc[idx_max, 'trade_date'].date()
date_min   = df.loc[idx_min, 'trade_date'].date()

print("\n" + "="*60)
print(f"   关键指标（直接复制到报告 3.3 节）")
print("="*60)
print(f"起止价：{p_start:.2f}（{date_start}）→ {p_end:.2f}（{date_end}）")
print(f"区间总收益：{ret_total:+.2f}%")
print(f"日均收益：{ret_avg_d:+.3f}%")
print(f"日波动率：{vol_daily:.3f}%")
print(f"年化波动率：{vol_annual:.2f}%")
print(f"区间最高：{p_max:.2f}（{date_max}）")
print(f"区间最低：{p_min:.2f}（{date_min}）")
print(f"最大回撤：{max_dd:.2f}%（从 {date_max} 最高点起算）")
print(f"交易日数：{len(df)} 天")

# ============ 6. 画一张"带均线的图"备用（图2，可选） ============
df['MA20'] = df['close'].rolling(20).mean()
df['MA60'] = df['close'].rolling(60).mean()

fig2, ax2 = plt.subplots(figsize=(12, 6))
ax2.plot(df['trade_date'], df['close'],   label='收盘价', linewidth=1.2, color='#1f77b4')
ax2.plot(df['trade_date'], df['MA20'],    label='MA20',  linewidth=1.0, color='orange', alpha=0.8)
ax2.plot(df['trade_date'], df['MA60'],    label='MA60',  linewidth=1.0, color='red',    alpha=0.8)
ax2.set_title(f"图2  {STOCK_NAME} 收盘价 + 20日/60日均线",
              fontsize=14, fontweight='bold')
ax2.set_xlabel("日期"); ax2.set_ylabel("价格（元）")
ax2.grid(True, alpha=0.3); ax2.legend()
fig2.tight_layout()
fig2_path = os.path.join(OUT_DIR, "图2_均线图.png")
fig2.savefig(fig2_path, dpi=150, bbox_inches='tight')
plt.show()
print(f"📊 图2 已保存：{fig2_path}")

# ============ 7. 存 CSV（utf-8-sig 防 Excel 乱码） ============
csv_path = os.path.join(OUT_DIR, f"{TS_CODE}_daily.csv")
df_out = df[['trade_date', 'open', 'high', 'low', 'close', 'vol', 'amount']].copy()
df_out.columns = ['交易日期', '开盘价', '最高价', '最低价', '收盘价', '成交量(手)', '成交额(千元)']
df_out.to_csv(csv_path, index=False, encoding='utf-8-sig')
print(f"\n💾 CSV 已保存：{csv_path}")
print(f"   字段：{list(df_out.columns)}")

# ============ 8. 保存指标 JSON 备用 ============
import json
summary = {
    "stock_code": TS_CODE,
    "stock_name": STOCK_NAME,
    "start_date": str(date_start),
    "end_date": str(date_end),
    "trading_days": int(len(df)),
    "start_price": float(p_start),
    "end_price": float(p_end),
    "period_return_pct": float(ret_total),
    "annual_volatility_pct": float(vol_annual),
    "max_drawdown_pct": float(max_dd),
    "max_price": float(p_max), "max_date": str(date_max),
    "min_price": float(p_min), "min_date": str(date_min),
}
with open(os.path.join(OUT_DIR, "summary.json"), 'w', encoding='utf-8') as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(f"📋 指标 JSON：{OUT_DIR}/summary.json")

print("\n" + "="*60)
print("✅ 全部完成！")
print("="*60)
print(f"产物目录：{OUT_DIR}/")
print(f"  ├── 图1_收盘价走势.png  （必交，报告主图）")
print(f"  ├── 图2_均线图.png      （加分项，可选）")
print(f"  ├── {TS_CODE}_daily.csv （必交，数据源文件）")
print(f"  └── summary.json        （指标速查）")
