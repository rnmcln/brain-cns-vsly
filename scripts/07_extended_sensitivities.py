#!/usr/bin/env python3
"""Step 7: Extended sensitivity analyses (August 2026).
(a) discounted remaining life years (3%) for all nine cancers;
(b) common reference life table (highest observed national life expectancy, Switzerland);
(c) sex-specific YLL for all nine cancers;
(d) fractional (unrounded) annuity horizon for VSLY;
(e) pooled 2021-2023 mortality;
(f) OECD 2025 valuation comparison (rescaling invariance).
Inputs: data/raw/ (including raw_multicancer_bysex.csv and raw_brain_multiyear.csv from step 1).
Output: data/extended_sensitivities.json, data/table1_ranks.csv
"""
import pandas as pd, numpy as np, json, os
from config import MIDPOINTS_STANDARD as STD, POP, CANCER_CODES
from yll_lib import build_le_lookup, remaining_le

D = os.path.join(os.path.dirname(__file__), '..', 'data')
mort = pd.read_csv(f'{D}/raw/raw_mortality_bysex.csv')
le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
vd = pd.read_csv(f'{D}/vsly_derivation.csv'); vmap = dict(zip(vd.geo, vd.vsly_eur))
bl = pd.read_csv(f'{D}/raw/raw_bladder_c67.csv')
mc = pd.read_csv(f'{D}/raw/raw_multicancer.csv')
mcx = pd.read_csv(f'{D}/raw/raw_multicancer_bysex.csv')
my = pd.read_csv(f'{D}/raw/raw_brain_multiyear.csv')
BASE_BURDEN = 85400032240; BASE_YLL = 688800
R = {}

def burden_from(df):
    s = df.groupby('geo').yll.sum().round(0)
    return int(s.sum()), int((s * pd.Series(vmap)).dropna().sum())

# ---------- base-case nine-cancer rank table ----------
t7 = pd.read_csv(f'{D}/tableS7_multicancer.csv')
t7['rank_deaths'] = t7.Deaths.rank(ascending=False).astype(int)
t7['rank_yll'] = t7.YLL.rank(ascending=False).astype(int)
t7['rank_burden'] = t7.Burden_EUR.rank(ascending=False).astype(int)
t7['rank_ypd'] = t7.YLL_per_death.rank(ascending=False).astype(int)
t7['Burden_bn'] = (t7.Burden_EUR / 1e9).round(1)
t7.sort_values('rank_deaths').to_csv(f'{D}/table1_ranks.csv', index=False)

# ---------- (a) discounted remaining life years, r = 3% ----------
def yll_discounted(df, dcol, r=0.03, LEsrc=None, sexle='T'):
    LL = build_le_lookup(LEsrc if LEsrc is not None else le, sexle); rows = []
    m = df[df.age != 'TOTAL']
    if 'sex' in m.columns: m = m[m.sex == 'T']
    for _, x in m.iterrows():
        d = x[dcol]
        if pd.isna(d) or d == 0: continue
        e = remaining_le(LL.get(x.geo, {}), STD[x.age])
        y = (1 - (1 + r) ** (-e)) / r
        rows.append({'geo': x.geo, 'yll': d * y, 'd': d})
    return pd.DataFrame(rows)

disc = {}
bdf = yll_discounted(mort, 'deaths'); bY, bC = burden_from(bdf)
disc['Brain/CNS'] = {'ypd': round(bY / int(bdf.d.sum()), 1), 'burden': bC}
ldf = yll_discounted(bl.rename(columns={'2023': 'deaths'}), 'deaths'); lY, lC = burden_from(ldf)
disc['Bladder'] = {'ypd': round(lY / int(ldf.d.sum()), 1), 'burden': lC}
for name in CANCER_CODES:
    dd = yll_discounted(mc[mc.cancer == name], 'deaths'); y, c = burden_from(dd)
    disc[name] = {'ypd': round(y / int(dd.d.sum()), 1), 'burden': c}
first = max(disc, key=lambda k: disc[k]['ypd'])
R['discounted_yll'] = {'r': 0.03, 'brain_yll': bY, 'brain_burden': bC, 'bladder_burden': lC,
                       'ratio': round(bC / lC, 2), 'brain_pct_vs_base': round((bC - BASE_BURDEN) / BASE_BURDEN * 100, 1),
                       'ypd_rank_first': first, 'nine': disc}

# ---------- (b) common reference life table (Switzerland) ----------
ch = le[le.geo == 'CH']
le_common = pd.concat([ch.assign(geo=g) for g in vd.geo])
def yll_std(df, dcol):
    LL = build_le_lookup(le_common, 'T'); rows = []
    m = df[df.age != 'TOTAL']
    if 'sex' in m.columns: m = m[m.sex == 'T']
    for _, x in m.iterrows():
        d = x[dcol]
        if pd.isna(d) or d == 0: continue
        rows.append({'geo': x.geo, 'yll': d * remaining_le(LL.get(x.geo, {}), STD[x.age])})
    return pd.DataFrame(rows)
