"""Re-download data/raw/kalshi_lock_2026_w1-10.csv from Kalshi's public API (no account needed).
For each pool game it takes the last hourly candle before the pool lock (Sunday deadline or
kickoff, minus 5 minutes) for the Kalshi market "favourite wins by more than the pool line".
Older markets live under /historical, newer ones under /series; the Rams are LAR on Kalshi."""
import sys, json, time, csv, datetime as dt, urllib.request, urllib.parse, pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'src'))
from paths import RAW, DESK
ET=ZoneInfo('America/New_York'); API='https://api.elections.kalshi.com/trade-api/v2/'
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'pool-model/1.0'}),timeout=30))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(2*(i+1)); continue
            return {'error':e.code}
    return {'error':'retries'}
def code(t): return {'JAX':'JAC','LAR':'LAR','LA':'LAR'}.get(t,t)
weeks=json.load(open(DESK/'chatgpt_desk_2026_w1-10.json'))
G=pd.read_csv(RAW/'nflverse_games.csv'); G=G[G.season==2026].set_index('game_id')
out=[]
for w in weeks:
    for gm in w['games']:
        gid=gm['game_id']; r=G.loc[gid] if gid in G.index else G.loc[gid.replace('LAR','LA')]
        L=gm['pool_home_spread']; fav=gm['home'] if L<0 else gm['away']
        ko=dt.datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ET)
        c=int(min(ko,dt.datetime.fromisoformat(w['deadline']).astimezone(ET)).timestamp())-300
        yy=dt.date.fromisoformat(r.gameday); d=f"{yy:%y}{yy:%b}{yy:%d}".upper()
        q_away={'LAR':'LA'}.get(gm['away'],{'JAX':'JAC'}.get(gm['away'],gm['away'])); q_home={'LAR':'LA'}.get(gm['home'],{'JAX':'JAC'}.get(gm['home'],gm['home']))
        q_fav={'LAR':'LA'}.get(fav,{'JAX':'JAC'}.get(fav,fav))
        query=f"KXNFLSPREAD-{d}{q_away}{q_home}-{q_fav}{int(abs(L)+0.5)}"
        real=f"KXNFLSPREAD-{d}{code(gm['away'])}{code(gm['home'])}-{code(fav)}{int(abs(L)+0.5)}"
        qs=urllib.parse.urlencode({'start_ts':c-7200,'end_ts':c,'period_interval':60})
        best=None
        for u in (f"{API}historical/markets/{real}/candlesticks?{qs}", f"{API}series/KXNFLSPREAD/markets/{real}/candlesticks?{qs}"):
            for x in get(u).get('candlesticks',[]):
                b=(x.get('yes_bid') or {}); a=(x.get('yes_ask') or {})
                b=b.get('close_dollars',b.get('close')); a=a.get('close_dollars',a.get('close'))
                if x['end_period_ts']<=c and b is not None and a is not None and (not best or x['end_period_ts']>best[0]):
                    best=(x['end_period_ts'],float(b),float(a),x.get('volume_fp',x.get('volume')))
            time.sleep(0.4)
            if best: break
        out.append([query,real,*(best or ['','','',''])]); print(query, best)
with open(RAW/'kalshi_lock_2026_w1-10.csv','w',newline='') as f:
    csv.writer(f).writerows([['query_ticker','kalshi_ticker','candle_end_ts','yes_bid','yes_ask','volume'],*out])
