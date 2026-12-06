"""Game-by-game cover probabilities for one pool week.
Usage:  python src/probs_week.py 12
Input:  data/weeks/weekNN_inputs.csv - one row per pool game, captured when the card was made:
        pool line for the favourite, sportsbook spread / total / juice, Kalshi and Polymarket
        mid-prices for the favourite covering the exact pool line (blank if no market).
        Needs work/hist.pkl (run src/hist.py once).
Output: results/weekNN_probabilities_rerun.csv"""
import sys, pandas as pd, numpy as np
from paths import DATA, WORK, ROOT
WEEK=int(sys.argv[1])
g=pd.read_pickle(WORK/'hist.pkl'); g=g[g.season<2026]; margins=np.arange(-70,71)
cur=pd.read_csv(DATA/'weeks'/f'week{WEEK}_inputs.csv')
RD=0.008        # road-underdog prior (see README step 3)
SHRINK=0.5      # keep 50% of the sportsbook juice signal
def novig(a,b):
    f=lambda x: -x/(-x+100) if x<0 else 100/(x+100); ia,ib=f(a),f(b); return ia/(ia+ib)
def dist(s,t):
    w=np.exp(-0.5*((g.spread_line.values-s)/2)**2)*np.exp(-0.5*((g.total_line.values-t)/10)**2)
    d=np.bincount((g.margin.values+70).astype(int).clip(0,140),weights=w,minlength=141); return d/d.sum()
def rescale(d,s,p):
    a=margins>s;b=margins<s;o=d.copy();pp=d[margins==s].sum();o[a]*=p*(1-pp)/d[a].sum();o[b]*=(1-p)*(1-pp)/d[b].sum();return o
rows=[]
for _,r in cur.iterrows():
    homefav = r.fav==r.home; L=r.pool_line
    s = r.fav_market_spread if homefav else -r.fav_market_spread   # nflverse convention: home expected margin
    pool_home_line = L if homefav else -L
    p=0.5+SHRINK*(novig(r.home_juice,r.away_juice)-0.5)
    ph=rescale(dist(s,r.total),s,p)[margins>pool_home_line].sum()
    p_book = ph if homefav else 1-ph
    ex=np.nanmean([r.kalshi_mid,r.poly_mid]) if not (np.isnan(r.kalshi_mid) and np.isnan(r.poly_mid)) else np.nan
    p_mkt=0.5*p_book+0.5*ex if not np.isnan(ex) else p_book
    road_dog = homefav and not r.neutral
    p_fav=p_mkt-(RD if road_dog else 0)
    dog=r.away if homefav else r.home
    rows.append(dict(game=r.game,fav=r.fav,dog=dog,pool_line=L,p_book=round(p_book,4),p_kalshi=r.kalshi_mid,p_poly=r.poly_mid,
        p_fav=round(p_fav,4),pick=r.fav if p_fav>=0.5 else dog,p_pick=round(max(p_fav,1-p_fav),4),kickoff=r.kickoff))
R=pd.DataFrame(rows); R.to_csv(ROOT/'results'/f'week{WEEK}_probabilities_rerun.csv',index=False)
pd.set_option('display.width',250); print(R.to_string(index=False))
