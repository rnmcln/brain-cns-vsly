#!/usr/bin/env python3
"""Step 5: Main Tables 1-3 and Supplementary Tables S1-S10 (CSV + formatted Excel workbook).
All values are read from the derived data files written by steps 2-4, 7 and 8."""
import os, json
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from config import ALL_SITES, SHORT, RESIDUAL_CODE, POP, NAMES, MIDPOINTS_STANDARD as STD, CODE_DISPLAY
cd_ = lambda c: CODE_DISPLAY.get(c, c).replace('-', '\u2013')

D = os.path.join(os.path.dirname(__file__), '..', 'data')
O = os.path.join(os.path.dirname(__file__), '..', 'output'); os.makedirs(O, exist_ok=True)
R = json.load(open(f'{D}/final_results.json')); S = R['sensitivity']
E = json.load(open(f'{D}/extended_sensitivities.json'))
A = json.load(open(f'{D}/allsites_summary.json'))
base = pd.read_csv(f'{D}/allsites_base.csv'); sc = pd.read_csv(f'{D}/allsites_scenarios.csv')
cs = pd.read_csv(f'{D}/country_results.csv').sort_values('country')
vd = pd.read_csv(f'{D}/vsly_derivation.csv'); yll = pd.read_csv(f'{D}/yll_detail.csv')
blad = pd.read_csv(f'{D}/bladder_results.csv').sort_values('country')
mort = pd.read_csv(f'{D}/raw/raw_mortality_bysex.csv'); le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
BR = 'C70-C72'
TD, TY, TC = int(cs.deaths.sum()), int(cs.yll.sum()), int(cs.cost_vsly.sum())
TABLES = {}


def fmt_int(x): return f'{int(round(x)):,}'
def mns(t): return t.replace('-', '\u2212') if isinstance(t, str) else t
import re as _re
def icd(t): return _re.sub(r'(C\d\d)-(C\d\d)', '\\1\u2013\\2', t)


# ---------------- Table 1: 21 cancer sites ----------------
b = base[base.code != RESIDUAL_CODE].sort_values('yll_per_death', ascending=False)
t1 = pd.DataFrame({
    'Cancer site (ICD-10)': [f"{r.site} ({cd_(r.code)})" for r in b.itertuples()],
    'Deaths': [fmt_int(r.deaths) for r in b.itertuples()],
    'Rank by deaths': b.rank_deaths.astype(int).values,
    'Mean age at death (years)': [f'{r.mean_age:.1f}' for r in b.itertuples()],
    'Deaths before age 65 (%)': [f'{r.pct_deaths_u65:.1f}' for r in b.itertuples()],
    'YLL': [fmt_int(r.yll) for r in b.itertuples()],
    'Rank by YLL': b.rank_yll.astype(int).values,
    'YLL per death': [f'{r.yll_per_death:.1f}' for r in b.itertuples()],
    'Rank by YLL per death': b.rank_yll_per_death.astype(int).values,
    'VSLY-valued burden (EUR billion)': [f'{r.burden_eur / 1e9:.1f}' for r in b.itertuples()],
    'Rank by VSLY-valued burden': b.rank_burden_eur.astype(int).values,
})
TABLES['Table 1'] = (t1, 'Table 1. Deaths, years of life lost (YLL) and VSLY-valued mortality burden for 21 cancer sites, 31 European countries, 2023, ordered by YLL per death.',
                     'All sites computed identically: Eurostat 2023 deaths, undiscounted remaining life expectancy at age-band midpoints from national period life tables (both sexes), and country-specific VSLY. Ranks are among the 21 site-specific categories of the Eurostat shortlist (1 = largest); the residual category "other malignant neoplasms" (151,962 deaths) is excluded. Mean age at death is approximate (age-band midpoints). Monetary values in 2024 euros.')

# ---------------- Table 2: countries ----------------
rows = []
for r in cs.itertuples():
    rows.append([r.country, fmt_int(r.deaths), f'{r.deaths / r.population * 1e5:.1f}', fmt_int(r.yll),
                 f'{r.yll / r.deaths:.1f}', f'{r.yll / r.population * 1e5:.0f}', fmt_int(r.cost_vsly / 1e6)])
