"""美的集团 2020–2025 财务指标趋势与杜邦拆解图。

版式遵循 figures4papers 科研绘图规范：无上/右轴线、无图例框、
语义配色、比率轴收紧到数据区间、300 dpi PNG 与矢量 PDF。
指标趋势同时写出 PDF 与 PNG，便于在 GitHub 上预览。
本脚本只读写「上市公司财报指标分析」目录，不修改 figures4papers。
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FormatStrFormatter, MaxNLocator

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE",
    "green_3": "#8BCF8B",
    "red_strong": "#B64342",
    "neutral": "#CFCECE",
    "ink": "#272727",
    "muted": "#767676",
    "teal": "#42949E",
    "violet": "#9A4D8E",
}

PUBLICATION_RCPARAMS = {
    "font.family": "sans-serif",
    # 中文标签优先用系统黑体，拉丁字符仍落到 Arial / Helvetica。
    "font.sans-serif": ["Microsoft YaHei", "Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "font.size": 15,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 2,
    "axes.labelsize": 14,
    "axes.titlesize": 15,
    "axes.titleweight": "regular",
    "axes.labelcolor": PALETTE["ink"],
    "axes.edgecolor": PALETTE["ink"],
    "xtick.color": PALETTE["ink"],
    "ytick.color": PALETTE["ink"],
    "xtick.labelsize": 12,
    "ytick.labelsize": 12,
    "legend.frameon": False,
    "axes.unicode_minus": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.facecolor": "white",
}


def find_input_csv(data_dir: Path) -> Path:
    preferred = data_dir / "美的集团2020-2025合并指标.csv"
    if preferred.is_file():
        return preferred
    matches = sorted(data_dir.glob("*合并指标.csv"))
    if len(matches) == 1:
        return matches[0]
    raise FileNotFoundError(
        f"在 {data_dir} 未找到合并指标表，期望 {preferred.name}。"
    )


def load_panel(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig")
    required = [
        "年份",
        "营业收入",
        "营业成本",
        "归属于母公司所有者的净利润",
        "资产总计",
        "负债合计",
        "归属于母公司股东权益合计",
        "经营活动产生的现金流量净额",
    ]
    missing = [name for name in required if name not in df.columns]
    if missing:
        raise KeyError(f"合并指标表缺少列：{missing}")

    out = pd.DataFrame()
    out["年份"] = pd.to_numeric(df["年份"], errors="raise").astype(int)
    for name in required[1:]:
        out[name] = pd.to_numeric(df[name], errors="raise")
    out = out.sort_values("年份").drop_duplicates("年份").reset_index(drop=True)
    if out["年份"].nunique() < 2:
        raise ValueError("至少需要两个会计年度才能画趋势。")

    rev = out["营业收入"]
    profit = out["归属于母公司所有者的净利润"]
    assets = out["资产总计"]
    equity = out["归属于母公司股东权益合计"]
    if (rev <= 0).any() or (assets <= 0).any() or (equity <= 0).any() or (profit == 0).any():
        raise ValueError("营业收入、总资产、归母权益须为正，归母净利润不能为 0。")

    out["毛利率"] = (rev - out["营业成本"]) / rev * 100
    out["净利率"] = profit / rev * 100
    out["资产负债率"] = out["负债合计"] / assets * 100
    out["ROE"] = profit / equity * 100
    out["现金流匹配"] = out["经营活动产生的现金流量净额"] / profit
    out["总资产周转率"] = rev / assets
    out["权益乘数"] = assets / equity
    return out


def apply_publication_style() -> None:
    plt.rcParams.update(PUBLICATION_RCPARAMS)


def style_axis(ax: plt.Axes) -> None:
    ax.tick_params(width=2, length=5, direction="out")
    ax.spines["left"].set_linewidth(2)
    ax.spines["bottom"].set_linewidth(2)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, min_n_ticks=4))
    ax.grid(False)


def set_year_axis(ax: plt.Axes, years: list[int]) -> None:
    ax.set_xticks(years)
    ax.set_xticklabels([str(year) for year in years])
    ax.set_xlim(years[0] - 0.55, years[-1] + 0.55)


def headroom(ax: plt.Axes, fraction: float = 0.22) -> None:
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, lo + (hi - lo) * (1 + fraction))


def annotate_points(ax: plt.Axes, years: list[int], values: list[float], fmt: str) -> None:
    lo, hi = ax.get_ylim()
    offset = (hi - lo) * 0.035
    for year, value in zip(years, values):
        ax.text(
            year,
            value + offset,
            format(value, fmt),
            ha="center",
            va="bottom",
            fontsize=11,
            color=PALETTE["ink"],
        )


def tight_limits(values: pd.Series, pad_ratio: float = 0.55) -> tuple[float, float]:
    lo = float(values.min())
    hi = float(values.max())
    span = hi - lo
    if span == 0:
        span = abs(hi) * 0.08 or 1.0
    return lo - span * pad_ratio, hi + span * 0.25


def draw_bars(ax: plt.Axes, years: list[int], values: pd.Series, color: str, title: str, ylabel: str, fmt: str) -> None:
    series = values.astype(float)
    ax.bar(
        years,
        series,
        width=0.62,
        color=color,
        edgecolor="black",
        linewidth=1.5,
        zorder=2,
    )
    ax.set_ylim(0, float(series.max()) * 1.02)
    set_year_axis(ax, years)
    annotate_points(ax, years, series.tolist(), fmt)
    headroom(ax, 0.20)
    ax.set_title(title, pad=8, color=PALETTE["ink"])
    ax.set_ylabel(ylabel)
    style_axis(ax)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.0f"))


def draw_line(
    ax: plt.Axes,
    years: list[int],
    values: pd.Series,
    color: str,
    title: str,
    ylabel: str,
    fmt: str,
    y_from_zero: bool = False,
    y_formatter: str = "%.1f",
    hline: float | None = None,
) -> None:
    series = values.astype(float)
    ax.plot(
        years,
        series,
        color=color,
        linewidth=2.4,
        marker="o",
        markersize=7,
        markerfacecolor="white",
        markeredgecolor=color,
        markeredgewidth=2.0,
        zorder=3,
    )
    if y_from_zero:
        ax.set_ylim(0, float(series.max()) * 1.02)
    else:
        ax.set_ylim(*tight_limits(series))
    if hline is not None:
        ax.axhline(hline, color=PALETTE["muted"], linewidth=1.2, linestyle=(0, (4, 3)), zorder=1)
    set_year_axis(ax, years)
    annotate_points(ax, years, series.tolist(), fmt)
    headroom(ax, 0.20)
    ax.set_title(title, pad=8, color=PALETTE["ink"])
    ax.set_ylabel(ylabel)
    style_axis(ax)
    ax.yaxis.set_major_formatter(FormatStrFormatter(y_formatter))


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.012, 0.012, text, ha="left", va="bottom", fontsize=10, color=PALETTE["muted"])


def plot_indicator_trends(panel: pd.DataFrame, out_path: Path) -> None:
    years = panel["年份"].tolist()
    fig = plt.figure(figsize=(16.8, 8.6))
    grid = fig.add_gridspec(2, 12)
    slots = [
        grid[0, 0:4],
        grid[0, 4:8],
        grid[0, 8:12],
        grid[1, 0:3],
        grid[1, 3:6],
        grid[1, 6:9],
        grid[1, 9:12],
    ]
    axes = [fig.add_subplot(slot) for slot in slots]

    draw_bars(axes[0], years, panel["营业收入"], PALETTE["blue_main"], "营业收入", "亿元", ".0f")
    draw_bars(
        axes[1],
        years,
        panel["归属于母公司所有者的净利润"],
        PALETTE["blue_secondary"],
        "归母净利润",
        "亿元",
        ".0f",
    )
    draw_line(
        axes[2],
        years,
        panel["现金流匹配"],
        PALETTE["violet"],
        "现金流匹配",
        "倍",
        ".2f",
        y_from_zero=True,
        y_formatter="%.1f",
        hline=1.0,
    )
    draw_line(axes[3], years, panel["毛利率"], PALETTE["teal"], "毛利率", "%", ".1f")
    draw_line(axes[4], years, panel["净利率"], PALETTE["blue_main"], "净利率", "%", ".1f")
    draw_line(axes[5], years, panel["ROE"], PALETTE["blue_secondary"], "ROE", "%", ".1f")
    draw_line(axes[6], years, panel["资产负债率"], PALETTE["red_strong"], "资产负债率", "%", ".1f", y_formatter="%.0f")

    fig.suptitle("美的集团 2020–2025 财务指标趋势", fontsize=18, color=PALETTE["ink"], y=0.985)
    add_footer(fig, "金额为亿元。净利率、ROE 为归母口径。现金流匹配 = 经营活动现金流量净额 / 归母净利润，虚线为 1 倍。")
    fig.tight_layout(pad=1.15, rect=(0, 0.03, 1, 0.95))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, format="pdf")
    fig.savefig(out_path.with_suffix(".png"), dpi=300)
    plt.close(fig)


def plot_dupont(panel: pd.DataFrame, out_path: Path) -> None:
    years = panel["年份"].tolist()
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 8.2))
    specs = [
        (axes[0, 0], "ROE", panel["ROE"], PALETTE["blue_main"], "%", ".1f", "%.1f"),
        (axes[0, 1], "净利率", panel["净利率"], PALETTE["teal"], "%", ".1f", "%.1f"),
        (axes[1, 0], "总资产周转率", panel["总资产周转率"], PALETTE["blue_secondary"], "次", ".2f", "%.2f"),
        (axes[1, 1], "权益乘数", panel["权益乘数"], PALETTE["red_strong"], "倍", ".2f", "%.2f"),
    ]
    for ax, title, values, color, ylabel, fmt, y_formatter in specs:
        draw_line(ax, years, values, color, title, ylabel, fmt, y_formatter=y_formatter)

    fig.suptitle("美的集团 2020–2025 杜邦三因子拆解", fontsize=18, color=PALETTE["ink"], y=0.985)
    add_footer(fig, "ROE = 净利率 × 总资产周转率 × 权益乘数。净利率与 ROE 为归母口径，周转率 = 营业收入 / 总资产，权益乘数 = 总资产 / 归母权益。")
    fig.tight_layout(pad=1.6, rect=(0, 0.035, 1, 0.95))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    apply_publication_style()
    panel = load_panel(find_input_csv(DATA_DIR))
    identity = panel["净利率"] / 100 * panel["总资产周转率"] * panel["权益乘数"] * 100
    max_gap = float((identity - panel["ROE"]).abs().max())
    if max_gap > 1e-6:
        raise AssertionError(f"杜邦恒等式不成立，最大偏差 {max_gap:.6f} 个百分点。")

    trend_path = OUTPUT_DIR / "指标_trend.pdf"
    trend_png_path = trend_path.with_suffix(".png")
    dupont_path = OUTPUT_DIR / "dupont_拆解.png"
    plot_indicator_trends(panel, trend_path)
    plot_dupont(panel, dupont_path)
    print(f"已导出 {trend_path}")
    print(f"已导出 {trend_png_path}")
    print(f"已导出 {dupont_path}")


if __name__ == "__main__":
    main()
