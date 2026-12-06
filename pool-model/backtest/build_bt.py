"""Build the Weeks 1-10 backtest table from saved files only (no network).
Inputs:
  data/desk/chatgpt_desk_2026_w1-10.json  ChatGPT desk's weekly snapshot: pool lines, odds it used, its picks
  data/raw/nflverse_games.csv             final scores + closing lines
  data/raw/kalshi_lock_2026_w1-10.csv     Kalshi exact-pool-line price at lock (see fetch_kalshi_lock.md)
Output: work/bt.pkl"""
import sys, json, datetime as dt, pandas as pd, numpy as np
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'src'))
from paths import RAW, DESK, WORK
ET=ZoneInfo('America/New_York')
weeks=json.load(open(DESK/'chatgpt_desk_2026_w1-10.json'))
G=pd.read_csv(RAW/'nflverse_games.csv'); G=G[G.season==2026].set_index('game_id')
K=pd.read_csv(RAW/'kalshi_lock_2026_w1-10.csv').set_index('query_ticker')
KC={'JAX':'JAC'}
def kcode(t): return {'LAR':'LA'}.get(t,KC.get(t,t))
rows=[]
for w in weeks:
    strat={k:{p['game']:p['pick'] for p in w['strategies'][k]} for k in ('season','balanced','weekly')}
    for gm in w['games']:
        gid=gm['game_id']; r=G.loc[gid] if gid in G.index else G.loc[gid.replace('LAR','LA')]
        home,away=gm['home'],gm['away']; L=gm['pool_home_spread']   # home gets L points (negative = home favored)
        margin=r.home_score-r.away_score
        # lock: the pool's Sunday deadline, or kickoff if earlier, minus 5 minutes
        ko=dt.datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ET)
        sun=dt.datetime.fromisoformat(w['deadline']).astimezone(ET)
        cutoff=int(min(ko,sun).timestamp())-300
        fav=home if L<0 else away; yy=dt.date.fromisoformat(r.gameday)
        tk=f"KXNFLSPREAD-{yy:%y}{yy:%b}{yy:%d}".upper()+f"{kcode(away)}{kcode(home)}-{kcode(fav)}{int(abs(L)+0.5)}"
        k=K.loc[tk] if tk in K.index else None
        p_fav_k=(k.yes_bid+k.yes_ask)/2 if k is not None else np.nan
        p_home_k = p_fav_k if fav==home else 1-p_fav_k
        cg_p_home = gm['probability'] if gm['pick']==home else 1-gm['probability']
        key=f"{away} at {home}"
        rows.append(dict(week=w['week'],game_id=gid,home=home,away=away,neutral=r.location=='Neutral',pool_home=L,margin=margin,
            home_cov=float(margin+L>0),push=(margin+L==0),
            snap_mkt_home_margin=gm['market_home_margin'],snap_total=gm['market_total'],snap_ho=gm['home_spread_odds'],snap_ao=gm['away_spread_odds'],asOf=w['asOf'],
            close_spread=r.spread_line,close_total=r.total_line,close_ho=r.home_spread_odds,close_ao=r.away_spread_odds,
            cg_p_home=cg_p_home,cg_season=strat['season'].get(key),cg_bal=strat['balanced'].get(key),cg_week=strat['weekly'].get(key),
            k_ticker=tk,k_p_home=p_home_k,k_bidask=(k.yes_ask-k.yes_bid) if k is not None else np.nan,cutoff=cutoff))
B=pd.DataFrame(rows); B.to_pickle(WORK/'bt.pkl')
print(len(B),'games; Kalshi price found for',B.k_p_home.notna().sum())