P = cs.population.sum()
rows.append(['Total', fmt_int(TD), f'{TD / P * 1e5:.1f}', fmt_int(TY), f'{TY / TD:.1f}', f'{TY / P * 1e5:.0f}', fmt_int(TC / 1e6)])
t2 = pd.DataFrame(rows, columns=['Country', 'Deaths', 'Deaths per 100,000', 'YLL', 'YLL per death', 'YLL per 100,000',
                                 'VSLY-valued burden (EUR million)'])
TABLES['Table 2'] = (t2, 'Table 2. Deaths, years of life lost (YLL) and VSLY-valued mortality burden from brain and other CNS cancers (ICD-10 C70-C72) by country, 2023.',
                     'Rates are crude (not age-standardised) and use Eurostat populations on 1 January 2023. Burden in 2024 euros. Totals of deaths and YLL are sums of country values; burden is rounded separately for each row and the total, so displayed rows may not sum exactly to the total.')

# ---------------- Table 3: sensitivity summary ----------------
def srow(key):
    return A['scenarios'][key]
def rng(keys, field):
    v = [A['scenarios'][k][field] for k in keys]; return min(v), max(v)
bb = srow('base')
T3 = []
T3.append(['Base case', '', f"{bb['brain_ypd']:.1f} (1)", f"{bb['brain_yll']:,} ({bb['rank_yll']})",
           f"{bb['brain_burden_eur'] / 1e9:.1f} ({bb['rank_burden']})", ''])
T3.append(['How life years are counted', None, None, None, None, None])
for key, lab, purpose in [
        ('discounted_ly', 'Future life years discounted at 3% per year', 'Health-economic convention in which later life years count less'),
        ('sex_specific', 'Sex-specific deaths and life tables', 'Separate life expectancy for men and women'),
        ('common_lt', 'One reference life table for all countries (Switzerland)', 'Removes national differences in life expectancy')]:
    s = srow(key)
    T3.append([lab, purpose, f"{s['brain_ypd']:.1f} ({s['rank_ypd']})", f"{s['brain_yll']:,} ({s['rank_yll']})",
               f"{s['brain_burden_eur'] / 1e9:.1f} ({s['rank_burden']})", mns(f"{s['brain_burden_pct_vs_base']:+.1f}")])
T3.append(['How life years are valued (YLL unchanged)', None, None, None, None, None])
s = srow('uniform_vsly')
T3.append([f"Same VSLY in every country (EUR {A['median_vsly_eur']:,.0f})", 'Removes income-linked valuation', 'Unchanged', 'Unchanged',
           f"{s['brain_burden_eur'] / 1e9:.1f} ({s['rank_burden']})", mns(f"{s['brain_burden_pct_vs_base']:+.1f}")])
s = srow('vsl_per_death')
T3.append(['Value per death (national VSL, no life-year weighting)', 'Removes the effect of age at death on monetary value', 'Unchanged', 'Unchanged',
           f"{s['brain_burden_eur'] / 1e9:.1f} ({s['rank_burden']})", mns(f"{s['brain_burden_pct_vs_base']:+.1f}")])
lo, hi = rng(['annuity_r0', 'annuity_r15', 'annuity_r5'], 'brain_burden_eur'); plo, phi = rng(['annuity_r0', 'annuity_r15', 'annuity_r5'], 'brain_burden_pct_vs_base')
rk = sorted({A['scenarios'][k]['rank_burden'] for k in ['annuity_r0', 'annuity_r15', 'annuity_r5']})
T3.append(['Discount rate used to convert VSL to VSLY (0%, 1.5%, 5%)', 'Valuation convention', 'Unchanged', 'Unchanged',
           f"{lo / 1e9:.1f} to {hi / 1e9:.1f} ({'/'.join(map(str, rk))})", mns(f"{plo:+.1f}") + ' to ' + mns(f"{phi:+.1f}")])
