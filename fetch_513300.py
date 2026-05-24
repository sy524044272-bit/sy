import subprocess
import json
import pandas as pd
from datetime import datetime
import os
import time
import urllib.parse

CURL_BASE = ["curl", "-4", "-s", "--connect-timeout", "15"]


def curl_json(url, extra_headers=None):
    """用curl -4获取JSON数据"""
    cmd = list(CURL_BASE)
    cmd += ["-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"]
    if extra_headers:
        for h in extra_headers:
            cmd += ["-H", h]
    cmd.append(url)
    result = subprocess.run(cmd, capture_output=True, timeout=30)
    return json.loads(result.stdout.decode("utf-8"))


def fetch_kline_tencent(code="sh513300", start="2025-01-01", end=None):
    """通过腾讯API获取ETF日K线"""
    if end is None:
        end = datetime.now().strftime("%Y-%m-%d")

    # 腾讯K线API格式: code,day,start,end,count,adjust
    param = f"{code},day,{start},{end},500,qfq"
    url = f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={param}"

    data = curl_json(url)
    klines = data["data"][code].get("qfqday", []) or data["data"][code].get("day", [])

    records = []
    for k in klines:
        records.append({
            "日期": k[0],
            "开盘价": float(k[1]),
            "收盘价": float(k[2]),
            "最高价": float(k[3]),
            "最低价": float(k[4]),
            "成交量": int(float(k[5])),
        })

    return pd.DataFrame(records)


def fetch_nav_eastmoney(fund_code="513300", start="2025-01-01", end=None):
    """通过东方财富API获取基金净值"""
    if end is None:
        end = datetime.now().strftime("%Y-%m-%d")

    base_url = "https://api.fund.eastmoney.com/f10/lsjz"
    all_items = []
    page = 1
    total_count = None

    while True:
        params = {
            "fundCode": fund_code,
            "pageIndex": str(page),
            "pageSize": "100",
            "startDate": start,
            "endDate": end,
        }
        url = base_url + "?" + urllib.parse.urlencode(params)
        data = curl_json(url, extra_headers=["Referer: https://fundf10.eastmoney.com/"])

        if not data.get("Data") or not data["Data"].get("LSJZList"):
            break

        items = data["Data"]["LSJZList"]
        all_items.extend(items)

        # TotalCount在顶层，API可能限制实际返回条数(如20条)
        if total_count is None:
            total_count = data.get("TotalCount", 0)

        if len(all_items) >= total_count or len(items) == 0:
            break
        page += 1
        time.sleep(0.3)

    records = []
    for item in all_items:
        records.append({
            "日期": item["FSRQ"],
            "单位净值": float(item["DWJZ"]),
            "累计净值": float(item["LJJZ"]),
            "净值增长率": float(item["JZZZL"]) if item["JZZZL"] else 0.0,
        })

    return pd.DataFrame(records)


def main():
    print("正在获取K线数据（腾讯API）...")
    df_kline = fetch_kline_tencent()
    print(f"  获取到 {len(df_kline)} 条K线记录")

    print("正在获取净值数据（东方财富API）...")
    time.sleep(0.5)
    df_nav = fetch_nav_eastmoney()
    print(f"  获取到 {len(df_nav)} 条净值记录")

    # 合并数据
    df = pd.merge(df_kline, df_nav, on="日期", how="inner")
    print(f"  合并后共 {len(df)} 条记录")

    # 计算溢价率 = (收盘价 / 单位净值 - 1) * 100%
    df["溢价率(%)"] = ((df["收盘价"] / df["单位净值"]) - 1) * 100
    df["溢价率(%)"] = df["溢价率(%)"].round(2)

    # 整理列顺序
    df = df[[
        "日期", "收盘价", "开盘价", "最高价", "最低价",
        "单位净值", "累计净值", "溢价率(%)",
        "净值增长率", "成交量"
    ]]

    # 按日期排序
    df = df.sort_values("日期").reset_index(drop=True)

    # 输出到桌面
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    filename = f"513300_纳斯达克ETF_{datetime.now().strftime('%Y%m%d')}.xlsx"
    filepath = os.path.join(desktop, filename)

    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="513300行情", index=False)

    print(f"\n数据已导出到: {filepath}")
    print(f"\n数据概览:")
    print(f"  日期范围: {df['日期'].min()} ~ {df['日期'].max()}")
    print(f"  收盘价范围: {df['收盘价'].min():.3f} ~ {df['收盘价'].max():.3f}")
    print(f"  溢价率范围: {df['溢价率(%)'].min():.2f}% ~ {df['溢价率(%)'].max():.2f}%")
    print(f"\n前5条预览:")
    print(df.head().to_string(index=False))
    print(f"\n后5条预览:")
    print(df.tail().to_string(index=False))


if __name__ == "__main__":
    main()
