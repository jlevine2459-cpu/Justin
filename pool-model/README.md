# Pool pick model

Independent model built to check and improve the ChatGPT desk's picks for a weekly NFL
pick'em pool played against fixed half-point pool lines.

## Rerun everything

```
pip install -r requirements.txt
./run_all.sh
```

This needs no internet: every input is saved in `data/`. It takes about 20 seconds.

## Saved data (`data/`)

| File | What it is | Where it came from |
|---|---|---|
| `raw/nflverse_games.csv` | Every NFL game 1999–2026 with scores, closing spread, total and spread prices | Public nflverse file (`python src/fetch_games.py` refreshes it) |
| `raw/kalshi_lock_2026_w1-10.csv` | Kalshi price, at pool lock, that the favourite covers the exact pool line, for all 139 Weeks 1–10 games | Kalshi public API (`python backtest/fetch_kalshi_lock.py` re-downloads it) |
| `desk/chatgpt_desk_2026_w1-10.json` | What the ChatGPT desk saw and picked each week: pool lines, the odds it used, its probabilities and its season/balanced/weekly cards | Trimmed from the desk's own `weeks.json` (v28) |
| `weeks/week11_inputs.csv`, `weeks/week12_inputs.csv` | The pool lines, sportsbook odds and Kalshi/Polymarket prices used to make the Week 11 and 12 cards | Captured when those cards were made |
| `field_week11.npz` | The other entrants' win totals, tiebreak averages and posted Week 11 picks, with no names | Built by `src/field.py` from pool pages kept in `private/` (never committed) |

## Steps

1. `src/hist.py` loads the game history.
2. `src/translate_test.py`, `src/translate_recency.py`: an out-of-sample test (2012–2025) of converting a market spread into a cover probability at a different, pool, half-point line. The kernel margin distribution, rescaled to the no-vig price, is well calibrated. It slightly *understates* the value of extra points, by about 1 percentage point at 2.5–3 points.
3. Walk-forward tests (2008–2026) show that spread juice alone does not beat a coin flip over the full history, so juice is shrunk 50%. Road underdogs covered about 51.9% of walk-forward leans, so a +0.8 percentage point road-dog prior is applied.
4. `src/probs_week.py N`: final probability = 50% sportsbook translation + 50% exchange midpoint (Kalshi/Polymarket exact-line contracts), plus the road-dog prior. Rerunning Weeks 11 and 12 reproduces the original probabilities exactly.
5. `src/field.py`, `src/season_sim.py`: Monte Carlo simulation of the rest of the season against all 467 entrants, with season payouts 1–15 and the weekly $400/$150. All 4,096 possible cards are screened.
6. `backtest/`: Weeks 1–10 replay comparing this model with the ChatGPT desk. Results in `backtest/results_2026_weeks1-10.txt`.

## Adding a new week

Make `data/weeks/weekNN_inputs.csv` with the same columns as Week 12, then run `python src/probs_week.py NN`.

Raw pool pages and participant names are not stored in this repository.