ks = ['elasticity_08', 'elasticity_10', 'elasticity_12']
lo, hi = rng(ks, 'brain_burden_eur'); plo, phi = rng(ks, 'brain_burden_pct_vs_base')
rk = sorted({A['scenarios'][k]['rank_burden'] for k in ks})
T3.append(['Income elasticity of VSL (0.8, 1.0, 1.2)', 'Transfer of VSL across countries', 'Unchanged', 'Unchanged',
           f"{lo / 1e9:.1f} to {hi / 1e9:.1f} ({'/'.join(map(str, rk))})", mns(f"{plo:+.1f}") + ' to ' + mns(f"{phi:+.1f}")])
IMPL_MAX = max(abs(E['fractional_annuity']['pct_vs_base']), abs(S['integer_mid']['pct']), *[abs((v['burden'] - TC) / TC * 100) for v in E['multiyear']['per_year'].values()])
t3 = pd.DataFrame(T3, columns=['Scenario', 'Purpose', 'YLL per death (rank)', 'YLL (rank)', 'VSLY-valued burden, EUR billion (rank)', 'Change in burden (%)'])
TABLES['Table 3'] = (t3, 'Table 3. Brain and other CNS cancers under alternative assumptions: YLL per death, total YLL and VSLY-valued burden, with rank among 21 cancer sites.',
                     f"Ranks are among the 21 cancer sites recomputed under the same scenario (1 = largest). In every scenario the two highest values of YLL per death belonged to brain and other CNS cancers and cervical cancer; the highest value for any other site in any scenario was {max(A['scenarios'][k]['third_ypd'] for k in A['scenarios']):.1f}. Implementation checks (age-group midpoints rounded down to whole years, mortality years 2021 and 2022, unrounded annuity horizon) changed the burden by at most {IMPL_MAX:.1f}% and are reported in Supplementary Table S3.")

# ---------------- Supplementary tables ----------------
raw = pd.read_csv(f'{D}/raw/raw_allsites_bysex.csv')
desc = dict(ALL_SITES); desc[RESIDUAL_CODE] = 'Other malignant neoplasms (remainder of C00-C97)'
rows = []
for code in list(ALL_SITES) + [RESIDUAL_CODE]:
    d = int(base.loc[base.code == code, 'deaths'].iloc[0])
    rows.append([cd_(code), desc[code], 'Included' if code in ALL_SITES else 'Excluded (residual category)', fmt_int(d)])
allc = int(raw[(raw.code == 'C') & (raw.sex == 'T') & (raw.age != 'TOTAL')].deaths.sum())
rows.append(['C00-C97', 'All malignant neoplasms', 'Check: sum of the rows above', fmt_int(allc)])
TABLES['Table S1'] = (pd.DataFrame(rows, columns=['ICD-10', 'Eurostat shortlist category', 'Status', 'Deaths, 2023']),
                      'Table S1. Cancer categories of the Eurostat cause-of-death shortlist (hlth_cd_aro) and inclusion in the cross-site comparison.',
                      'The 21 included categories are mutually exclusive; together with the residual category they account for all deaths from malignant neoplasms (C00-C97) with a known five-year age group in the 31 countries. Deaths without an age group ({} of all cancer deaths; none for brain and other CNS cancers) are excluded from all counts. Aggregate codes (for example C00-C97) were used only for the check in the last row.'.format(A['deaths_without_age_group'].get('C', 0)))
