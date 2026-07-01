#!/usr/bin/env python3
"""Step 4: Method-matched comparators (bladder recomputed + seven cancers), sensitivity
analyses, and Shapley decomposition. Writes data/bladder_results.csv, data/tableS7_multicancer.csv,
and data/final_results.json (consumed by steps 5-6)."""
import pandas as pd, numpy as np, itertools, json, os
from config import (MIDPOINTS_STANDARD as STD, MIDPOINTS_INTEGER as INT, NAMES, POP,
                    CANCER_CODES, BENCINA_PUBLISHED_32)
from yll_lib import build_le_lookup, remaining_le, compute_yll
D = os.path.join(os.path.dirname(__file__), '..', 'data')
mort = pd.read_csv(f'{D}/raw/raw_mortality_bysex.csv'); le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
vd = pd.read_csv(f'{D}/vsly_derivation.csv'); cs = pd.read_csv(f'{D}/country_results.csv')
bl = pd.read_csv(f'{D}/raw/raw_bladder_c67.csv'); mc = pd.read_csv(f'{D}/raw/raw_multicancer.csv')
gdp = dict(pd.read_csv(f'{D}/raw/raw_gdp_pc.csv').values)
vmap = dict(zip(vd.geo, vd.vsly_eur)); A_map = dict(zip(vd.geo, vd.annuity_factor))
bD, bY, bC = int(cs.deaths.sum()), int(cs.yll.sum()), int(cs.cost_vsly.sum())

def burden_of(df, sex_le, MID, dcol, disc=None):
    """Generic YLL+burden for an arbitrary mortality frame with 'deaths' in dcol."""
    LL = build_le_lookup(le, sex_le); rows = []
    for _, r in df[df.age != 'TOTAL'].iterrows():
        d = r[dcol]
        if pd.isna(d) or d == 0: continue
        mid = MID[r.age]; e = remaining_le(LL.get(r.geo, {}), mid)
        y = e if disc is None else (1-(1+disc)**(-e))/disc
        rows.append({'geo':r.geo,'deaths':int(d),'yll':d*y,'mid':mid})
    x = pd.DataFrame(rows); g = x.groupby('geo').agg(deaths=('deaths','sum'), yll=('yll','sum')).reset_index()
    g['yll'] = g.yll.round(0).astype(int); g['vsly'] = g.geo.map(vmap); g['cost'] = g.yll*g.vsly
    wm = np.average(x.groupby('mid').deaths.sum().index, weights=x.groupby('mid').deaths.sum().values)
    return g, int(g.deaths.sum()), int(g.yll.sum()), int(g.cost.sum()), round(wm,1)

R = {'brain':{'deaths':bD,'yll':bY,'burden':bC,'ypd':round(bY/bD,2),
              'meanage':round(np.average(pd.read_csv(f'{D}/yll_detail.csv').groupby('age_mid').deaths.sum().index,
                weights=pd.read_csv(f'{D}/yll_detail.csv').groupby('age_mid').deaths.sum().values),1),
              'avg_vsly':round(bC/bY,1)}}
# ---- Bladder recomputed 2023 ----
bl_t = bl[bl.sex=='T'].copy()
gl, lD, lY, lC, lwm = burden_of(bl_t, 'T', STD, '2023')
gl['country'] = gl.geo.map(NAMES); gl.to_csv(f'{D}/bladder_results.csv', index=False)
blr = compute_yll(bl_t.rename(columns={'2023':'deaths'}).assign(sex='T'), le, 'T','T', STD)
b65 = blr[blr.below_65]; gg = b65.groupby('geo').yll.sum().reset_index().merge(gl[['geo','vsly']],on='geo')
R['bladder2023'] = {'deaths':lD,'yll':lY,'burden':lC,'ypd':round(lY/lD,2),'meanage':lwm,'avg_vsly':round(lC/lY,1),
                    'yll65':int(round(b65.yll.sum())),'burden65':int((gg.yll*gg.vsly).sum())}
R['ratio_burden']=round(bC/lC,2); R['ratio_ypd']=round((bY/bD)/(lY/lD),2); R['age_gap']=round(lwm-R['brain']['meanage'],1)
R['bencina_pub']=dict(BENCINA_PUBLISHED_32, ypd_32=round(BENCINA_PUBLISHED_32['yll']/BENCINA_PUBLISHED_32['deaths'],2))
R['bladder_ypd_discounted3pct']=round(burden_of(bl_t,'T',STD,'2023',disc=0.03)[2]/lD,2)
# reference year
both = bl[(bl.sex=='T')&(bl.age=='TOTAL')][['geo','2023','2024']].dropna()
R['refyear']={'n':len(both),'pct':round((both['2024'].sum()-both['2023'].sum())/both['2023'].sum()*100,1)}
# ---- Shapley (brain - bladder2023) ----
F={'deaths':(lD,bD),'ypd':(lY/lD,bY/bD),'avg':(lC/lY,bC/bY)}; fn=list(F); sh={f:0.0 for f in fn}; cf=lambda d,y,v:d*y*v
for p in itertools.permutations(fn):
    cur={f:F[f][0] for f in fn}; prev=cf(cur['deaths'],cur['ypd'],cur['avg'])
    for f in p:
        cur[f]=F[f][1]; nw=cf(cur['deaths'],cur['ypd'],cur['avg']); sh[f]+=nw-prev; prev=nw
