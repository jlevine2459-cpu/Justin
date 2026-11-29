import pandas as pd,numpy as np,json
W='/tmp/claude-0/-home-user-Justin/bd92ee02-4857-5c71-ab61-ff408eafe9a7/scratchpad/model/'
g=pd.read_pickle(W+'hist.pkl'); g=g[g.season<2026]; margins=np.arange(-70,71)
cur=pd.read_csv(W+'w12/games.csv'); cur=cur[(cur.season==2026)&(cur.week==12)&(cur.gameday>='2026-11-29')]
K=json.load(open(W+'w12/kalshi.json')); PM=json.load(open(W+'w12/poly.json'))
names={'CIN':'Bengals','CLE':'Browns','HOU':'Texans','NYG':'Giants','NYJ':'Jets','MIN':'Vikings','JAX':'Jaguars','WAS':'Commanders','SF':'49ers','LAC':'Chargers','TB':'Buccaneers'}
def novig(a,b):
    f=lambda x: -x/(-x+100) if x<0 else 100/(x+100); ia,ib=f(a),f(b); return ia/(ia+ib)
def dist(s,t):
    w=np.exp(-0.5*((g.spread_line.values-s)/2)**2)*np.exp(-0.5*((g.total_line.values-t)/10)**2)
    d=np.bincount((g.margin.values+70).astype(int).clip(0,140),weights=w,minlength=141); return d/d.sum()
def rescale(d,s,p):
    a=margins>s;b=margins<s;pp=d[margins==s].sum();o=d.copy();o[a]*=p*(1-pp)/d[a].sum();o[b]*=(1-p)*(1-pp)/d[b].sum();return o
RD=0.008
rows=[]
for fav,v in K.items():
    r=cur[(cur.home_team==v['home'])&(cur.away_team==v['away'])].iloc[0]
    homefav = fav==v['home']; L=v['line']; pool_home_line = L if homefav else -L
    s=r.spread_line; t=r.total_line
    p=0.5+0.5*(novig(r.home_spread_odds,r.away_spread_odds)-0.5)
    d=rescale(dist(s,t),s,p); ph=d[margins>pool_home_line].sum()
    p_book = ph if homefav else 1-ph
    k=v['kalshi'][0] if v['kalshi'] else np.nan
    pm=[ (x[2]+x[3])/2 for x in PM.get(fav,[]) if x[0]==f'Spread: {names[fav]} (-{L})' and x[2] is not None]
    p_pm=pm[0] if pm else np.nan
    ex=np.nanmean([k,p_pm])
    p_mkt=0.5*p_book+0.5*ex if not np.isnan(ex) else p_book
    road_dog = homefav and r.location!='Neutral'
    p_fav=p_mkt-(RD if road_dog else 0)
    dog=v['away'] if homefav else v['home']
    rows.append(dict(game=f"{v['away']} at {v['home']}",fav=fav,dog=dog,pool_line=L,mkt_fav_spread=(s if homefav else -s),juice=f"{int(r.home_spread_odds)}/{int(r.away_spread_odds)}",
        total=t,p_book=p_book,p_kalshi=k,p_poly=p_pm,p_fav=p_fav,pick=fav if p_fav>=0.5 else dog,p_pick=max(p_fav,1-p_fav),kickoff=f"{r.weekday} {r.gametime}"))
R=pd.DataFrame(rows); R.to_pickle(W+'w12/probs.pkl')
pd.set_option('display.width',250); print(R.round(3).to_string(index=False))