s1 = vd[['country', 'geo', 'vsl_national', 'median_age', 'remaining_le_at_median_age', 'discount_rate', 'annuity_factor', 'vsly_eur']].sort_values('country').copy()
s1.columns = ['Country', 'ISO', 'National VSL (EUR)', 'Median age (years)', 'Remaining life expectancy at median age (years)', 'Discount rate', 'Annuity factor', 'VSLY (EUR)']
for c in ['National VSL (EUR)', 'VSLY (EUR)']: s1[c] = s1[c].map(fmt_int)
TABLES['Table S2'] = (s1, 'Table S2. Country-specific values of a statistical life year (VSLY) and the parameters used to reconstruct national VSL.',
                      'VSLY values are those published by Bencina et al. (2026, Table 1), in 2024 euros, and are used unchanged in the base case. Median age is the general-population median age on 1 January 2023 (Eurostat demo_pjanind). Remaining life expectancy at the median age is interpolated from the 2023 Eurostat life table for both sexes. The annuity factor is A = sum over t = 0 to T of 1.03^-t, with T the remaining life expectancy rounded to whole years (round half to even). National VSL, needed only for the valuation scenarios, was reconstructed as VSLY multiplied by A.')
# S3 full scenario list
rows = []
lab = {k: v['label'] for k, v in A['scenarios'].items()}
for key in A['scenarios']:
    s = A['scenarios'][key]
    bl = sc[(sc.scenario == key) & (sc.code == 'C67')].iloc[0]
    rows.append([s['label'], fmt_int(s['brain_yll']), f"{s['brain_ypd']:.2f}", f"{s['brain_burden_eur'] / 1e9:.2f}",
                 '' if key == 'base' else mns(f"{s['brain_burden_pct_vs_base']:+.1f}"), s['rank_ypd'], s['rank_yll'], s['rank_burden'],
                 f"{s['brain_burden_eur'] / bl.burden_eur:.2f}"])
rows.append(['Uniform VSLY (mean of country values, EUR {:,})'.format(S['uniform']['mean_v']), fmt_int(TY), f'{TY / TD:.2f}', f"{S['uniform']['mean'] / 1e9:.2f}", mns(f"{S['uniform']['mean_pct']:+.1f}"), '', '', '', ''])
rows.append(['Unrounded annuity horizon', fmt_int(TY), f'{TY / TD:.2f}', f"{E['fractional_annuity']['brain_burden'] / 1e9:.2f}", mns(f"{E['fractional_annuity']['pct_vs_base']:+.1f}"), '', '', '', ''])
for yr, v in E['multiyear']['per_year'].items():
    if yr == '2023': continue
    rows.append([f'Mortality year {yr} (2023 life tables and VSLY)', fmt_int(v['yll']), f"{v['yll'] / v['deaths']:.2f}", f"{v['burden'] / 1e9:.2f}", mns(f"{(v['burden'] - TC) / TC * 100:+.1f}"), '', '', '', ''])
rows.append(['Mean of mortality years 2021\u20132023', '', '', f"{E['multiyear']['mean_burden'] / 1e9:.2f}", mns(f"{E['multiyear']['mean_pct_vs_2023']:+.1f}"), '', '', '', ''])
TABLES['Table S3'] = (pd.DataFrame(rows, columns=['Scenario', 'YLL', 'YLL per death', 'VSLY-valued burden (EUR billion)', 'Change vs base (%)',
                                                  'Rank by YLL per death (of 21)', 'Rank by YLL (of 21)', 'Rank by burden (of 21)', 'Ratio to bladder cancer burden']),
                      'Table S3. Brain and other CNS cancers: all sensitivity analyses and implementation checks.',
                      'Ranks are among the 21 cancer sites recomputed under the same scenario; blank where the scenario was computed for brain and other CNS cancers only. The ratio to bladder cancer compares the two cancers under the same scenario (the bladder comparator links the analysis to the published VSLY estimate of Bencina et al.). Under the annuitised-VSL convention a higher discount rate lowers the annuity factor and raises VSLY, so the burden rises with the rate.')