diff=bC-lC
R['shapley']={'diff':diff,'components':{f:{'eur':int(sh[f]/6),'pct':round(sh[f]/6/diff*100,1)} for f in fn}}
# ---- Multi-cancer table ----
rows=[('Brain/CNS (C70-C72)',bD,bY,bC,round(bY/bD,1),R['brain']['meanage'])]
for name,code in CANCER_CODES.items():
    sub=mc[mc.cancer==name][['geo','age','deaths']]
    _,d,y,c,wm=burden_of(sub,'T',STD,'deaths'); rows.append((f'{name} ({code})',d,y,c,round(y/d,1),wm))
rows.append(('Bladder (C67)',lD,lY,lC,round(lY/lD,1),lwm))
pd.DataFrame(rows,columns=['Cancer','Deaths','YLL','Burden_EUR','YLL_per_death','Mean_age_death']).sort_values('Mean_age_death').to_csv(f'{D}/tableS7_multicancer.csv',index=False)
# ---- Sensitivities ----
S={}
_,_,_,ci,_=burden_of(mort[mort.sex=='T'],'T',INT,'deaths'); S['integer_mid']={'burden':ci,'pct':round((ci-bC)/bC*100,1)}
piv=mort[mort.age!='TOTAL'].pivot_table(index=['geo','age'],columns='sex',values='deaths',aggfunc='sum').reset_index().fillna(0)
piv['unknown']=(piv['T']-piv['M']-piv['F']).clip(lower=0)
def sxpart(col,slx): return compute_yll(piv.assign(sex=slx).rename(columns={col:'deaths'}), le, slx, slx, STD)
ym=sxpart('M','M'); yf=sxpart('F','F'); yu=sxpart('unknown','T')
sx=pd.concat([ym,yf,yu]).groupby('geo').yll.sum().round(0).reset_index(); sx['vsly']=sx.geo.map(vmap)
S['sex_specific']={'deaths':bD,'yll':int(sx.yll.sum()),'burden':int((sx.yll*sx.vsly).sum()),'pct':round(((sx.yll*sx.vsly).sum()-bC)/bC*100,2)}
S['uniform']={'median_v':int(cs.vsly.median()),'median':int(bY*cs.vsly.median()),'mean_v':round(cs.vsly.mean()),'mean':int(bY*cs.vsly.mean())}
S['uniform']['median_pct']=round((S['uniform']['median']-bC)/bC*100,1); S['uniform']['mean_pct']=round((S['uniform']['mean']-bC)/bC*100,1)
def disc_b(rate,g):
    tot=0
    for _,v in vd.iterrows():
        T=v.remaining_le_at_median_age; A=(int(round(T))+1) if rate==0 else sum(1/(1+rate)**t for t in range(int(round(T))+1))
        gy=g.loc[g.geo==v.geo,'yll'].values
        if len(gy): tot+=v.vsl_national/A*gy[0]
    return int(tot)
gB=cs[['geo','yll']].copy()
S['discount']={}
for rt in [0.0,0.015,0.05]:
    bb=disc_b(rt,gB); ll=disc_b(rt,gl); S['discount'][str(rt)]={'brain':bb,'pct':round((bb-bC)/bC*100,1),'bladder':ll,'ratio':round(bb/ll,2)}
vsl_de=vd.loc[vd.geo=='DE','vsl_national'].values[0]; gdp_de=gdp['DE']; S['income_elasticity']={}
for eps in [0.8,1.0,1.2]:
    tb=sum(g.yll*(vsl_de*(gdp[g.geo]/gdp_de)**eps)/A_map[g.geo] for _,g in gB.iterrows())
    tl=sum(g.yll*(vsl_de*(gdp[g.geo]/gdp_de)**eps)/A_map[g.geo] for _,g in gl.iterrows())
    S['income_elasticity'][str(eps)]={'brain':int(tb),'pct':round((tb-bC)/bC*100,1),'ratio':round(tb/tl,2)}
yd=pd.read_csv(f'{D}/yll_detail.csv'); g95=yd[yd.age=='Y_GE95']
S['band95']={'deaths':int(g95.deaths.sum()),'yll':int(round(g95.yll.sum())),'pct_yll':round(g95.yll.sum()/bY*100,3)}
R['sensitivity']=S
json.dump(R, open(f'{D}/final_results.json','w'), indent=1)
print(f"Brain EUR {bC:,} | Bladder(recomputed) EUR {lC:,} | ratio {R['ratio_burden']} | Shapley diff EUR {diff:,}")
print(f"Sensitivity ratio range: {min(v['ratio'] for v in list(S['discount'].values())+list(S['income_elasticity'].values())):.2f}-{max(v['ratio'] for v in list(S['discount'].values())+list(S['income_elasticity'].values())):.2f}")
