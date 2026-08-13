#!/usr/bin/env python3
"""Step 1: Fetch all raw data from the Eurostat dissemination API (requires internet).
Outputs to data/raw/: brain and bladder mortality by sex/age, seven further cancers by age,
life tables by sex, median age, and GDP per capita."""
import eurostat, os, datetime
from config import COUNTRIES, YEAR, AGE_BANDS, CANCER_CODES
DATA = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw'); os.makedirs(DATA, exist_ok=True)
gc = 'geo\\TIME_PERIOD'; AG = AGE_BANDS + ['TOTAL']

def mort_by_sex(icd):
    d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10':icd,'unit':'NR','resid':'TOT_IN'})
    return d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG)) & (d['sex'].isin(['T','M','F']))]

print('Fetching brain/CNS (C70-C72) mortality by sex...')
mort_by_sex('C70-C72')[[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'deaths'}).to_csv(f'{DATA}/raw_mortality_bysex.csv', index=False)
print('Fetching bladder (C67) mortality by sex, 2023 and 2024...')
b = mort_by_sex('C67'); b[[gc,'sex','age','2023','2024']].rename(columns={gc:'geo'}).to_csv(f'{DATA}/raw_bladder_c67.csv', index=False)
print('Fetching seven further cancers (total sex)...')
frames = []
for name, code in CANCER_CODES.items():
    d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10':code,'sex':'T','unit':'NR','resid':'TOT_IN'})
    dd = d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG))][[gc,'age',YEAR]].rename(columns={gc:'geo',YEAR:'deaths'})
    dd['cancer'] = name; dd['code'] = code; frames.append(dd)
import pandas as pd
pd.concat(frames).to_csv(f'{DATA}/raw_multicancer.csv', index=False)
print('Fetching life tables by sex...')
le = eurostat.get_data_df('demo_mlexpec', filter_pars={'unit':'YR'})
le = le[(le[gc].isin(COUNTRIES)) & (le['sex'].isin(['T','M','F']))]
le[[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'le_value'}).dropna().to_csv(f'{DATA}/raw_life_expectancy_bysex.csv', index=False)
print('Fetching median age and GDP per capita...')
md = eurostat.get_data_df('demo_pjanind', filter_pars={'indic_de':'MEDAGEPOP'})
md[md[gc].isin(COUNTRIES)][[gc,YEAR]].rename(columns={gc:'geo',YEAR:'median_age'}).dropna().to_csv(f'{DATA}/raw_median_age.csv', index=False)
g = eurostat.get_data_df('nama_10_pc', filter_pars={'na_item':'B1GQ','unit':'CP_EUR_HAB'})
g[g[gc].isin(COUNTRIES)][[gc,YEAR]].rename(columns={gc:'geo',YEAR:'gdp_pc'}).dropna().to_csv(f'{DATA}/raw_gdp_pc.csv', index=False)
print('Done. Extraction date:', datetime.date.today().isoformat())

# --- Revision additions (August 2026): sex-specific comparator mortality and brain 2021-2023 ---
print('Fetching sex-specific mortality for eight comparator cancers...')
codes = dict(CANCER_CODES); codes['Bladder'] = 'C67'
frames = []
for name, code in codes.items():
    d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10': code, 'unit': 'NR', 'resid': 'TOT_IN'})
    dd = d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG)) & (d['sex'].isin(['M','F','T']))][[gc,'sex','age',YEAR]].rename(columns={gc:'geo',YEAR:'deaths'})
    dd['cancer'] = name; dd['code'] = code; frames.append(dd)
pd.concat(frames).to_csv(f'{DATA}/raw_multicancer_bysex.csv', index=False)
print('Fetching brain/CNS mortality 2021-2023...')
d = eurostat.get_data_df('hlth_cd_aro', filter_pars={'icd10':'C70-C72','sex':'T','unit':'NR','resid':'TOT_IN'})
d[(d[gc].isin(COUNTRIES)) & (d['age'].isin(AG))][[gc,'age','2021','2022','2023']].rename(columns={gc:'geo'}).to_csv(f'{DATA}/raw_brain_multiyear.csv', index=False)
print('Revision fetch done.')
