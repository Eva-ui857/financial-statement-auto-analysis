import akshare as ak
import pandas as pd

stock_code = "sz000333"
利润表 = ak.stock_financial_report_sina(symbol=stock_code, indicator="利润表")

print("利润表形状：", 利润表.shape)
print("前 5 行：")
print(利润表.head())

print(f"利润表字段：",利润表.columns.tolist())

资产负债表 = ak.stock_financial_report_sina(symbol=stock_code, indicator="资产负债表")
现金流量表 = ak.stock_financial_report_sina(symbol=stock_code, indicator="现金流量表")

print(f"资产负债表表字段：",资产负债表.columns.tolist())
print(f"现金流量表表字段：",现金流量表.columns.tolist())

print("资产负债表形状：", 资产负债表.shape)
print("前 5 行：")
print(资产负债表.head())
print("现金流量表形状：", 现金流量表.shape)
print("前 5 行：")
print(现金流量表.head())

# 利润表：日期 + 收入成本 + 利润
利润表_selected = 利润表[["报告日", "营业收入", "营业成本", "营业利润","净利润", "归属于母公司所有者的净利润"]]

# 资产负债表：日期 + 资产负债权益
资产负债表_selected = 资产负债表[["报告日", "资产总计", "负债合计","所有者权益(或股东权益)合计", "归属于母公司股东权益合计"]]

# 现金流量表：日期 + 三类现金流净额
现金流量表_selected = 现金流量表[["报告日", "经营活动产生的现金流量净额","投资活动产生的现金流量净额", "筹资活动产生的现金流量净额"]]

# 去除报告日两端的空格
利润表["报告日"] = 利润表["报告日"].str.strip()
资产负债表["报告日"] = 资产负债表["报告日"].str.strip()
现金流量表["报告日"] = 现金流量表["报告日"].str.strip()

# 筛选年报：报告期以 12-31 结尾
利润表_selected = 利润表[利润表["报告日"].astype(str).str.endswith("1231")]
资产负债表_selected = 资产负债表[资产负债表["报告日"].astype(str).str.endswith("1231")]
现金流量表_selected = 现金流量表[现金流量表["报告日"].astype(str).str.endswith("1231")]

# 按报告期排序
利润表_selected =利润表_selected.sort_values(by="报告日",ascending=False)
资产负债表_selected =资产负债表_selected.sort_values(by="报告日",ascending=False)
现金流量表_selected =现金流量表_selected.sort_values(by="报告日",ascending=False)


#导出CSV
利润表_selected.to_csv("output/美的集团利润表_selected.csv",index=False,encoding="utf-8-sig")
资产负债表_selected.to_csv("output/美的集团资产负债表_selected.csv",index=False,encoding="utf-8-sig")
现金流量表_selected.to_csv("output/美的集团现金流量表_selected.csv",index=False,encoding="utf-8-sig")

print("数据导出完成")



# 代码调试！！！

# 先复核原始报表有哪些日期
print("===== 原始利润表所有报告日 =====")
print(利润表["报告日"].unique())

print("===== 筛选后行数 =====")
print("利润表：", len(利润表_selected))
print("资产负债表：", len(资产负债表_selected))
print("现金流量表：", len(现金流量表_selected))

print("===== 筛选后的内容 =====")
print(利润表_selected[["报告日"]])

# 兜底：直接读已经导出的 CSV，不依赖前面的变量
import pandas as pd
df_check = pd.read_csv("美的集团利润表_selected.csv")
print("===== 从 CSV 读回来检查 =====")
print(df_check)

