#!/usr/bin/env python3
"""
买点系统分析 — 基于无情操盘手 B1/B2/B3/B砖 四种买点扫描
用法: python buy_point_analysis.py <股票代码> [K线根数]
"""
import sys
import json
import os

# ── 指标计算 ──

def ema(values, period):
    """指数移动平均"""
    out = [0.0] * len(values)
    k = 2 / (period + 1)
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out

def dema(values, period):
    """双重EMA: DEMA = EMA(EMA(close, n), n)"""
    return ema(ema(values, period), period)

def sma(values, period):
    """简单移动平均"""
    out = [0.0] * len(values)
    for i in range(len(values)):
        if i < period - 1:
            out[i] = sum(values[:i + 1]) / (i + 1)
        else:
            out[i] = sum(values[i - period + 1: i + 1]) / period
    return out

def sma_weighted(values, period, weight=1.0):
    """加权移动平均 (用于KDJ, alpha=1/period)"""
    out = [0.0] * len(values)
    alpha = weight / period
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = alpha * values[i] + (1 - alpha) * out[i - 1]
    return out

def calc_white_line(closes):
    """白线 = DEMA10 = EMA(EMA(close, 10), 10)"""
    return dema(closes, 10)

def calc_yellow_line(closes):
    """黄线 = quad-MA = (MA14 + MA28 + MA57 + MA114) / 4"""
    ma14 = sma(closes, 14)
    ma28 = sma(closes, 28)
    ma57 = sma(closes, 57)
    ma114 = sma(closes, 114)
    return [(ma14[i] + ma28[i] + ma57[i] + ma114[i]) / 4 for i in range(len(closes))]

def calc_kdj(klines, n=9):
    """KDJ指标 (9,3,3)"""
    rsv = [50.0] * len(klines)
    for i in range(n - 1, len(klines)):
        high_n = max(k["high"] for k in klines[i - n + 1: i + 1])
        low_n = min(k["low"] for k in klines[i - n + 1: i + 1])
        if high_n != low_n:
            rsv[i] = (klines[i]["close"] - low_n) / (high_n - low_n) * 100
        else:
            rsv[i] = 50.0

    k_val = sma_weighted(rsv, 3, 1.0)
    d_val = sma_weighted(k_val, 3, 1.0)
    j_val = [3 * k_val[i] - 2 * d_val[i] for i in range(len(k_val))]
    return {"k": k_val, "d": d_val, "j": j_val, "rsv": rsv}

def calc_bricks(closes):
    """砖柱体系: 砖 = (DIF - DEA) × 2, 其中 DIF = 白线 - 黄线, DEA = EMA(DIF, 9)"""
    white = calc_white_line(closes)
    yellow = calc_yellow_line(closes)
    dif = [white[i] - yellow[i] for i in range(len(closes))]
    dea = ema(dif, 9)
    brick = [(dif[i] - dea[i]) * 2 for i in range(len(dif))]

    colors = []
    for i in range(len(brick)):
        if i == 0:
            colors.append("init")
        elif brick[i] > 0 and brick[i] > brick[i - 1]:
            colors.append("红")
        elif brick[i] > 0 and brick[i] <= brick[i - 1]:
            colors.append("黄")
        elif brick[i] < 0 and brick[i] < brick[i - 1]:
            colors.append("绿")
        elif brick[i] < 0 and brick[i] >= brick[i - 1]:
            colors.append("蓝")
        else:
            colors.append("平")

    return {"white": white, "yellow": yellow, "dif": dif, "dea": dea, "brick": brick, "color": colors}


# ── 买点扫描 ──

def entity_pct(k):
    """阳线实体百分比 (close-open)/open * 100"""
    if k["open"] == 0:
        return 0
    return (k["close"] - k["open"]) / k["open"] * 100