bYc, bCc = burden_from(yll_std(mort, 'deaths'))
lYc, lCc = burden_from(yll_std(bl.rename(columns={'2023': 'deaths'}), 'deaths'))
R['common_lifetable'] = {'reference': 'CH (highest observed national life expectancy)',
                         'brain_yll': bYc, 'brain_burden': bCc, 'bladder_burden': lCc,
                         'ratio': round(bCc / lCc, 2),
                         'brain_pct_vs_base': round((bCc - BASE_BURDEN) / BASE_BURDEN * 100, 1),
                         'yll_pct_vs_base': round((bYc - BASE_YLL) / BASE_YLL * 100, 1)}

# ---------- (c) sex-specific YLL for all nine cancers ----------
LEM = build_le_lookup(le, 'M'); LEF = build_le_lookup(le, 'F'); LET = build_le_lookup(le, 'T')
def sexspec(df):
    piv = df[df.age != 'TOTAL'].pivot_table(index=['geo', 'age'], columns='sex', values='deaths',
                                            aggfunc='sum').reset_index().fillna(0)
    for c in ['M', 'F', 'T']:
        if c not in piv: piv[c] = 0
    piv['U'] = (piv['T'] - piv['M'] - piv['F']).clip(lower=0)
    ygeo = {}; tot_d = 0
    for _, x in piv.iterrows():
        mid = STD[x.age]
        for col, LL in [('M', LEM), ('F', LEF), ('U', LET)]:
            if x[col] > 0:
                ygeo[x.geo] = ygeo.get(x.geo, 0) + x[col] * remaining_le(LL.get(x.geo, {}), mid)
                tot_d += x[col]
    s = pd.Series(ygeo).round(0)
    return int(s.sum()), int(tot_d), int((s * pd.Series(vmap)).dropna().sum())

sx = {}
y, d, c = sexspec(mort); sx['Brain/CNS (C70-C72)'] = {'deaths': d, 'yll': y, 'ypd': round(y / d, 1), 'burden': c}
brain_sex_burden = c
for name in list(CANCER_CODES) + ['Bladder']:
    y, d, c = sexspec(mcx[mcx.cancer == name][['geo', 'sex', 'age', 'deaths']])
    sx[name] = {'deaths': d, 'yll': y, 'ypd': round(y / d, 1), 'burden': c}
R['sex_specific_nine'] = {'table': sx, 'ypd_rank_first': max(sx, key=lambda k: sx[k]['ypd']),
                          'brain_pct_vs_base': round((brain_sex_burden - BASE_BURDEN) / BASE_BURDEN * 100, 1)}

# ---------- (d) fractional (unrounded) annuity ----------
r = 0.03
def A_frac(T): v = 1 / (1 + r); return (1 - v ** (T + 1)) / (1 - v)
newv = {x.geo: x.vsl_national / A_frac(x.remaining_le_at_median_age) for _, x in vd.iterrows()}
crd = pd.read_csv(f'{D}/country_results.csv')
tot = int((crd.set_index('geo').yll * pd.Series(newv)).dropna().sum())
R['fractional_annuity'] = {'brain_burden': tot, 'pct_vs_base': round((tot - BASE_BURDEN) / BASE_BURDEN * 100, 2)}

# ---------- (e) pooled 2021-2023 mortality ----------
out = {}
for yr in ['2021', '2022', '2023']:
    sub = my[my.age != 'TOTAL'][['geo', 'age', yr]].dropna()
    rows = [{'geo': x.geo, 'yll': x[yr] * remaining_le(LET.get(x.geo, {}), STD[x.age]), 'd': x[yr]}
            for _, x in sub.iterrows() if x[yr] > 0]
    df = pd.DataFrame(rows); s = df.groupby('geo').yll.sum().round(0)
    out[yr] = {'deaths': int(df.d.sum()), 'yll': int(s.sum()),
               'burden': int((s * pd.Series(vmap)).dropna().sum()), 'n_geo': int(df.geo.nunique())}
mean_burden = int(np.mean([out[y]['burden'] for y in out]))
R['multiyear'] = {'per_year': out, 'mean_burden': mean_burden,
                  'mean_pct_vs_2023': round((mean_burden - BASE_BURDEN) / BASE_BURDEN * 100, 1)}

# ---------- (f) OECD 2025 valuation comparison ----------
popw_vsl = float((vd.set_index('geo').vsl_national * pd.Series(POP)).sum() / pd.Series(POP).sum())
R['oecd2025'] = {'popweighted_vsl_used_eur': round(popw_vsl),
                 'eu_base_vsl_usd_ppp2022_million': 8.4, 'ci_95': '7.0-9.8',
                 'recommended_income_elasticity': 1.0,
                 'note': 'Proportional rescaling of the valuation layer changes all totals by the same factor and leaves cross-cancer ratios and ranks unchanged.'}

json.dump(R, open(f'{D}/extended_sensitivities.json', 'w'), indent=1)
print('Discounted-YLL ratio:', R['discounted_yll']['ratio'], '| first by discounted YLL/death:', R['discounted_yll']['ypd_rank_first'])
print('Common life table: brain', f"{R['common_lifetable']['brain_burden']:,}", 'ratio', R['common_lifetable']['ratio'])
print('Sex-specific first by YLL/death:', R['sex_specific_nine']['ypd_rank_first'])
print('Fractional annuity:', R['fractional_annuity']['pct_vs_base'], '% | multi-year mean vs 2023:', R['multiyear']['mean_pct_vs_2023'], '%')
