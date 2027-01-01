# Author: JOHNSON OLUMIDE BOLAJI
# App: DILIGENT SIGNAL GOLD - 24/7 Exness Standard Cent (XAUUSDc - MT5) Cloud Engine
import json
import os
import datetime
import requests

SIGNALS_FILE = "signals.json"
CENT_SPREAD_BUFFER = 0.25  # $0.25 (2.5 pips) buffer for Exness Standard Cent spread


def load_signals():
    if os.path.exists(SIGNALS_FILE):
        try:
            with open(SIGNALS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"updated_wat": "", "stats": {"wins": 0, "losses": 0, "total_pips": 0}, "signals": [], "woodie": {}}


def save_signals(data):
    with open(SIGNALS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def fetch_exness_spot_candles(interval, range_str):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    for symbol in ["XAUUSD=X", "GC=F"]:
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval={interval}&range={range_str}"
            res = requests.get(url, headers=headers, timeout=15).json()
            result = res.get("chart", {}).get("result")
            if not result:
                continue
            q = result[0]["indicators"]["quote"][0]
            candles = [
                {"o": float(o), "h": float(h), "l": float(l), "c": float(c)}
                for o, h, l, c in zip(q["open"], q["high"], q["low"], q["close"])
                if None not in (o, h, l, c)
            ]
            if len(candles) >= 20:
                return candles
        except Exception:
            continue
    return []


def ema(closes, period):
    k = 2 / (period + 1)
    val = closes[0]
    for p in closes[1:]:
        val = (p * k) + (val * (1 - k))
    return round(val, 2)


def run():
    db = load_signals()
    utc_now = datetime.datetime.now(datetime.timezone.utc)
    wat_tz = datetime.timezone(datetime.timedelta(hours=1))  # Lagos WAT (UTC+1)
    now_wat = utc_now.astimezone(wat_tz)

    today_str = now_wat.strftime("%Y-%m-%d")
    stamp_wat = now_wat.strftime("%Y-%m-%d %H:%M WAT")
    epoch_now = int(now_wat.timestamp())

    # Ensure signals.json always exists even if market is closed or API is temporarily unavailable
    if not os.path.exists(SIGNALS_FILE):
        db["updated_wat"] = stamp_wat
        save_signals(db)

    # Pause during Exness Daily Rollover Break (22:00 - 23:05 WAT) to avoid wide cent spread spikes
    is_exness_break = (utc_now.hour == 21) or (utc_now.hour == 22 and utc_now.minute < 5)

    d1 = fetch_exness_spot_candles("1d", "1mo")
    h1 = fetch_exness_spot_candles("1h", "10d")
    m15 = fetch_exness_spot_candles("15m", "5d")
    m5 = fetch_exness_spot_candles("5m", "2d")

    if not (d1 and h1 and m15 and m5):
        db["updated_wat"] = stamp_wat
        save_signals(db)
        return

    live = round(m5[-1]["c"], 2)
    high_5m = round(m5[-1]["h"], 2)
    low_5m = round(m5[-1]["l"], 2)

    yh, yl, to = d1[-2]["h"], d1[-2]["l"], d1[-1]["o"]
    pp = round((yh + yl + 2 * to) / 4, 2)
    r1 = round(2 * pp - yl, 2)
    s1 = round(2 * pp - yh, 2)

    # 1. Progress & Update Active XAUUSDc Signal Timelines (Accounting for MT5 Bid/Ask Spread)
    for sig in db["signals"]:
        if sig["status"] in ["PENDING", "ACTIVE", "TP1_HIT"]:
            tl = sig.setdefault("timeline", {
                "published": sig.get("time_wat", stamp_wat),
                "opened": "Pending",
                "tp1_hit": "Pending",
                "tp2_hit": "Pending",
                "sl_hit": "Pending",
                "closed": "Pending"
            })
            entry, tp1, tp2, sl = sig["entry"], sig["tp1"], sig["tp2"], sig["sl"]
            age_hours = (epoch_now - sig.get("created_epoch", epoch_now)) / 3600

            if sig["status"] == "PENDING":
                if (sig["direction"] == "SELL" and low_5m <= tp1) or (sig["direction"] == "BUY" and high_5m >= tp1):
                    sig["status"] = "CANCELLED"
                    tl["closed"] = f"{stamp_wat} (Cancelled - Missed Entry)"
                    continue
                elif (low_5m - 1.20) <= entry <= (high_5m + 1.20):
                    sig["status"] = "ACTIVE"
                    tl["opened"] = stamp_wat

            if sig["status"] in ["ACTIVE", "TP1_HIT"]:
                if sig["direction"] == "SELL":
                    if (low_5m + CENT_SPREAD_BUFFER) <= tp2:
                        sig["status"] = "COMPLETED"
                        sig["pips"] = round((entry - tp2) * 10)
                        if tl["tp1_hit"] == "Pending":
                            tl["tp1_hit"] = stamp_wat
                        tl["tp2_hit"] = stamp_wat
                        tl["closed"] = stamp_wat
                        db["stats"]["wins"] += 1
                        db["stats"]["total_pips"] += sig["pips"]
                    elif (low_5m + CENT_SPREAD_BUFFER) <= tp1 and sig["status"] == "ACTIVE":
                        sig["status"] = "TP1_HIT"
                        sig["sl"] = round(entry - CENT_SPREAD_BUFFER, 2)
                        sig["pips"] = round((entry - tp1) * 10)
                        tl["tp1_hit"] = stamp_wat
                    elif (high_5m + CENT_SPREAD_BUFFER) >= sl:
                        if sig["status"] == "TP1_HIT":
                            sig["status"] = "EXITED"
                            tl["sl_hit"] = f"{stamp_wat} (MT5 Break-Even Exit)"
                            tl["closed"] = stamp_wat
                            db["stats"]["total_pips"] += sig["pips"]
                        else:
                            sig["status"] = "SL HIT"
                            sig["pips"] = -round((sl - entry) * 10)
                            tl["sl_hit"] = stamp_wat
                            tl["closed"] = stamp_wat
                            db["stats"]["losses"] += 1
                    elif age_hours >= 12:
                        sig["status"] = "CLOSED"
                        sig["pips"] = round((entry - live) * 10)
                        tl["closed"] = f"{stamp_wat} (Session Close)"
                        db["stats"]["total_pips"] += sig["pips"]

                elif sig["direction"] == "BUY":
                    if high_5m >= tp2:
                        sig["status"] = "COMPLETED"
                        sig["pips"] = round((tp2 - entry) * 10)
                        if tl["tp1_hit"] == "Pending":
                            tl["tp1_hit"] = stamp_wat
                        tl["tp2_hit"] = stamp_wat
                        tl["closed"] = stamp_wat
                        db["stats"]["wins"] += 1
                        db["stats"]["total_pips"] += sig["pips"]
                    elif high_5m >= tp1 and sig["status"] == "ACTIVE":
                        sig["status"] = "TP1_HIT"
                        sig["sl"] = round(entry + CENT_SPREAD_BUFFER, 2)
                        sig["pips"] = round((tp1 - entry) * 10)
                        tl["tp1_hit"] = stamp_wat
                    elif low_5m <= sl:
                        if sig["status"] == "TP1_HIT":
                            sig["status"] = "EXITED"
                            tl["sl_hit"] = f"{stamp_wat} (MT5 Break-Even Exit)"
                            tl["closed"] = stamp_wat
                            db["stats"]["total_pips"] += sig["pips"]
                        else:
                            sig["status"] = "SL HIT"
                            sig["pips"] = -round((entry - sl) * 10)
                            tl["sl_hit"] = stamp_wat
                            tl["closed"] = stamp_wat
                            db["stats"]["losses"] += 1
                    elif age_hours >= 12:
                        sig["status"] = "CLOSED"
                        sig["pips"] = round((live - entry) * 10)
                        tl["closed"] = f"{stamp_wat} (Session Close)"
                        db["stats"]["total_pips"] += sig["pips"]

    # 2. Generate ~20 High-Confidence Exness XAUUSDc Signals/Day
    todays_count = sum(1 for s in db["signals"] if s.get("date") == today_str)
    h1_20, h1_50 = ema([x["c"] for x in h1], 20), ema([x["c"] for x in h1], 50)
    m15_20 = ema([x["c"] for x in m15], 20)
    m5_9 = ema([x["c"] for x in m5], 9)

    last_m5, prev_m5 = m5[-1], m5[-2]
    direction, conf, reason = None, 0, ""

    if not is_exness_break:
        if h1_20 < h1_50 and live < m15_20 and last_m5["c"] < m5_9 and prev_m5["h"] >= m5_9:
            direction = "SELL"
            conf = 86 if live < pp else 81
            reason = f"DILIGENT SIGNAL GOLD · H1 Bearish + M5 EMA9 rejection below PP ({pp})"
        elif h1_20 > h1_50 and live > m15_20 and last_m5["c"] > m5_9 and prev_m5["l"] <= m5_9:
            direction = "BUY"
            conf = 86 if live > pp else 81
            reason = f"DILIGENT SIGNAL GOLD · H1 Bullish + M5 EMA9 bounce above PP ({pp})"

    too_close = any(
        s["status"] in ["PENDING", "ACTIVE", "TP1_HIT"] and abs(s["entry"] - live) < 3.5
        for s in db["signals"]
    )

    if direction and not too_close and todays_count < 22:
        sl_dist = 7.75  # Includes $0.25 Standard Cent spread protection
        if direction == "SELL":
            sl = round(live + sl_dist, 2)
            tp1 = round(live - 6.00, 2)
            tp2 = round(live - 14.00, 2)
        else:
            sl = round(live - sl_dist, 2)
            tp1 = round(live + 6.00, 2)
            tp2 = round(live + 14.00, 2)

        db["signals"].insert(0, {
            "id": epoch_now,
            "created_epoch": epoch_now,
            "date": today_str,
            "time_wat": stamp_wat,
            "pair": "XAUUSDc (Exness Cent)",
            "direction": direction,
            "confidence": conf,
            "entry": live,
            "tp1": tp1,
            "tp2": tp2,
            "sl": sl,
            "status": "ACTIVE",
            "pips": 0,
            "reason": reason,
            "timeline": {
                "published": stamp_wat,
                "opened": stamp_wat,
                "tp1_hit": "Pending",
                "tp2_hit": "Pending",
                "sl_hit": "Pending",
                "closed": "Pending"
            }
        })

    db["signals"] = db["signals"][:500]
    db["updated_wat"] = stamp_wat
    db["woodie"] = {"PP": pp, "R1": r1, "S1": s1, "LIVE": live}
    save_signals(db)


if __name__ == "__main__":
    run()