# S4 YLL per death by site under scenarios
piv = sc[sc.scenario.isin(['base', 'discounted_ly', 'sex_specific', 'common_lt'])].pivot_table(index='site', columns='scenario', values='yll_per_death')
rk = sc[sc.scenario.isin(['base', 'discounted_ly', 'sex_specific', 'common_lt'])].pivot_table(index='site', columns='scenario', values='rank_yll_per_death')
piv = piv.sort_values('base', ascending=False)
rows = [[s] + [f"{piv.loc[s, c]:.1f} ({int(rk.loc[s, c])})" for c in ['base', 'discounted_ly', 'sex_specific', 'common_lt']] for s in piv.index]
TABLES['Table S4'] = (pd.DataFrame(rows, columns=['Cancer site', 'Base case', 'Discounted life years (3%)', 'Sex-specific life tables', 'Common reference life table']),
                      'Table S4. YLL per death (rank among 21 sites) for every cancer site under the scenarios that change how life years are counted.',
                      'Discounted life years value each death by the present value at 3% of its remaining life expectancy. Sex-specific life tables generally raise YLL per death for cancers occurring mainly in women, whose life expectancy is higher, and lower it for cancers occurring mainly in men.')
# S5 age bands (brain)
lab_age = {'Y_LT1': '<1', 'Y1-4': '1-4', 'Y_GE95': '95+'}
g = yll.groupby('age').agg(deaths=('deaths', 'sum'), yll=('yll', 'sum')).reindex(list(STD)).reset_index()
rows = [[lab_age.get(a, a[1:]), STD[a], fmt_int(d), f'{d / TD * 100:.2f}', fmt_int(y), f'{y / TY * 100:.2f}', f'{y / d:.1f}'] for a, d, y in g.values]
rows.append(['Total', '', fmt_int(TD), '100.00', fmt_int(TY), '100.00', f'{TY / TD:.1f}'])
TABLES['Table S5'] = (pd.DataFrame(rows, columns=['Age group (years)', 'Midpoint (years)', 'Deaths', 'Deaths (%)', 'YLL', 'YLL (%)', 'YLL per death']),
                      'Table S5. Deaths and YLL from brain and other CNS cancers by age group, 31 countries, 2023 (data underlying Figure 1).',
                      'YLL by age group are computed from unrounded row-level values; the total is the sum of country-level integer YLL.')
# S6 country metrics
rows = [[r.country, fmt_int(r.vsly), f'{r.yll / r.population * 1e5:.0f}', fmt_int(r.cost_per_capita), fmt_int(r.cost_per_death)] for r in cs.itertuples()]
TABLES['Table S6'] = (pd.DataFrame(rows, columns=['Country', 'VSLY (EUR)', 'YLL per 100,000', 'VSLY-valued burden per capita (EUR)', 'VSLY-valued burden per death (EUR)']),
                      'Table S6. Country-level valuation metrics for brain and other CNS cancers, 2023.',
                      'Per-capita and per-death values combine mortality, national life expectancy and income-linked valuation; they are accounting ratios and are not age-standardised.')
# S7 sex-specific by country
piv = mort[mort.age != 'TOTAL'].pivot_table(index=['geo', 'age'], columns='sex', values='deaths', aggfunc='sum').reset_index().fillna(0)
from yll_lib import build_le_lookup, remaining_le
LL = {s: build_le_lookup(le, s) for s in 'MFT'}
piv['U'] = (piv['T'] - piv['M'] - piv['F']).clip(lower=0)
out = []
for geo, gg in piv.groupby('geo'):
    m = sum(r.M * remaining_le(LL['M'][geo], STD[r.age]) for r in gg.itertuples())
    f = sum(r.F * remaining_le(LL['F'][geo], STD[r.age]) for r in gg.itertuples())
    u = sum(r.U * remaining_le(LL['T'][geo], STD[r.age]) for r in gg.itertuples())
    out.append([NAMES[geo], int(gg.M.sum()), round(m), int(gg.F.sum()), round(f), round(m + f + u),
                int(cs.loc[cs.geo == geo, 'yll'].iloc[0])])
out = sorted(out)
tot = ['Total'] + [sum(r[i] for r in out) for i in range(1, 7)]
rows = [[r[0]] + [fmt_int(x) for x in r[1:]] for r in out + [tot]]
TABLES['Table S7'] = (pd.DataFrame(rows, columns=['Country', 'Male deaths', 'Male YLL', 'Female deaths', 'Female YLL', 'YLL, sex-specific', 'YLL, base case']),
                      'Table S7. Brain and other CNS cancers: YLL with sex-specific mortality and life tables, by country.',
                      'Deaths of unknown sex are valued with total-population life tables so that all deaths are retained. Country values are rounded for display.')
