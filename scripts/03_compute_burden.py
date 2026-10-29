#!/usr/bin/env python3
"""Step 3: Valuation parameters and brain/CNS burden.
(a) data/vsly_derivation.csv: published country VSLY (Bencina et al. 2026, Table 1;
    data/raw/vsly_bencina2026.csv), general-population median age (Eurostat demo_pjanind, 2023),
    remaining life expectancy at the median age (linear interpolation in the 2023 Eurostat life
    table, both sexes), annuity-due factor A = sum_{t=0}^{T} 1.03^-t with T rounded to whole years
    (round half to even), and national VSL reconstructed as VSLY x A. The base case uses the
    published VSLY directly; reconstructed VSL is used only in the valuation scenarios.
(b) data/country_results.csv: brain/CNS deaths, YLL and VSLY-valued burden by country."""
import pandas as pd, os
from config import NAMES, POP
from yll_lib import build_le_lookup, remaining_le
D = os.path.join(os.path.dirname(__file__), '..', 'data')
R_VSLY = 0.03
pub = pd.read_csv(f'{D}/raw/vsly_bencina2026.csv')
med = dict(pd.read_csv(f'{D}/raw/raw_median_age.csv').values)
LT = build_le_lookup(pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv'), 'T')
vd = pub.copy()
vd['median_age'] = vd.geo.map(med)
vd['remaining_le_at_median_age'] = [round(remaining_le(LT[g], a), 2) for g, a in zip(vd.geo, vd.median_age)]
vd['discount_rate'] = R_VSLY
vd['annuity_factor'] = [round(sum((1 + R_VSLY) ** -t for t in range(int(round(T)) + 1)), 4) for T in vd.remaining_le_at_median_age]
vd['vsl_national'] = (vd.vsly_eur * vd.annuity_factor).round(0).astype(int)
vd = vd[['geo', 'country', 'vsl_national', 'median_age', 'remaining_le_at_median_age', 'discount_rate', 'annuity_factor', 'vsly_eur']]
vd.to_csv(f'{D}/vsly_derivation.csv', index=False)
yll = pd.read_csv(f'{D}/yll_detail.csv')
vmap = dict(zip(vd.geo, vd.vsly_eur))
cs = yll.groupby('geo').agg(deaths=('deaths','sum'), yll=('yll','sum')).reset_index()
lt = yll[yll.below_65].groupby('geo').agg(deaths_lt65=('deaths','sum'), yll_lt65=('yll','sum')).reset_index()
cs = cs.merge(lt, on='geo', how='left').fillna(0)
cs['deaths']=cs.deaths.astype(int); cs['yll']=cs.yll.round(0).astype(int)
cs['deaths_lt65']=cs.deaths_lt65.astype(int); cs['yll_lt65']=cs.yll_lt65.round(0).astype(int)
cs['country']=cs.geo.map(NAMES); cs['vsly']=cs.geo.map(vmap)
cs['cost_vsly']=cs.yll*cs.vsly; cs['cost_vsly_lt65']=cs.yll_lt65*cs.vsly
cs['population']=cs.geo.map(POP)
cs['cost_per_capita']=cs.cost_vsly/cs.population; cs['cost_per_death']=cs.cost_vsly/cs.deaths
cs['yll_per_death']=cs.yll/cs.deaths; cs['deaths_per_100k']=cs.deaths/cs.population*100000
cs.sort_values('cost_vsly', ascending=False).to_csv(f'{D}/country_results.csv', index=False)
print(f"Deaths {cs.deaths.sum()} | YLL {cs.yll.sum()} | Burden EUR {cs.cost_vsly.sum():,.0f} | Median/capita EUR {cs.cost_per_capita.median():,.0f}")
