#!/usr/bin/env python3
"""Step 7: Brain/CNS checks not covered by step 8.
(a) discounted remaining life years (3%) for brain/CNS and bladder (brain-to-bladder ratio);
(b) common reference life table (Switzerland) for brain/CNS and bladder;
(c) fractional (unrounded) annuity horizon for VSLY;
(d) mortality years 2021-2023 valued at constant 2023 life tables and VSLY;
(e) OECD 2025 valuation comparison (rescaling invariance).
Output: data/extended_sensitivities.json
"""
import pandas as pd, numpy as np, json, os
from config import MIDPOINTS_STANDARD as STD, POP
from yll_lib import build_le_lookup, remaining_le

D = os.path.join(os.path.dirname(__file__), '..', 'data')
mort = pd.read_csv(f'{D}/raw/raw_mortality_bysex.csv')
le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
vd = pd.read_csv(f'{D}/vsly_derivation.csv'); vmap = dict(zip(vd.geo, vd.vsly_eur))
bl = pd.read_csv(f'{D}/raw/raw_bladder_c67.csv')
my = pd.read_csv(f'{D}/raw/raw_brain_multiyear.csv')
crd = pd.read_csv(f'{D}/country_results.csv')
BASE_BURDEN = int(crd.cost_vsly.sum()); BASE_YLL = int(crd.yll.sum())
LET = build_le_lookup(le, 'T')
ch = le[le.geo == 'CH']; LECH = build_le_lookup(pd.concat([ch.assign(geo=g) for g in vd.geo]), 'T')
R = {}


def yll_frame(df, dcol, LL, r=None):
    rows = []
    m = df[df.age != 'TOTAL']
    if 'sex' in m.columns: m = m[m.sex == 'T']
    for _, x in m.iterrows():
        d = x[dcol]
        if pd.isna(d) or d == 0: continue
        e = remaining_le(LL.get(x.geo, {}), STD[x.age])
        rows.append({'geo': x.geo, 'yll': d * (e if r is None else (1 - (1 + r) ** (-e)) / r), 'd': d})
    return pd.DataFrame(rows)


def burden_from(df):
    s = df.groupby('geo').yll.sum().round(0)
    return int(s.sum()), int((s * pd.Series(vmap)).dropna().sum())


blm = bl.rename(columns={'2023': 'deaths'})
# (a) discounted life years
bY, bC = burden_from(yll_frame(mort, 'deaths', LET, 0.03)); lY, lC = burden_from(yll_frame(blm, 'deaths', LET, 0.03))
R['discounted_yll'] = {'r': 0.03, 'brain_yll': bY, 'brain_burden': bC, 'bladder_burden': lC, 'ratio': round(bC / lC, 2),
                       'brain_pct_vs_base': round((bC - BASE_BURDEN) / BASE_BURDEN * 100, 1)}
# (b) common reference life table
bYc, bCc = burden_from(yll_frame(mort, 'deaths', LECH)); lYc, lCc = burden_from(yll_frame(blm, 'deaths', LECH))
R['common_lifetable'] = {'reference': 'CH (highest observed national life expectancy)', 'brain_yll': bYc,
                         'brain_burden': bCc, 'bladder_burden': lCc, 'ratio': round(bCc / lCc, 2),
                         'brain_pct_vs_base': round((bCc - BASE_BURDEN) / BASE_BURDEN * 100, 1),
                         'yll_pct_vs_base': round((bYc - BASE_YLL) / BASE_YLL * 100, 1)}
# (c) fractional annuity
r = 0.03
def A_frac(T): v = 1 / (1 + r); return (1 - v ** (T + 1)) / (1 - v)
newv = {x.geo: x.vsl_national / A_frac(x.remaining_le_at_median_age) for _, x in vd.iterrows()}
tot = int((crd.set_index('geo').yll * pd.Series(newv)).dropna().sum())
R['fractional_annuity'] = {'brain_burden': tot, 'pct_vs_base': round((tot - BASE_BURDEN) / BASE_BURDEN * 100, 2)}
# (d) 2021-2023 mortality
out = {}
for yr in ['2021', '2022', '2023']:
    sub = my[my.age != 'TOTAL'][['geo', 'age', yr]].dropna()
    rows = [{'geo': x.geo, 'yll': x[yr] * remaining_le(LET.get(x.geo, {}), STD[x.age]), 'd': x[yr]}
            for _, x in sub.iterrows() if x[yr] > 0]
    df = pd.DataFrame(rows); s = df.groupby('geo').yll.sum().round(0)
    dg = df.groupby('geo').d.sum()
    out[yr] = {'deaths': int(df.d.sum()), 'yll': int(s.sum()),
               'burden': int((s * pd.Series(vmap)).dropna().sum()), 'n_geo': int(df.geo.nunique()),
               'deaths_not_in_five_year_bands': int(my[my.age == 'TOTAL'][yr].sum() - df.d.sum()),
               'by_country': {g: {'deaths': int(dg[g]), 'burden': int(s[g] * vmap[g])} for g in s.index}}
mean_burden = int(np.mean([out[y]['burden'] for y in out]))
R['multiyear'] = {'per_year': out, 'mean_burden': mean_burden,
                  'mean_pct_vs_2023': round((mean_burden - BASE_BURDEN) / BASE_BURDEN * 100, 1)}
# (e) OECD 2025 comparison
popw_vsl = float((vd.set_index('geo').vsl_national * pd.Series(POP)).sum() / pd.Series(POP).sum())
R['oecd2025'] = {'popweighted_vsl_used_eur': round(popw_vsl), 'eu_base_vsl_usd_ppp2022_million': 8.4,
                 'ci_95': '7.0-9.8', 'recommended_income_elasticity': 1.0,
                 'note': 'Proportional rescaling of the valuation layer changes all totals by the same factor and leaves cross-cancer ratios and ranks unchanged.'}
json.dump(R, open(f'{D}/extended_sensitivities.json', 'w'), indent=1)
print('Discounted ratio', R['discounted_yll']['ratio'], '| common LT', R['common_lifetable']['brain_burden'],
      R['common_lifetable']['ratio'], '| fractional', R['fractional_annuity']['pct_vs_base'], '| multi-year',
      R['multiyear']['mean_pct_vs_2023'])
