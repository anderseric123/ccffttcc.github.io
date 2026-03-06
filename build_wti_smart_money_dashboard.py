from __future__ import annotations

import json
from pathlib import Path

import build_comex_gold_cftc_dashboard as base


WORKDIR = Path("/Users/anders/Documents/Playground")
POSITIONS_PATH = Path("/Users/anders/Desktop/CL.NYM CFTC持仓(1).xlsx")
PRICE_PATH = Path("/Users/anders/Downloads/CL00.NYM.xlsx")
OUTPUT_PATH = WORKDIR / "wti-smart-money-crowding.html"


GOLD_STATUS_BRIEF = (
    "自 2026 年 1 月以来，黄金价格继续走强，但 COT 非商业净头寸占比的 156 周滚动分位却持续回落，显示主流投机资金的多头拥挤度正在下降。"
    "这意味着，本轮金价上行并非由“越涨越挤”的投机一致性持续强化所推动，而更像是在前期部分拥挤仓位消化后，价格仍维持强势，反映出黄金上涨逻辑具备一定韧性。"
    "需要注意的是，拥挤度下行与价格走强的背离，也表明当前行情的驱动结构正在变化，后续走势对非投机性买盘与宏观主线的依赖可能上升。"
)


def format_price(value: float) -> str:
    return f"{value:.2f}"


def format_percent(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def format_date(value: str) -> str:
    year, month, day = value.split("-")
    return f"{int(year)}年{int(month)}月{int(day)}日"


def build_status_brief(payload: dict) -> str:
    series = payload["series"]
    current = payload["stats"]["current"]
    year_start = f"{current['date'][:4]}-01-01"
    recent = [item for item in series if item["date"] >= year_start]
    if len(recent) < 2:
        recent = series[-8:]

    start = recent[0]
    current_percentile = current["percentile"] or 0
    start_percentile = start["percentile"] or 0
    price_up = current["price"] > start["price"]

    if start_percentile < 0.10 and current_percentile > start_percentile and price_up:
        return (
            f"自{format_date(start['date'])}以来，WTI油价自{format_price(start['price'])}美元回升至{format_price(current['price'])}美元，"
            f"同期COT非商业净头寸占比的156周滚动分位从{format_percent(start_percentile)}升至{format_percent(current_percentile)}，"
            f"显示此前高度集中的空头拥挤正在明显修复。这意味着，本轮油价上行并不只是短线反弹，而是伴随着投机资金从极低配状态回补，"
            f"市场对原油的悲观一致预期正在退潮。与此同时，当前拥挤度已经脱离空头极端区，但尚未进入多头一致性高位，"
            f"叠加价格站上20周均线并突破近8周高点，说明WTI更接近修复后的强势扩张阶段，而不是新的多头拥挤行情。"
        )

    if current_percentile > start_percentile and price_up:
        return (
            f"自{format_date(start['date'])}以来，WTI油价从{format_price(start['price'])}美元上行至{format_price(current['price'])}美元，"
            f"非商业净头寸占比的156周滚动分位也从{format_percent(start_percentile)}升至{format_percent(current_percentile)}。"
            f"这说明原油上涨不仅体现在价格端，也伴随着主流投机资金仓位修复与一致性增强。当前拥挤度仍未进入极端高位，"
            f"意味着这轮上行更像是趋势修复后的扩张，而不是已经进入过度拥挤的尾段。"
        )

    if current_percentile < start_percentile and price_up:
        return (
            f"自{format_date(start['date'])}以来，WTI油价维持走强，但非商业净头寸占比的156周滚动分位从{format_percent(start_percentile)}"
            f"回落至{format_percent(current_percentile)}。这说明油价上行并非由投机一致性持续强化推动，而更像是在前期拥挤仓位消化后，"
            f"价格仍保持韧性。后续走势对基本面改善、库存预期与宏观风险偏好的依赖可能上升。"
        )

    return (
        f"截至{format_date(current['date'])}，WTI油价报{format_price(current['price'])}美元，非商业净头寸占比的156周滚动分位约为"
        f"{format_percent(current_percentile)}。当前拥挤度处于{current['stateLabel']}，说明主流投机资金并未出现新的极端一致性，"
        f"行情更适合结合价格趋势与4周持仓变化继续观察。"
    )


def build_template(payload: dict) -> str:
    template = base.TEMPLATE
    status_brief = build_status_brief(payload)

    replacements = [
        ("黄金聪明钱拥挤度", "WTI原油聪明钱拥挤度"),
        ("该指标通过追踪 COT 非商业持仓，观察主流投机资金在黄金上的拥挤程度。它不是预测涨跌，而是判断主流资金在黄金上是否过度一致。",
         "该指标通过追踪 COT 非商业持仓，观察主流投机资金在WTI原油上的拥挤程度。它不是预测涨跌，而是判断主流资金在WTI原油上是否过度一致。"),
        ("主图用金价折线和非商业净头寸柱状图展示资金方向；下方副图显示净头寸占总持仓比的 156 周滚动分位，并标出 97.5 / 90 / 10 / 2.5 四道关键阈值。",
         "主图用油价折线和非商业净头寸柱状图展示资金方向；下方副图显示净头寸占总持仓比的 156 周滚动分位，并标出 97.5 / 90 / 10 / 2.5 四道关键阈值。"),
        (GOLD_STATUS_BRIEF, status_brief),
        ("<div class=\"metric-label\">金价</div>", "<div class=\"metric-label\">油价</div>"),
        ("<th>金价</th>", "<th>油价</th>"),
        ("当前 COMEX 黄金", "当前 NYMEX WTI原油"),
        ("COMEX黄金收盘价", "WTI原油连续收盘价"),
        ("COMEX黄金", "WTI原油"),
        ("<span>金价</span>", "<span>油价</span>"),
        ("黄金上的主流投机资金并未出现极端一致性", "WTI原油上的主流投机资金并未出现极端一致性"),
        ("主流资金在黄金上的多头一致性较强", "主流资金在WTI原油上的多头一致性较强"),
        ("黄金上的", "WTI原油上的"),
        ("金价", "油价"),
    ]

    for old, new in replacements:
        template = template.replace(old, new)

    return template


def main() -> None:
    base.POSITIONS_PATH = POSITIONS_PATH
    base.PRICE_PATH = PRICE_PATH
    base.OUTPUT_PATH = OUTPUT_PATH

    payload = base.build_payload()
    payload["meta"]["title"] = "WTI原油聪明钱拥挤度"

    original_template = base.TEMPLATE
    try:
        base.TEMPLATE = build_template(payload)
        html = base.build_html(payload)
    finally:
        base.TEMPLATE = original_template

    OUTPUT_PATH.write_text(html, encoding="utf-8")
    print(json.dumps(
        {
            "output": str(OUTPUT_PATH),
            "currentDate": payload["stats"]["current"]["date"],
            "currentState": payload["stats"]["current"]["stateLabel"],
            "currentSignal": payload["stats"]["current"]["signalLabel"],
        },
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
