# Portfolio Risk Lab — analytics interpretation

| Output | Definition and boundary |
|---|---|
| Portfolio history | Replay dated transactions from virtual starting cash; value held shares on the cached calendar |
| Asset coverage | Replay uses current and historically traded symbols, including positions since closed |
| Benchmark | SPY normalized alongside paired portfolio observations |
| Missing prices | Forward-fill only after an observed quote; stale values can understate measured volatility |
| Sharpe | Displayed only after at least ten post-trade returns; short samples remain statistically fragile |
| Allocation cloud | Seeded random long-only weights on a limited asset set; not a solved efficient frontier |
| Admin Sharpe | Value-weighted average of eligible account Sharpes; not Sharpe of an aggregate portfolio |
| Execution | Paper fills use cached daily prices or a fallback snapshot; no order book, liquidity, fees, or execution guarantee |

The dashboard is educational risk analytics, not a recommendation engine. Real-world deployment additionally requires security and operational work described in `CONTEXT.md`. Team contribution evidence is linked from the README.