# S8 bladder comparator and Shapley
B8 = R['bladder2023']; BP = R['bencina_pub']; SH = R['shapley']
rows = [['Countries', '31', '31', '32 (including the United Kingdom)'], ['Reference year', '2023', '2023', '2024'],
        ['Deaths', fmt_int(TD), fmt_int(B8['deaths']), fmt_int(BP['deaths'])],
        ['YLL', fmt_int(TY), fmt_int(B8['yll']), fmt_int(BP['yll'])],
        ['YLL per death', f'{TY / TD:.1f}', f"{B8['yll'] / B8['deaths']:.1f}", f"{BP['ypd_32']:.1f}"],
        ['Mean age at death (years)', f"{R['brain']['meanage']:.1f}", f"{B8['meanage']:.1f}", 'Not reported'],
        ['VSLY-valued burden (EUR billion)', f'{TC / 1e9:.1f}', f"{B8['burden'] / 1e9:.1f}", f"{BP['burden'] / 1e9:.1f}"],
        ['Average VSLY per YLL (EUR)', fmt_int(TC / TY), fmt_int(B8['burden'] / B8['yll']), fmt_int(BP['burden'] / BP['yll'])],
        ['Shapley decomposition of the difference between brain/CNS and recomputed bladder burden', f"EUR {SH['diff'] / 1e9:.1f} billion", '', ''],
        ['  Difference in YLL per death', mns(f"{SH['components']['ypd']['pct']:+.1f}%"), '', ''],
        ['  Difference in number of deaths', mns(f"{SH['components']['deaths']['pct']:+.1f}%"), '', ''],
        ['  Difference in average VSLY per YLL', mns(f"{SH['components']['avg']['pct']:+.1f}%"), '', '']]
TABLES['Table S8'] = (pd.DataFrame(rows, columns=['Quantity', 'Brain and other CNS (this study)', 'Bladder, recomputed (this study)', 'Bladder, published (Bencina et al.)']),
                      'Table S8. Brain and other CNS cancers compared with bladder cancer recomputed under the same method and with the published bladder estimate; Shapley decomposition of the difference.',
                      'Total burden is the product of deaths, YLL per death and average VSLY per YLL. The Shapley value of each factor is its marginal contribution to the burden difference, averaged over all 3! = 6 orders in which the three factors can be switched from their bladder to their brain/CNS values (exact computation on pooled 31-country totals); the three contributions sum to the total difference. The published bladder YLL per death is about half the undiscounted remaining life expectancy at death used here; discounting at 3% lowers the recomputed value only to {:.1f}, so the published figure reflects a different YLL construction. At the 1 July 2026 extraction, for the {} countries with data for both years, bladder cancer deaths changed by {:+.1f}% between 2023 and 2024.'.format(R['bladder_ypd_discounted3pct'], R['refyear']['n'], R['refyear']['pct']))
rows = [[r.country, fmt_int(r.deaths), fmt_int(r.yll), fmt_int(r.vsly), fmt_int(r.cost / 1e6)] for r in blad.itertuples()]
rows.append(['Total', fmt_int(blad.deaths.sum()), fmt_int(blad.yll.sum()), '', fmt_int(blad.cost.sum() / 1e6)])
TABLES['Table S9'] = (pd.DataFrame(rows, columns=['Country', 'Deaths', 'YLL', 'VSLY (EUR)', 'VSLY-valued burden (EUR million)']),
                      'Table S9. Bladder cancer (C67) recomputed under the identical method, by country, 2023.', '2024 euros. Burden is rounded separately for each row and the total, so displayed rows may not sum exactly to the total.')
