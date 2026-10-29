#!/usr/bin/env python3
"""Step 8: all 21 site-specific cancer categories of the Eurostat shortlist.

For every category: deaths, approximate mean age at death, share of deaths before 65, YLL,
YLL per death and VSLY-valued burden under the base case, and the same quantities under the
scenarios that change how life years are counted (discounted life years, sex-specific life
tables, common reference life table, integer midpoints) or how they are valued (uniform VSLY,
valuation per death without life-year weighting, annuity discount rate, VSL income elasticity).

Inputs : data/raw/raw_allsites_bysex.csv, raw_life_expectancy_bysex.csv, raw_gdp_pc.csv,
         data/vsly_derivation.csv
Outputs: data/allsites_base.csv, data/allsites_scenarios.csv, data/allsites_summary.json
"""
import os, json
import numpy as np, pandas as pd
from config import (MIDPOINTS_STANDARD as STD, MIDPOINTS_INTEGER as INT, ALL_SITES, RESIDUAL_CODE,
                    SHORT, POP)
from yll_lib import build_le_lookup, remaining_le

D = os.path.join(os.path.dirname(__file__), '..', 'data')
raw0 = pd.read_csv(f'{D}/raw/raw_allsites_bysex.csv')
raw = raw0[raw0.age != 'TOTAL'].copy()
raw['deaths'] = raw.deaths.fillna(0)
le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
vd = pd.read_csv(f'{D}/vsly_derivation.csv')
gdp = dict(pd.read_csv(f'{D}/raw/raw_gdp_pc.csv').values)
VSLY = dict(zip(vd.geo, vd.vsly_eur)); VSL = dict(zip(vd.geo, vd.vsl_national))
A_BASE = dict(zip(vd.geo, vd.annuity_factor)); T_LE = dict(zip(vd.geo, vd.remaining_le_at_median_age))
LL = {s: build_le_lookup(le, s) for s in 'TMF'}
ch = le[le.geo == 'CH']
LL_CH = build_le_lookup(pd.concat([ch.assign(geo=g) for g in vd.geo]), 'T')
R_DISC = 0.03
CODES = list(ALL_SITES)


def life_years(e, disc=None):
    return e if disc is None else (1 - (1 + disc) ** (-e)) / disc


def country_yll(code, mode='base'):
    """Country-level deaths and YLL. Row-level YLL are summed by country and rounded to integers
    with pandas half-to-even rounding, exactly as in steps 3-4 and 7."""
    g = raw[raw.code == code]
    rows = []
    if mode == 'sex':
        pv = g.pivot_table(index=['geo', 'age'], columns='sex', values='deaths', aggfunc='sum').fillna(0)
        for c in 'MFT':
            if c not in pv: pv[c] = 0
        pv['U'] = (pv['T'] - pv['M'] - pv['F']).clip(lower=0)
        for (geo, a), r in pv.iterrows():
            for col, s in (('M', 'M'), ('F', 'F'), ('U', 'T')):
                if r[col] > 0:
                    rows.append((geo, r[col], r[col] * remaining_le(LL[s].get(geo, {}), STD[a])))
    else:
        t = g[g.sex == 'T']
        mids = INT if mode == 'integer' else STD
        lk = LL_CH if mode == 'common' else LL['T']
        disc = R_DISC if mode == 'discounted' else None
        for _, r in t.iterrows():
            if r.deaths <= 0: continue
            e = remaining_le(lk.get(r.geo, {}), mids[r.age])
            rows.append((r.geo, r.deaths, r.deaths * life_years(e, disc)))
    x = pd.DataFrame(rows, columns=['geo', 'deaths', 'yll']).groupby('geo').sum()
    return pd.DataFrame({'geo': x.index, 'deaths': x.deaths.astype(int).values,
                         'yll': x.yll.round(0).astype(int).values})


def vsly_rate(rate):
    """Re-annuitise national VSL at an alternative discount rate (annuity-due, t = 0..round(T))."""
    out = {}
    for geo in VSL:
        T = int(round(T_LE[geo]))
        A = (T + 1) if rate == 0 else sum((1 + rate) ** (-t) for t in range(T + 1))
        out[geo] = VSL[geo] / A
    return out


