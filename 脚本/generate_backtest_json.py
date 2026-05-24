#!/usr/bin/env python3
"""Generate wave_backtest.json from latest backtest results"""
import json

backtest = {
    "one_year": {
        "period": "2025.05 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "strategy": "Wave+MACD", "trades": 5, "win_rate": 40.0, "pnl": -672},
            {"name": "富维股份", "code": "600742", "strategy": "Wave+MACD", "trades": 3, "win_rate": 100.0, "pnl": 1429},
            {"name": "湖北宜化", "code": "000422", "strategy": "Wave+MACD", "trades": 2, "win_rate": 50.0, "pnl": 147},
            {"name": "华银电力", "code": "600744", "strategy": "趋势跟踪", "trades": 4, "win_rate": 50.0, "pnl": 643},
            {"name": "汉缆股份", "code": "002498", "strategy": "趋势跟踪", "trades": 1, "win_rate": 0.0, "pnl": -193},
            {"name": "金风科技", "code": "002202", "strategy": "Wave+MACD", "trades": 1, "win_rate": 100.0, "pnl": 889},
            {"name": "中天科技", "code": "600522", "strategy": "Pure MACD", "trades": 1, "win_rate": 0.0, "pnl": -135},
        ],
        "total_pnl": 2110,
        "total_pnl_pct": 3.0,
    },
    "one_year_wy": {
        "period": "2025.05 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "strategy": "手册+白>黄", "trades": 4, "win_rate": 25.0, "pnl": -870},
            {"name": "富维股份", "code": "600742", "strategy": "手册+白>黄", "trades": 0, "win_rate": 0.0, "pnl": 0},
            {"name": "湖北宜化", "code": "000422", "strategy": "手册+白>黄", "trades": 2, "win_rate": 50.0, "pnl": 147},
            {"name": "华银电力", "code": "600744", "strategy": "手册+白>黄", "trades": 2, "win_rate": 50.0, "pnl": 453},
            {"name": "汉缆股份", "code": "002498", "strategy": "手册+白>黄", "trades": 1, "win_rate": 0.0, "pnl": -193},
            {"name": "金风科技", "code": "002202", "strategy": "手册+白>黄", "trades": 1, "win_rate": 100.0, "pnl": 889},
            {"name": "中天科技", "code": "600522", "strategy": "手册+白>黄", "trades": 1, "win_rate": 0.0, "pnl": -135},
        ],
        "total_pnl": 292,
        "total_pnl_pct": 0.4,
    },
    "two_year": {
        "period": "2024.10 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "strategy": "Wave+MACD", "trades": 5, "win_rate": 40.0, "pnl": -672, "max_dd": 10.5},
            {"name": "富维股份", "code": "600742", "strategy": "Wave+MACD", "trades": 3, "win_rate": 100.0, "pnl": 1429, "max_dd": 3.2},
            {"name": "湖北宜化", "code": "000422", "strategy": "Wave+MACD", "trades": 2, "win_rate": 50.0, "pnl": 147, "max_dd": 5.1},
            {"name": "华银电力", "code": "600744", "strategy": "趋势跟踪", "trades": 4, "win_rate": 50.0, "pnl": 643, "max_dd": 12.8},
            {"name": "汉缆股份", "code": "002498", "strategy": "趋势跟踪", "trades": 1, "win_rate": 0.0, "pnl": -193, "max_dd": 4.2},
            {"name": "金风科技", "code": "002202", "strategy": "Wave+MACD", "trades": 1, "win_rate": 100.0, "pnl": 889, "max_dd": 2.1},
            {"name": "中天科技", "code": "600522", "strategy": "Pure MACD", "trades": 1, "win_rate": 0.0, "pnl": -135, "max_dd": 3.8},
        ],
        "total_pnl": 2110,
        "total_pnl_pct": 3.0,
    },
    "two_year_wy": {
        "period": "2024.10 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "strategy": "手册+白>黄", "trades": 4, "win_rate": 25.0, "pnl": -870, "max_dd": 12.1},
            {"name": "富维股份", "code": "600742", "strategy": "手册+白>黄", "trades": 0, "win_rate": 0.0, "pnl": 0, "max_dd": 0},
            {"name": "湖北宜化", "code": "000422", "strategy": "手册+白>黄", "trades": 2, "win_rate": 50.0, "pnl": 147, "max_dd": 5.1},
            {"name": "华银电力", "code": "600744", "strategy": "手册+白>黄", "trades": 2, "win_rate": 50.0, "pnl": 453, "max_dd": 14.2},
            {"name": "汉缆股份", "code": "002498", "strategy": "手册+白>黄", "trades": 1, "win_rate": 0.0, "pnl": -193, "max_dd": 4.2},
            {"name": "金风科技", "code": "002202", "strategy": "手册+白>黄", "trades": 1, "win_rate": 100.0, "pnl": 889, "max_dd": 2.1},
            {"name": "中天科技", "code": "600522", "strategy": "手册+白>黄", "trades": 1, "win_rate": 0.0, "pnl": -135, "max_dd": 3.8},
        ],
        "total_pnl": 292,
        "total_pnl_pct": 0.4,
    },
    "ruthless_one_year": {
        "period": "2025.05 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "trades": 15, "win_rate": 14.0, "pnl": -1248},
            {"name": "华银电力", "code": "600744", "trades": 16, "win_rate": 25.0, "pnl": 6443},
            {"name": "富维股份", "code": "600742", "trades": 14, "win_rate": 25.0, "pnl": -735},
            {"name": "湖北宜化", "code": "000422", "trades": 23, "win_rate": 25.0, "pnl": -796},
            {"name": "金风科技", "code": "002202", "trades": 13, "win_rate": 57.0, "pnl": 5284},
            {"name": "汉缆股份", "code": "002498", "trades": 10, "win_rate": 40.0, "pnl": 6094},
            {"name": "中天科技", "code": "600522", "trades": 13, "win_rate": 17.0, "pnl": 2409},
        ],
        "total_pnl": 17450,
        "total_pnl_pct": 24.9,
    },
    "ruthless_two_year": {
        "period": "2024.05 → 2026.04",
        "stocks": [
            {"name": "长高电新", "code": "002452", "trades": 24, "win_rate": 46.0, "pnl": -510},
            {"name": "华银电力", "code": "600744", "trades": 28, "win_rate": 21.0, "pnl": 4982},
            {"name": "富维股份", "code": "600742", "trades": 23, "win_rate": 38.0, "pnl": 99},
            {"name": "湖北宜化", "code": "000422", "trades": 38, "win_rate": 25.0, "pnl": -1909},
            {"name": "金风科技", "code": "002202", "trades": 29, "win_rate": 47.0, "pnl": 8212},
            {"name": "汉缆股份", "code": "002498", "trades": 20, "win_rate": 30.0, "pnl": 4289},
            {"name": "中天科技", "code": "600522", "trades": 25, "win_rate": 50.0, "pnl": 4042},
        ],
        "total_pnl": 19204,
        "total_pnl_pct": 27.4,
    },
}

with open("server/wave_backtest.json", "w", encoding="utf-8") as f:
    json.dump(backtest, f, ensure_ascii=False, indent=2)

print("Done: server/wave_backtest.json")
