#!/bin/sh
# Rerun everything from the saved data in this folder (no internet needed). Takes a few minutes.
set -e
cd "$(dirname "$0")"
python3 src/hist.py
python3 backtest/build_bt.py
python3 backtest/score_bt.py
python3 backtest/eval_bt.py | tee backtest/results_2026_weeks1-10.txt
python3 src/probs_week.py 11
python3 src/probs_week.py 12
python3 src/season_sim.py mine 1.0 30000 11 | tee results/week11_sim_rerun.txt
