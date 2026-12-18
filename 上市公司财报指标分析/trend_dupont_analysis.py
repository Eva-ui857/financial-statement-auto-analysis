import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 无界面环境出图；想弹窗看图可删掉这行
import matplotlib.pyplot as plt

#基础目录
基础目录 = os.path.dirname(os.path.abspath(__file__))

# 基础目录下的子文件夹
DATA_DIR = os.path.join(基础目录, "data")
OUTPUT_DIR = os.path.join(基础目录, "output")
# 如果文件夹不存在，自动创建，不会报错
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

INPUT_CSV = os.path.join(DATA_DIR, "美的集团2020-2025合并指标.csv")
OUT_杜邦_CSV=os.path.join(OUTPUT_DIR, "美的集团杜邦三因子拆解.csv")
OUT_趋势_PNG = os.path.join(OUTPUT_DIR, "美的集团指标趋势图.png")
OUT_杜邦_PNG = os.path.join(OUTPUT_DIR, "美的集团杜邦拆解图.png")

#rcparams是matplotlib的全局设置
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "PingFang SC",
                                   "Noto Sans CJK SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

#读取汇总表
df=pd.read_csv(INPUT_CSV,encoding="utf-8-sig")
df = df.sort_values("年份").reset_index(drop=True)

# 列名取数
def col(names):
    for n in names:
        if n in df.columns:
            return n
    raise KeyError(f"缺少列：{names}，实际列：{df.columns.tolist()}")

c_year = col(["年份"])
c_rev = col(["营业收入(亿元)", "营业收入"])
c_cost = col(["营业成本(亿元)", "营业成本"])
c_gross_margin = col(["毛利率(%)", "毛利率"])
c_np = col(["归母净利润(亿元)", "归属于母公司所有者的净利润"])
c_net_margin = col(["净利率(%)", "净利率"])
c_assets = col(["总资产(亿元)", "资产总计"])
c_debt = col(["总负债(亿元)", "负债合计"])
c_equity = col(["归母权益(亿元)", "归属于母公司股东权益合计"])
c_debt_ratio = col(["资产负债率(%)", "资产负债率"])
c_roe = col(["ROE(%)", "ROE"])

# 金额统一转数值(csv导出后有些是字符串不是数字，难以运算)
for c in [c_rev, c_cost, c_np, c_assets, c_debt, c_equity]:
    df[c] = pd.to_numeric(df[c], errors="coerce") #遇到转失败的直接变成nan程序继续跑


#杜邦三因子拆解
# 净利率= 归属于母公司所有者的净利润 / 营业收入
杜邦=pd.DataFrame()
杜邦["年份"]=df[c_year]
杜邦["营业收入(亿元)"] = df[c_rev].round(2)
杜邦["归母净利润(亿元)"] = df[c_np].round(2)
杜邦["总资产(亿元)"] = df[c_assets].round(2)
杜邦["归母权益(亿元)"] = df[c_equity].round(2)

杜邦["净利率"] = df[c_np] / df[c_rev]                      # 盈利能力
杜邦["总资产周转率(次)"] = df[c_rev] / df[c_assets]        # 运营效率：营收 / 总资产
杜邦["权益乘数"] = df[c_assets] / df[c_equity]             # 财务杠杆：总资产 / 归母权益

# 三因子乘积还原 ROE（小数），再转成百分比
杜邦["ROE_乘积校验(%)"] = (杜邦["净利率"] * 杜邦["总资产周转率(次)"] * 杜邦["权益乘数"]) * 100

# 表内原 ROE：兼容百分比列与小数列两种导出格式
ROE_raw = pd.to_numeric(df[c_roe], errors="coerce")
if ROE_raw.max() <= 1:
    杜邦["表内ROE(%)"] = ROE_raw * 100
else:
    杜邦["表内ROE(%)"] = ROE_raw

# 差异（百分点）：乘积校验 ROE − 表内 ROE，应接近 0
杜邦["校验差异(百分点)"] = (杜邦["ROE_乘积校验(%)"] - 杜邦["表内ROE(%)"]).round(3)

# 展示用百分比列
杜邦["净利率(%)"] = (杜邦["净利率"] * 100).round(2)
杜邦["总资产周转率(次)"] = 杜邦["总资产周转率(次)"].round(3)
杜邦["权益乘数"] = 杜邦["权益乘数"].round(3)
杜邦["ROE_乘积校验(%)"] = 杜邦["ROE_乘积校验(%)"].round(2)
杜邦["表内ROE(%)"] =杜邦["表内ROE(%)"].round(2)