def vsly_elasticity(eps):
    vde = VSL['DE']
    return {g: vde * (gdp[g] / gdp['DE']) ** eps / A_BASE[g] for g in VSL}


def summarise(df, vmap=None, per_death_vsl=False):
    deaths, yll = int(df.deaths.sum()), int(df.yll.sum())
    if per_death_vsl:
        burden = float((df.set_index('geo').deaths * pd.Series(VSL)).dropna().sum())
    else:
        vm = VSLY if vmap is None else vmap
        burden = float((df.set_index('geo').yll * pd.Series(vm)).dropna().sum())
    return deaths, yll, burden


# ---------------- base case ----------------
base_rows = []
for code in CODES + [RESIDUAL_CODE]:
    t = raw[(raw.code == code) & (raw.sex == 'T')]
    w = t.groupby('age').deaths.sum()
    mids = np.array([STD[a] for a in w.index]); wd = w.values
    mean_age = float(np.average(mids, weights=wd))
    pct_u65 = float(wd[mids < 65].sum() / wd.sum() * 100)
    cy = country_yll(code)
    d, y, b = summarise(cy)
    # YLL before 65
    lt = t[t.age.map(STD) < 65]
    y65 = sum(r.deaths * remaining_le(LL['T'].get(r.geo, {}), STD[r.age]) for _, r in lt.iterrows())
    base_rows.append(dict(code=code, site=SHORT[code], deaths=d, mean_age=round(mean_age, 1),
                          pct_deaths_u65=round(pct_u65, 1), yll=y, yll_per_death=round(y / d, 4),
                          pct_yll_u65=round(y65 / y * 100, 1), burden_eur=round(b),
                          avg_vsly_per_yll=round(b / y, 1)))
base = pd.DataFrame(base_rows)
ranked = base[base.code != RESIDUAL_CODE].copy()
for k in ['deaths', 'yll', 'yll_per_death', 'burden_eur']:
    ranked[f'rank_{k}'] = ranked[k].rank(ascending=False, method='min').astype(int)
base = base.merge(ranked[['code'] + [c for c in ranked if c.startswith('rank_')]], on='code', how='left')
base.to_csv(f'{D}/allsites_base.csv', index=False)

# ---------------- scenarios ----------------
SCEN = [
    ('base', 'Base case', 'base', None, False),
    ('discounted_ly', 'Remaining life years discounted at 3%', 'discounted', None, False),
    ('sex_specific', 'Sex-specific mortality and life tables', 'sex', None, False),
    ('common_lt', 'Common reference life table (Switzerland)', 'common', None, False),
    ('integer_mid', 'Age-group midpoints rounded down to whole years', 'integer', None, False),
    ('uniform_vsly', 'Uniform VSLY (median of country values)', 'base', 'uniform', False),
    ('vsl_per_death', 'Valuation per death (national VSL, no life-year weighting)', 'base', None, True),
    ('annuity_r0', 'Annuity discount rate 0%', 'base', vsly_rate(0.0), False),
    ('annuity_r15', 'Annuity discount rate 1.5%', 'base', vsly_rate(0.015), False),
    ('annuity_r5', 'Annuity discount rate 5%', 'base', vsly_rate(0.05), False),
    ('elasticity_08', 'VSL income elasticity 0.8', 'base', vsly_elasticity(0.8), False),
    ('elasticity_10', 'VSL income elasticity 1.0', 'base', vsly_elasticity(1.0), False),
    ('elasticity_12', 'VSL income elasticity 1.2', 'base', vsly_elasticity(1.2), False),
]
median_vsly = float(np.median(list(VSLY.values())))
cache = {}
rows = []
for key, label, mode, vm, pdv in SCEN:
    for code in CODES:
        if (code, mode) not in cache: cache[(code, mode)] = country_yll(code, mode)
        cy = cache[(code, mode)]
        vmap = {g: median_vsly for g in VSLY} if isinstance(vm, str) and vm == 'uniform' else vm
        d, y, b = summarise(cy, vmap, pdv)
        rows.append(dict(scenario=key, label=label, code=code, site=SHORT[code], deaths=d, yll=y,
                         yll_per_death=y / d, burden_eur=b))
