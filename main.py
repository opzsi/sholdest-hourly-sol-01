"""Hourly SOL/USDC paper bot for the make.fun bars-replay/v1 hello/batch/orders protocol.

Idea: seed the steadier majors on the first bar so the book is never idle,
then every six hourly bars rotate into the three symbols with the best
12-hour return per unit of hourly volatility, but only while each pick is
above its 12-bar EMA and its 12-hour return is positive. Anything failing
those tests goes back to cash, which is how the bot can finish ahead of
buy-and-hold in a falling window instead of riding every asset down.
Each pick targets 24 percent of equity, under the 25 percent weight cap.
Deterministic: no clock, no network, no files, no random.
"""

import math
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SEED = ("SOL", "JITOSOL", "WETH")
LOOKBACK = 12
REBALANCE_EVERY = 6
TOP_K = 3
TARGET_BPS = 2400
# Drifts under 3 percent of equity are not worth the 15 bps round trip.
MIN_TRADE_BPS = 300
MAX_SLIPPAGE_BPS = 150

history = {}
bars_seen = 0
last_picks = []


def record(batch):
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], []).append(int(bar["c"]))


def score(symbol):
    closes = history.get(symbol, [])
    if len(closes) <= LOOKBACK:
        return None
    window = closes[-(LOOKBACK + 1):]
    ret = window[-1] / window[0] - 1.0
    hourly = [math.log(window[i] / window[i - 1]) for i in range(1, len(window))]
    vol = statistics.pstdev(hourly) if len(hourly) > 2 else 0.01
    ema = float(window[0])
    k = 2.0 / (LOOKBACK + 1)
    for price in window[1:]:
        ema = price * k + ema * (1.0 - k)
    return ret / max(vol, 0.002), ret, window[-1] > ema


def orders_for(state, picks):
    orders = []
    equity = state.equity
    target = equity * TARGET_BPS // 10000
    min_trade = equity * MIN_TRADE_BPS // 10000
    cash = state.cash
    for symbol in sorted(state.symbols):
        held = state.positions.get(symbol)
        value = state.value(symbol, held.qty) if held else 0
        goal = target if symbol in picks else 0
        diff = goal - value
        if diff < -min_trade and held:
            sell_value = min(-diff, value)
            qty = held.qty * sell_value // value if value else 0
            if qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
    for symbol in picks:
        held = state.positions.get(symbol)
        value = state.value(symbol, held.qty) if held else 0
        diff = target - value
        if diff > min_trade:
            spend = min(diff, cash, state.weight_room(symbol))
            if spend > min_trade:
                orders.append({"side": "buy", "symbol": symbol,
                               "notional_quote_units": spend,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                cash -= spend
    return orders[:16]


def on_batch(state, batch):
    global bars_seen, last_picks
    record(batch)
    bars_seen += 1
    if state.warming_up:
        return []
    seq = state.seq - state.warmup_bars
    if seq == 0:
        last_picks = [s for s in SEED if s in state.symbols]
        return orders_for(state, last_picks)
    if seq >= LOOKBACK and seq % REBALANCE_EVERY == 0:
        ranked = []
        for symbol in sorted(state.symbols):
            got = score(symbol)
            if got is not None:
                ranked.append((got[0], symbol, got[1], got[2]))
        ranked.sort(key=lambda row: (-row[0], row[1]))
        last_picks = [s for _, s, ret, above in ranked[:TOP_K] if above and ret > 0]
        return orders_for(state, last_picks)
    # A rotation sell fills a bar after the decision, so top the picks back
    # up on the following bar once that cash is actually in the account.
    if seq % REBALANCE_EVERY == 1 and seq > LOOKBACK and last_picks:
        return orders_for(state, last_picks)
    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