杜邦_out = 杜邦[["年份", "营业收入(亿元)", "归母净利润(亿元)", "总资产(亿元)", "归母权益(亿元)",
               "净利率(%)", "总资产周转率(次)", "权益乘数", "表内ROE(%)",
               "ROE_乘积校验(%)", "校验差异(百分点)"]]

#导出杜邦csv
杜邦_out.to_csv(OUT_杜邦_CSV, index=False, encoding="utf-8-sig")

print("================ 杜邦拆解(2020-2025)=================")
print(杜邦_out.to_string(index=False))
print("\n已导出:", OUT_杜邦_CSV)



#趋势图
x = range(len(df))
fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# 上图：营业收入、归母净利润（柱状，亿元）
图1 = axes[0]
图1.bar([i - 0.2 for i in x], df[c_rev], width=0.4, label="营业收入(亿元)", color="#4C78A8")
图1.bar([i + 0.2 for i in x], df[c_np], width=0.4, label="归母净利润(亿元)", color="#F58518")
图1.set_ylabel("亿元")
图1.set_title("美的集团 2020-2025 营收与归母净利润")
图1.legend(loc="upper left")

for i, v in enumerate(df[c_rev]):
    图1.text(i - 0.2, v + 40, f"{v:.0f}", ha="center", fontsize=8)
for i, v in enumerate(df[c_np]):
    图1.text(i + 0.2, v + 40, f"{v:.0f}", ha="center", fontsize=8)


# 下图：毛利率、净利率、ROE、资产负债率（折线，%）
图2 = axes[1]
line_specs = [(c_gross_margin, "#54A24B", "毛利率"),
    (c_net_margin, "#E45756", "净利率"),
    (c_roe, "#72B7B2", "ROE"),
    (c_debt_ratio, "#B279A2", "资产负债率"),]
for c, color, label in line_specs:
    vals = pd.to_numeric(df[c], errors="coerce")
    if vals.max() <= 1:  # 小数口径 ×100 成百分比
        vals = vals * 100
    图2.plot(x, vals, marker="o", label=label, color=color)

图2.set_ylabel("%")
图2.set_xticks(list(x)) #x刻度线：0，1，2，3...
图2.set_xticklabels(df[c_year])
图2.set_title("盈利能力与资产负债率趋势")
图2.legend(loc="lower right", ncol=2) #图例排成2列
图2.grid(alpha=0.3) #网格线（透明度）

plt.tight_layout() #自动调整画布各间距
plt.savefig(OUT_趋势_PNG, dpi=150, bbox_inches="tight") #保存图片到文件，像素150，自动截掉空白区域
print("已导出趋势图：", OUT_趋势_PNG)




#杜邦拆解图
fig2, axes2 = plt.subplots(2, 2, figsize=(11, 8))

# 左上：净利率走势
axes2[0, 0].plot(x, 杜邦["净利率(%)"], marker="o", color="#E45756")
axes2[0, 0].set_title("净利率（盈利能力）")
axes2[0, 0].set_ylabel("%")
axes2[0, 0].grid(alpha=0.3)

# 右上：总资产周转率走势
axes2[0, 1].plot(x, 杜邦["总资产周转率(次)"], marker="o", color="#54A24B")
axes2[0, 1].set_title("总资产周转率（运营效率，次/年）")
axes2[0, 1].set_ylabel("次")
axes2[0, 1].grid(alpha=0.3)

# 左下：权益乘数走势
axes2[1, 0].plot(x, 杜邦["权益乘数"], marker="o", color="#72B7B2")
axes2[1, 0].set_title("权益乘数（财务杠杆）")
axes2[1, 0].set_ylabel("倍")
axes2[1, 0].grid(alpha=0.3)

# 右下：表内 ROE 与乘积校验 ROE 对照（验证恒等式成立）
axes2[1, 1].plot(x, 杜邦["表内ROE(%)"], marker="o", label="表内 ROE", color="#4C78A8")
axes2[1, 1].plot(x, 杜邦["ROE_乘积校验(%)"], marker="x", linestyle="--",
                 label="三因子乘积 ROE", color="#F58518")
axes2[1, 1].set_title("ROE 对照：恒等式校验")
axes2[1, 1].set_ylabel("%")
axes2[1, 1].set_xticks(list(x))
axes2[1, 1].set_xticklabels(杜邦["年份"])
axes2[1, 1].legend(fontsize=8)
axes2[1, 1].grid(alpha=0.3)


plt.suptitle("美的集团2020-2025杜邦分析拆解", fontsize=13)
plt.tight_layout()
plt.savefig(OUT_杜邦_PNG, dpi=150, bbox_inches="tight")
print("已导出杜邦图：", OUT_杜邦_PNG)