sc = pd.DataFrame(rows)
for k in ['yll', 'yll_per_death', 'burden_eur']:
    sc[f'rank_{k}'] = sc.groupby('scenario')[k].rank(ascending=False, method='min').astype(int)
sc['rank_deaths'] = sc.groupby('scenario')['deaths'].rank(ascending=False, method='min').astype(int)
sc.to_csv(f'{D}/allsites_scenarios.csv', index=False)

# ---------------- summary for the manuscript ----------------
B = 'C70-C72'
summ = {'n_sites': len(CODES), 'median_vsly_eur': median_vsly, 'scenarios': {}}
bb = sc[(sc.scenario == 'base') & (sc.code == B)].iloc[0]
for key, label, *_ in SCEN:
    s = sc[sc.scenario == key].sort_values('yll_per_death', ascending=False)
    r = s[s.code == B].iloc[0]
    others = s[s.code != B]
    top_other = others.iloc[0]
    third = s.iloc[2]
    summ['scenarios'][key] = dict(
        label=label, brain_yll=int(r.yll), brain_ypd=round(r.yll_per_death, 4),
        brain_burden_eur=round(r.burden_eur), brain_burden_pct_vs_base=round((r.burden_eur - bb.burden_eur) / bb.burden_eur * 100, 1),
        brain_yll_pct_vs_base=round((r.yll - bb.yll) / bb.yll * 100, 1),
        rank_deaths=int(r.rank_deaths), rank_yll=int(r.rank_yll), rank_ypd=int(r.rank_yll_per_death),
        rank_burden=int(r.rank_burden_eur),
        highest_other_ypd_site=top_other.site, highest_other_ypd=round(top_other.yll_per_death, 4),
        third_ypd_site=third.site, third_ypd=round(third.yll_per_death, 4),
        burden_rank_equals_yll_rank_all_sites=bool((s.rank_burden_eur == s.rank_yll).all()))
# rank concordance between YLL and VSLY burden in the base case
bs = sc[sc.scenario == 'base']
summ['base_rank_discordant_sites'] = bs.loc[bs.rank_yll != bs.rank_burden_eur, ['site', 'rank_yll', 'rank_burden_eur']].to_dict('records')
summ['base_spearman_yll_burden'] = round(float(bs.yll.rank().corr(bs.burden_eur.rank())), 4)
# country-level YLL per death (brain/CNS) and national life expectancy at age 65
_cs = pd.read_csv(f'{D}/country_results.csv').set_index('geo')
_e65 = le[(le.sex == 'T') & (le.age == 'Y65')].set_index('geo').le_value
summ['country_ypd_corr_e65'] = round(float((_cs.yll / _cs.deaths).corr(_e65.reindex(_cs.index))), 2)
_tot = raw0[(raw0.sex == 'T') & (raw0.age == 'TOTAL')].groupby('code').deaths.sum()
_band = raw[raw.sex == 'T'].groupby('code').deaths.sum()
summ['deaths_without_age_group'] = {c: int(v) for c, v in (_tot - _band).items() if v != 0}
summ['partition_check'] = {'sum_21_plus_residual': int(base.deaths.sum()),
                           'all_malignant_C': int(raw[(raw.code == 'C') & (raw.sex == 'T')].deaths.sum())}
json.dump(summ, open(f'{D}/allsites_summary.json', 'w'), indent=1)

print(base[['site', 'deaths', 'mean_age', 'yll', 'yll_per_death', 'rank_deaths', 'rank_yll', 'rank_yll_per_death', 'rank_burden_eur']].sort_values('yll_per_death', ascending=False).to_string(index=False))
for k, v in summ['scenarios'].items():
    print(f"{k:15s} brain ypd {v['brain_ypd']:6.2f} rank_ypd {v['rank_ypd']:2d} rank_yll {v['rank_yll']:2d} rank_burden {v['rank_burden']:2d} burden {v['brain_burden_eur']/1e9:6.1f}bn ({v['brain_burden_pct_vs_base']:+.1f}%) | top other {v['highest_other_ypd_site']} {v['highest_other_ypd']:.2f}; third {v['third_ypd_site']} {v['third_ypd']:.2f}")
print('discordant YLL vs burden ranks (base):', summ['base_rank_discordant_sites'], 'rho', summ['base_spearman_yll_burden'])
print('partition', summ['partition_check'])
