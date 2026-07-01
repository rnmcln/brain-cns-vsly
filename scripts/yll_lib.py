"""Shared YLL helper functions."""
import pandas as pd

def build_le_lookup(le, sex):
    d = {}
    sub = le[le.sex == sex]
    for geo in sub.geo.unique():
        dd = {}
        for _, r in sub[sub.geo == geo].iterrows():
            a = r['age']
            if a == 'Y_LT1': dd[0] = r['le_value']
            elif a.startswith('Y'):
                try: dd[int(a.replace('Y',''))] = r['le_value']
                except ValueError: pass
        d[geo] = dd
    return d

def remaining_le(ld, age):
    if not ld: return 0
    ags = sorted(ld)
    if age <= ags[0]: return ld[ags[0]]
    if age >= ags[-1]: return max(0, ld[ags[-1]])
    for i in range(len(ags)-1):
        if ags[i] <= age <= ags[i+1]:
            f = (age-ags[i])/(ags[i+1]-ags[i]); return ld[ags[i]]*(1-f)+ld[ags[i+1]]*f
    return 0

def compute_yll(mort, le, sex_mort, sex_le, midpoints, deaths_col='deaths'):
    """YLL = undiscounted remaining life expectancy at the band midpoint x deaths."""
    LL = build_le_lookup(le, sex_le)
    m = mort[(mort.sex == sex_mort) & (mort.age != 'TOTAL')]
    recs = []
    for _, r in m.iterrows():
        d = r[deaths_col]
        if pd.isna(d) or d == 0: continue
        mid = midpoints[r.age]; e = remaining_le(LL.get(r.geo, {}), mid)
        recs.append({'geo':r.geo,'age':r.age,'age_mid':mid,'deaths':int(d),
                     'remaining_le':round(e,2),'yll':round(d*e,2),'below_65':mid<65})
    return pd.DataFrame(recs)
