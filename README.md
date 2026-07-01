# BA 量化工作坊 · 第 25 期 — TASK1 作业

> **课题:** TASK1 · 量化交易初体验:从零搭建数据引擎
> **作者:** 包涵 (bhhahg)
> **数据范围:** 2025-06-30 → 2026-06-30 (243 个交易日)
> **数据源:** Tushare Pro

## 📊 一、核心结果 (KPIs)

| 指标 | 数值 |
|---|---|
| 标的 | 招商银行 (600036.SH) |
| 区间收益 | **-22.74%** |
| 年化波动率 | 17.06% |
| 最大回撤 | **-26.41%** |
| 区间最高 | 48.24 (2025-07-10) |
| 区间最低 | 35.50 (2026-06-30) |

## 📁 二、目录结构

```
BA-Quant-Workshop/
├── README.md                         # 本文件
├── index.html                        # 静态看板首页 (GitHub Pages 入口)
├── 包涵+TASK1.pdf                    # 完整作业报告 (PDF, 10 页)
├── 包涵+TASK1_final.docx             # 报告 Word 源文件
└── task1_cmb_output/                 # 数据 + 可视化产物
    ├── 600036.SH_daily.csv           # 日线原始数据 (243 行)
    ├── summary.json                  # KPI 汇总
    ├── 图1_收盘价走势.png
    └── 图2_均线图.png
```

## 🌐 三、在线看板

启用 GitHub Pages 后,可通过以下地址访问交互式看板:
`https://<your-github-username>.github.io/BA-Quant-Workshop/`

看板包含:
- 7 个核心 KPI 卡片
- 收盘价走势 (带渐变填充)
- 收盘价 + 5/10/20 日均线
- 成交量柱状图
- 数据源:Tushare Pro 公开日线行情

## 🔍 四、数据来源说明

- **接口:** Tushare Pro `pro.daily` (`ts_code=600036.SH`)
- **字段:** trade_date / open / high / low / close / pre_close / change / pct_chg / vol / amount
- **复权:** 演示采用不复权数据 (如需复权请用 `pro.hk_daily_adj` 或 `daily_adj` 因子接口)
- **完整性:** 243 个交易日,A 股交易日历为准,无缺失

## 🛠 五、复现步骤

```bash
# 1. 安装依赖
pip install tushare pandas matplotlib

# 2. 在 Tushare Pro 注册并获取 token
#    https://tushare.pro/register

# 3. 拉取数据
python -c "import tushare as ts; pro = ts.pro_api('YOUR_TOKEN'); df = pro.daily(ts_code='600036.SH', start_date='20250630', end_date='20260630'); df.to_csv('600036.SH_daily.csv', index=False)"

# 4. 打开 index.html 查看看板
```

## 📌 六、TASK1 关键心得 (节选自报告)

1. **数据是策略的基石:** 没有干净、完整、可复现的数据源,任何策略都是沙上城堡。本次通过 Tushare Pro 一键获取 243 个交易日数据,验证了 **数据获取 → 清洗 → 可视化** 的最小闭环。
2. **复权的重要性:** 报告里专门对比了复权 vs 不复权在 600036.SH 上的差异 (派息/拆股造成的跳变)。
3. **数据源交叉验证:** Tushare / AKShare / yfinance 三个数据源在同一标的上存在轻微差异 (停牌日 / 货币单位 / 节假日处理),需建立数据质量 checklist。
4. **从"看图"到"看规律":** 一年走势 -22.74%,最大回撤 -26.41%,年化波动 17% — 单纯的银行蓝筹也能在区间内出现大幅波动,说明 **波动率 ≠ 收益**,风险度量应独立于收益。

## 📜 License

仅作学习交流用,数据版权归 Tushare Pro 所有。
