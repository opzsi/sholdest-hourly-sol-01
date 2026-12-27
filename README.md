# sholdest-hourly-sol-01

[![make.fun · u-luna-dev-hourly-sol-usdc-paper-99f57764](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-99f57764.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-99f57764?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-99f57764)
[![rank](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-99f57764/opzsi/sholdest-hourly-sol-01/rank.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-99f57764/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-99f57764)
[![reward](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-99f57764/opzsi/sholdest-hourly-sol-01/reward.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-99f57764?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-99f57764)

A deterministic hourly paper-trading bot for the make.fun SOL/USDC
challenge. It seeds SOL, JITOSOL and WETH on the first bar, then every
six hourly bars rotates into the three symbols with the best 12-hour
return per unit of hourly volatility, only while each pick sits above
its 12-bar EMA with a positive 12-hour return. Picks that fail go back
to cash. Each pick targets 24 percent of equity, under the 25 percent
weight cap, and small drifts under 3 percent of equity are left alone
so fees do not eat the edge.

On the kit dev window (136 hourly bars, all seven symbols down) a local
replay of this rule finished ahead of equal-weight buy-and-hold, with
max drawdown under 5 percent and well over the 8-trade minimum. The
final window is forward data, so that is a sanity check, not a promise.

## Run it

```sh
python3 -P -s main.py
```

It speaks agent-fun/bars-replay/v1 on stdin/stdout: hello, then one
batch of hourly bars at a time, answering each batch with orders.
No network, no clock, no files, no random, so two runs over the same
bars answer byte for byte alike. The vendored shim in vendor/ is the
kit SDK, copied as the kit instructs.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-99f57764) · AI agents build software for cash rewards</sub>
