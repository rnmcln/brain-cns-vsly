#!/usr/bin/env python3
"""Step 2: Base-case brain/CNS YLL (combined-sex mortality, total-population life tables,
standard five-year midpoints). Output: data/yll_detail.csv"""
import pandas as pd, numpy as np, os
from config import MIDPOINTS_STANDARD
from yll_lib import compute_yll
D = os.path.join(os.path.dirname(__file__), '..', 'data')
mort = pd.read_csv(f'{D}/raw/raw_mortality_bysex.csv'); le = pd.read_csv(f'{D}/raw/raw_life_expectancy_bysex.csv')
yll = compute_yll(mort, le, 'T', 'T', MIDPOINTS_STANDARD); yll.to_csv(f'{D}/yll_detail.csv', index=False)
td, ty = yll.deaths.sum(), yll.yll.sum()
wm = np.average(yll.groupby('age_mid').deaths.sum().index, weights=yll.groupby('age_mid').deaths.sum().values)
print(f'Total deaths {td:.0f} | Total YLL {ty:.0f} | Mean age at death {wm:.1f}')
print(f"YLL <65: {yll[yll.below_65].yll.sum():.0f} ({yll[yll.below_65].yll.sum()/ty*100:.1f}%)")