PY = E['multiyear']['per_year']; yrs = list(PY)
rows = []
for g in sorted(PY['2023']['by_country'], key=lambda g: NAMES[g]):
    rows.append([NAMES[g] + (' *' if POP[g] < 2_000_000 else '')] + [fmt_int(PY[y]['by_country'][g]['deaths']) for y in yrs] + [fmt_int(PY[y]['by_country'][g]['burden'] / 1e6) for y in yrs])
rows.append(['Total'] + [fmt_int(PY[y]['deaths']) for y in yrs] + [fmt_int(PY[y]['burden'] / 1e6) for y in yrs])
TABLES['Table S10'] = (pd.DataFrame(rows, columns=['Country'] + [f'Deaths {y}' for y in yrs] + [f'Burden {y} (EUR million)' for y in yrs]),
                       'Table S10. Brain and other CNS cancers by country, mortality years 2021-2023, valued with 2023 life tables and VSLY.',
                       'Life tables, VSLY and populations are held at 2023 values so that differences between years reflect mortality only. * Countries with fewer than two million inhabitants. All 31 countries reported data for each year. Deaths not reported in five-year age groups ({} in 2021, {} in 2022, {} in 2023; in 2021 and 2022 these are deaths under age 25 that Eurostat reports only in aggregated age groups for Cyprus, Luxembourg, Malta and Iceland) do not contribute YLL. Burden is rounded separately for each row and the total.'.format(*[PY[y]['deaths_not_in_five_year_bands'] for y in yrs]))

# ---------------- typography: en dash in numeric and ICD ranges ----------------
def dash(t):
    if not isinstance(t, str): return t
    t = _re.sub(r'(C\d\d)-(C\d\d)', '\\1\u2013\\2', t)
    t = _re.sub(r'(?<=\d)-(?=\d)', '\u2013', t)
    return _re.sub(r'(?<=[\s(])-(?=\d)', '\u2212', t)
ABBR = ' CNS, central nervous system; VSL, value of a statistical life; VSLY, value of a statistical life year; YLL, years of life lost.'
TABLES = {k: (df, c, n + (ABBR if k in ('Table 1', 'Table 2', 'Table 3') else '')) for k, (df, c, n) in TABLES.items()}
TABLES = {k: (df.map(dash), dash(c), dash(n)) for k, (df, c, n) in TABLES.items()}

# ---------------- write ----------------
names = {'Table 1': 'table1', 'Table 2': 'table2', 'Table 3': 'table3'}
for k, (df, cap, note) in TABLES.items():
    fn = names.get(k, k.replace('Table ', 'table'))
    df.to_csv(f'{O}/{fn}.csv', index=False)
json.dump({k: {'caption': c, 'note': n} for k, (_, c, n) in TABLES.items()}, open(f'{O}/table_captions.json', 'w'), indent=1)

wb = Workbook(); wb.remove(wb.active); wb.properties.creator = 'Aaron Lawson McLean'; wb.properties.lastModifiedBy = 'Aaron Lawson McLean'
thin = Side('thin', color='808080')
for k, (df, cap, note) in TABLES.items():
    ws = wb.create_sheet(k)
    ws.cell(row=1, column=1, value=cap).font = Font(name='Arial', bold=True, size=10)
    for j, h in enumerate(df.columns, 1):
        c = ws.cell(row=3, column=j, value=h); c.font = Font(name='Arial', bold=True, size=9)
        c.alignment = Alignment(wrap_text=True, vertical='bottom'); c.border = Border(top=thin, bottom=thin)
        ws.column_dimensions[get_column_letter(j)].width = max(12, min(48, max(len(str(h)), df[h].astype(str).str.len().max()) + 2))
    for i, row in enumerate(df.itertuples(index=False), 4):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=None if v is None else v); c.font = Font(name='Arial', size=9)
    ws.cell(row=len(df) + 5, column=1, value=note).font = Font(name='Arial', italic=True, size=8)
wb.save(f'{O}/tables.xlsx')
print('Tables written:', ', '.join(TABLES))
print(t1.to_string(index=False)); print(t3.to_string(index=False))