def find_buy_points(klines, closes, white, yellow, kdj, bricks):
    """扫描 B1/B2/B3/B砖 四种买点"""
    results = []

    # ── B1 买点 ──
    b1_signals = []
    for i in range(len(klines)):
        k = klines[i]
        cond1 = k["close"] >= yellow[i] * 0.97  # 黄线附近
        cond2 = kdj["j"][i] < 15  # J值超卖
        if cond1 and cond2:
            b1_signals.append(i)

    if b1_signals:
        b1_list = []
        for idx in b1_signals:
            k = klines[idx]
            b1_list.append({
                "date": k["date"],
                "close": k["close"],
                "yellow": round(yellow[idx], 2),
                "j": round(kdj["j"][idx], 1),
                "stop_loss": k["low"],
            })
        results.append({"type": "B1", "count": len(b1_list), "signals": b1_list})

    # ── B2 买点 (B1之后第一根实体≥3%的中长阳) ──
    b2_signals = []
    if b1_signals:
        for b1_idx in b1_signals:
            for i in range(b1_idx + 1, len(klines)):
                k = klines[i]
                if entity_pct(k) >= 3 and k["close"] > k["open"]:
                    b2_signals.append({
                        "date": k["date"],
                        "close": k["close"],
                        "entity_pct": round(entity_pct(k), 2),
                        "volume": int(k["volume"]),
                        "b1_date": klines[b1_idx]["date"],
                        "stop_loss": k["low"],
                    })
                    break  # 只取B1之后的第一根
        if b2_signals:
            results.append({"type": "B2", "count": len(b2_signals), "signals": b2_signals})

    # ── B3 买点 (B2之后第一根小阳 + 缩量≤B2的1/4) ──
    b3_signals = []
    for b2 in b2_signals:
        b2_date = b2["date"]
        b2_vol = b2["volume"]
        # 找到B2对应的索引
        b2_idx = next((i for i, k in enumerate(klines) if k["date"] == b2_date), None)
        if b2_idx is None:
            continue
        found = False
        for i in range(b2_idx + 1, len(klines)):
            k = klines[i]
            if k["close"] > k["open"] and k["volume"] <= b2_vol * 0.25:
                b3_signals.append({
                    "date": k["date"],
                    "close": k["close"],
                    "volume": int(k["volume"]),
                    "vol_ratio": round(k["volume"] / b2_vol, 2),
                    "b2_date": b2_date,
                })
                found = True
                break
        if found:
            continue
    if b3_signals:
        results.append({"type": "B3", "count": len(b3_signals), "signals": b3_signals})

    # ── B砖 买点 (连续3-4绿砖 → 过渡 → 黄砖 + B2) ──
    b_brick_signals = []
    colors = bricks["color"]
    i = 0
    while i < len(klines):
        # 找连续绿砖段
        if colors[i] != "绿":
            i += 1
            continue
        green_start = i
        while i < len(klines) and colors[i] == "绿":
            i += 1
        green_count = i - green_start
        if green_count < 3 or green_count > 4:
            continue

        # 绿砖后找过渡(蓝/红) 并最终到黄砖
        trans_start = i
        b2_found_in_trans = None
        while i < len(klines) and colors[i] in ("蓝", "红"):
            if b2_found_in_trans is None:
                k = klines[i]
                if entity_pct(k) >= 3 and k["close"] > k["open"]:
                    b2_found_in_trans = {
                        "date": k["date"],
                        "close": k["close"],
                        "entity_pct": round(entity_pct(k), 2),
                        "stop_loss": k["low"],
                    }
            i += 1

        # 过渡后需要出现黄砖
        if i >= len(klines):
            break
        if colors[i] == "黄":
            yellow_idx = i
            k = klines[yellow_idx]
            # 检查过渡期是否有B2
            has_b2 = b2_found_in_trans is not None
            # 或者在黄砖日当天找B2
            if not has_b2:
                for j in range(trans_start, yellow_idx + 1):
                    kj = klines[j]
                    if entity_pct(kj) >= 3 and kj["close"] > kj["open"]:
                        has_b2 = True
                        b2_found_in_trans = {
                            "date": kj["date"],
                            "close": kj["close"],
                            "entity_pct": round(entity_pct(kj), 2),
                            "stop_loss": kj["low"],
                        }
                        break

            b_brick_signals.append({
                "green_range": f"{klines[green_start]['date']} ~ {klines[green_start + green_count - 1]['date']} ({green_count}根绿砖)",
                "yellow_date": k["date"],
                "entry_price": k["close"],
                "b2_in_transition": b2_found_in_trans is not None,
                "b2_detail": b2_found_in_trans,
                "stop_loss": b2_found_in_trans["stop_loss"] if b2_found_in_trans else k["low"],
            })
        i += 1

    if b_brick_signals:
        results.append({"type": "B砖", "count": len(b_brick_signals), "signals": b_brick_signals})

    return results


