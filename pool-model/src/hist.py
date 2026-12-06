"""Load nflverse game results with closing spreads, totals and spread prices.
Input: data/raw/nflverse_games.csv  (refresh with: python src/fetch_games.py)
Output: work/hist.pkl"""
import pandas as pd, numpy as np
from paths import RAW, WORK
g=pd.read_csv(RAW/'nflverse_games.csv')
g=g[(g.game_type=='REG')&g.result.notna()&g.spread_line.notna()&g.total_line.notna()].copy()
g['margin']=g.result  # home - away
print(len(g), g.season.min(), g.season.max())
def novig(a,b):
    ia=np.where(a<0,-a/(-a+100),100/(a+100)); ib=np.where(b<0,-b/(-b+100),100/(b+100)); return ia/(ia+ib)
g['p_home_cov_px']=novig(g.home_spread_odds,g.away_spread_odds)
g.to_pickle(WORK/'hist.pkl')
