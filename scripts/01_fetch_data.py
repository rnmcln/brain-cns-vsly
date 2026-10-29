#!/usr/bin/env python3
"""Step 1: Fetch all raw data from the Eurostat dissemination API (requires internet).
Outputs to data/raw/: brain/CNS and bladder mortality by sex and age, brain/CNS mortality
2021-2023, all site-specific cancer categories by sex and age (2023), life tables by sex, median age
and GDP per capita. Extraction dates: 1 July 2026 (brain/CNS, bladder, life tables, median age, GDP),
12-13 August 2026 (brain/CNS 2021-2023), 29 October 2026 (all site-specific categories,
population on 1 January 2023)."""
import eurostat, os, datetime
from config import COUNTRIES, YEAR, AGE_BANDS
DATA = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw'); os.makedirs(DATA, exist_ok=True)
gc = 'geo\\TIME_PERIOD'; AG = AGE_BANDS + ['TOTAL']

def mort_by_sex(icd):
    d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10':icd,'unit':'NR','resid':'TOT_IN'})
    return d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG)) & (d['sex'].isin(['T','M','F']))]

print('Fetching brain/CNS (C70-C72) mortality by sex...')
mort_by_sex('C70-C72')[[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'deaths'}).to_csv(f'{DATA}/raw_mortality_bysex.csv', index=False)
print('Fetching bladder (C67) mortality by sex, 2023 and 2024...')
b = mort_by_sex('C67'); b[[gc,'sex','age','2023','2024']].rename(columns={gc:'geo'}).to_csv(f'{DATA}/raw_bladder_c67.csv', index=False)
import pandas as pd
print('Fetching life tables by sex...')
le = eurostat.get_data_df('demo_mlexpec', filter_pars={'unit':'YR'})
le = le[(le[gc].isin(COUNTRIES)) & (le['sex'].isin(['T','M','F']))]
le[[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'le_value'}).dropna().to_csv(f'{DATA}/raw_life_expectancy_bysex.csv', index=False)
print('Fetching median age and GDP per capita...')
md = eurostat.get_data_df('demo_pjanind', filter_pars={'indic_de':'MEDAGEPOP'})
md[md[gc].isin(COUNTRIES)][[gc,YEAR]].rename(columns={gc:'geo',YEAR:'median_age'}).dropna().to_csv(f'{DATA}/raw_median_age.csv', index=False)
g = eurostat.get_data_df('nama_10_pc', filter_pars={'na_item':'B1GQ','unit':'CP_EUR_HAB'})
g[g[gc].isin(COUNTRIES)][[gc,YEAR]].rename(columns={gc:'geo',YEAR:'gdp_pc'}).dropna().to_csv(f'{DATA}/raw_gdp_pc.csv', index=False)
print('Fetching population on 1 January 2023...')
pp = eurostat.get_data_df('demo_pjan', filter_pars={'age':'TOTAL','sex':'T'})
pp[pp[gc].isin(COUNTRIES)][[gc,YEAR]].rename(columns={gc:'geo',YEAR:'population'}).astype({'population':int}).to_csv(f'{DATA}/raw_population_2023.csv', index=False)
print('Done. Extraction date:', datetime.date.today().isoformat())

# --- Brain/CNS mortality 2021-2023 (extracted August 2026) ---
print('Fetching brain/CNS mortality 2021-2023...')
d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10':'C70-C72','sex':'T','unit':'NR','resid':'TOT_IN'})
d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG))][[gc,'age','2021','2022','2023']].rename(columns={gc:'geo'}).to_csv(f'{DATA}/raw_brain_multiyear.csv', index=False)
print('Multi-year fetch done.')

# --- All site-specific cancer categories, by sex, 2023 (extracted October 2026) ---
from config import ALL_SITES, RESIDUAL_CODE
print('Fetching all site-specific cancer categories and the residual category, by sex...')
frames = []
for code in list(ALL_SITES) + [RESIDUAL_CODE, 'C']:
    d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10': code, 'unit': 'NR', 'resid': 'TOT_IN'})
    dd = d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG)) & (d['sex'].isin(['M','F','T']))][[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'deaths'})
    dd['code'] = code; frames.append(dd)
pd.concat(frames).to_csv(f'{DATA}/raw_allsites_bysex.csv', index=False)
print('All-site fetch done. Extraction date:', datetime.date.today().isoformat())

# --- Coverage check for the most recent mortality year (October 2026) ---
from config import NAMES
c = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10': 'C70-C72', 'unit': 'NR', 'resid': 'TOT_IN', 'sex': 'T', 'age': 'TOTAL'})
c = c[c[gc].isin(COUNTRIES)].rename(columns={gc: 'geo'})[['geo', '2023', '2024']]
c['country'] = c.geo.map(NAMES); c['has_2024'] = c['2024'].notna(); c['checked'] = datetime.date.today().isoformat()
c.to_csv(f'{DATA}/coverage_2024_check.csv', index=False)
print('Countries without 2024 data:', int((~c.has_2024).sum()))