def main():
    if len(sys.argv) < 2:
        print("用法: python buy_point_analysis.py <股票代码>")
        sys.exit(1)

    code = sys.argv[1].strip()

    # 尝试读取已保存的JSON数据
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, "data", f"{code}_day_wave.json")

    if not os.path.exists(data_file):
        print(f"数据文件不存在: {data_file}")
        print("请先运行: python fetch_wave_data.py {code}")
        sys.exit(1)

    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    name = data["name"]
    klines = data["klines"]
    closes = [k["close"] for k in klines]
    print(f"\n{'═' * 72}")
    print(f"  {name}（{code}）买点系统分析  {len(klines)}根K线")
    print(f"  数据范围: {klines[0]['date']} ~ {klines[-1]['date']}")
    print(f"{'═' * 72}")

    # 计算指标
    bricks_data = calc_bricks(closes)
    kdj_data = calc_kdj(klines)
    white = bricks_data["white"]
    yellow = bricks_data["yellow"]

    # 最新数据
    latest = klines[-1]
    print(f"\n【最新行情】{latest['date']}")
    print(f"  收盘: {latest['close']:.2f}  白线: {white[-1]:.2f}  黄线: {yellow[-1]:.2f}")
    print(f"  KDJ → K: {kdj_data['k'][-1]:.1f}  D: {kdj_data['d'][-1]:.1f}  J: {kdj_data['j'][-1]:.1f}")
    print(f"  砖柱: {bricks_data['color'][-1]}砖  值: {bricks_data['brick'][-1]:.4f}")

    # 持仓位置判断
    pos = ""
    if latest["close"] > white[-1] > yellow[-1]:
        pos = "价格>白线>黄线（强势多头）"
    elif white[-1] > latest["close"] > yellow[-1]:
        pos = "白线>价格>黄线（夹心，减仓观望）"
    else:
        pos = "价格跌破黄线（空头/清仓区）"
    print(f"  位置: {pos}")

    # 扫描买点
    results = find_buy_points(klines, closes, white, yellow, kdj_data, bricks_data)

    print(f"\n{'─' * 72}")
    print("  买点信号扫描结果")
    print(f"{'─' * 72}")

    for r in results:
        print(f"\n{'█' * 40}")
        print(f"  【{r['type']} 买点】共 {r['count']} 次")
        print(f"{'█' * 40}")
        for s in r["signals"]:
            if r["type"] == "B1":
                print(f"  -> {s['date']} | 收盘:{s['close']:.2f} | 黄线:{s['yellow']:.2f} | J:{s['j']:.1f} | 止损:{s['stop_loss']:.2f}")
            elif r["type"] == "B2":
                print(f"  -> {s['date']} | 收盘:{s['close']:.2f} | 实体:+{s['entity_pct']:.1f}% | 量:{s['volume']:,} | B1日:{s['b1_date']} | 止损:{s['stop_loss']:.2f}")
            elif r["type"] == "B3":
                print(f"  -> {s['date']} | 收盘:{s['close']:.2f} | 量:{s['volume']:,}({s['vol_ratio']}×B2) | B2日:{s['b2_date']}")
            elif r["type"] == "B砖":
                b2_info = f" B2确认:{s['b2_detail']['date']}(+{s['b2_detail']['entity_pct']:.1f}%)" if s['b2_detail'] else " 无B2"
                print(f"  -> 绿砖:{s['green_range']} => 黄砖日:{s['yellow_date']} | 入场:{s['entry_price']:.2f} |{b2_info} | 止损:{s['stop_loss']:.2f}")

    if not results:
        print("\n  近一年内未发现任何买点信号")

    print(f"\n{'═' * 72}\n")


if __name__ == "__main__":
    main()
