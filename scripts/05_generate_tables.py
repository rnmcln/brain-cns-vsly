#!/usr/bin/env python3
"""Step 5: Generate Tables 1-2 and Supplementary Tables S1-S11 (CSV + Excel)."""
import os
_D=os.path.join(os.path.dirname(__file__),"..","data")
_O=os.path.join(os.path.dirname(__file__),"..","output")
os.makedirs(_O,exist_ok=True)
import pandas as pd, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
R=json.load(open(os.path.join(_D,'final_results.json'))); S=R['sensitivity']
RV=json.load(open(os.path.join(_D,'extended_sensitivities.json')))
rk=pd.read_csv(os.path.join(_D,'table1_ranks.csv'))
cs=pd.read_csv(os.path.join(_D,'country_results.csv')); vd=pd.read_csv(os.path.join(_D,'vsly_derivation.csv')); yll=pd.read_csv(os.path.join(_D,'yll_detail.csv'))
blad=pd.read_csv(os.path.join(_D,'bladder_results.csv')); mc=pd.read_csv(os.path.join(_D,'tableS7_multicancer.csv'))
mort=pd.read_csv(os.path.join(_D,'raw','raw_mortality_bysex.csv')); le=pd.read_csv(os.path.join(_D,'raw','raw_life_expectancy_bysex.csv'))
csa=cs.sort_values('country')
TD,TY,TC=int(cs.deaths.sum()),int(cs.yll.sum()),int(cs.cost_vsly.sum())
TY65,TC65,TD65=int(cs.yll_lt65.sum()),int(cs.cost_vsly_lt65.sum()),int(cs.deaths_lt65.sum())
B=R['bladder2023']; BENC=R['bencina_pub']

# CSV outputs
rk.to_csv(os.path.join(_O,'table1.csv'),index=False)  # nine-cancer rank comparison
t2=csa[['country','deaths','yll','cost_vsly','cost_per_capita']].copy()
t2.columns=['Country','Deaths','YLL','VSLY_burden_EUR_million','VSLY_burden_per_capita_EUR']
t2.VSLY_burden_EUR_million=(t2.VSLY_burden_EUR_million/1e6).round().astype(int)
t2.VSLY_burden_per_capita_EUR=t2.VSLY_burden_per_capita_EUR.round().astype(int)
t2.to_csv(os.path.join(_O,'table2.csv'),index=False)
t9=csa[['country','deaths_per_100k','yll_per_death','cost_per_capita','cost_per_death']].copy()
t9.columns=['Country','Deaths_per_100k_crude','YLL_per_death','VSLY_burden_per_capita_EUR','VSLY_burden_per_recorded_death_EUR']
t9.Deaths_per_100k_crude=t9.Deaths_per_100k_crude.round(1); t9.YLL_per_death=t9.YLL_per_death.round(1)
t9.VSLY_burden_per_capita_EUR=t9.VSLY_burden_per_capita_EUR.round().astype(int)
t9.VSLY_burden_per_recorded_death_EUR=t9.VSLY_burden_per_recorded_death_EUR.round().astype(int)
t9.to_csv(os.path.join(_O,'tableS9_country_metrics.csv'),index=False)

wb=Workbook()
hf=Font(name='Arial',bold=True,size=10); df=Font(name='Arial',size=10); bff=Font(name='Arial',bold=True,size=10)
hfill=PatternFill('solid',fgColor='D5E8F0')
bt=Border(bottom=Side('thin',color='999999'),top=Side('thin',color='999999'))
bh=Border(bottom=Side('medium',color='333333'),top=Side('medium',color='333333'))
def hdr(ws,row,heads,widths):
    for j,(h,w) in enumerate(zip(heads,widths),1):
        c=ws.cell(row=row,column=j,value=h); c.font=hf; c.fill=hfill
        c.alignment=Alignment('center',wrap_text=True); c.border=bh
        ws.column_dimensions[get_column_letter(j)].width=w
def note(ws,row,ncol,text):
    ws.merge_cells(start_row=row,start_column=1,end_row=row,end_column=ncol)
    c=ws.cell(row=row,column=1,value=text); c.font=Font(name='Arial',size=8,italic=True); c.alignment=Alignment(wrap_text=True)
def title(ws,txt,ncol):
    ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=ncol)
    c=ws.cell(row=1,column=1,value=txt); c.font=Font(name='Arial',bold=True,size=11); c.alignment=Alignment(wrap_text=True); ws.row_dimensions[1].height=32

# Table 1 (nine-cancer rank comparison)
ws=wb.active; ws.title='Table 1'; title(ws,'Table 1. Nine cancers under the identical pipeline (31 European countries, 2023): deaths, years of life lost (YLL) and VSLY-valued mortality burden, with ranks.',9)
hdr(ws,3,['Cancer (ICD-10)','Deaths','Rank','Mean age at death (yr)','YLL','Rank','YLL per death (rank)','VSLY burden (EUR bn)','Rank'],[24,12,7,14,14,7,15,15,7]); row=4
for _,r in rk.iterrows():
    hl='Brain' in str(r.Cancer)
    vals=[r.Cancer,int(r.Deaths),int(r.rank_deaths),r.Mean_age_death,int(r.YLL),int(r.rank_yll),f"{r.YLL_per_death} ({int(r.rank_ypd)})",r.Burden_bn,int(r.rank_burden)]
    for j,v in enumerate(vals,1):
        c=ws.cell(row=row,column=j,value=v); c.font=Font(name='Arial',size=10,bold=True) if hl else df; c.border=bt
        if j in[2,5]:c.number_format='#,##0'
        if j==8:c.number_format='0.0'
    row+=1
note(ws,row,9,'All nine cancers computed identically: Eurostat 2023 mortality, undiscounted remaining life expectancy at standard age-band midpoints, combined-sex mortality, total-population period life tables, country-specific VSLY. Ranks are within the nine cancers examined (1 = largest); mean age at death is unranked. Monetary values in 2024 euros, rounded to EUR 0.1 billion. C18-C21 comprises colorectal and anal cancers.')

# Table 2 (country-level table)
w=wb.create_sheet('Table 2'); title(w,'Table 2. Deaths, YLL and VSLY-valued mortality burden of malignant brain and other CNS neoplasms (ICD-10 C70-C72) by country, 2023.',5)
hdr(w,3,['Country','Deaths','YLL','VSLY burden (EUR million)','VSLY burden per capita (EUR)'],[16,12,12,20,20]); row=4
for _,r in csa.iterrows():
    for j,v in enumerate([r.country,int(r.deaths),int(r.yll),round(r.cost_vsly/1e6),round(r.cost_per_capita)],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j>1:c.number_format='#,##0'
    row+=1
for j,v in enumerate(['Total',TD,TY,round(TC/1e6),'—'],1):
    c=w.cell(row=row,column=j,value=v); c.font=bff; c.border=bh
    if j in[2,3,4]:c.number_format='#,##0'
row+=1; note(w,row,5,'2024 euros. Deaths and YLL totals are sums of country-level integer values; burden rounded to the nearest EUR million. Subgroup values quoted in the text are computed from unrounded data and may differ marginally from sums of displayed values. Per-capita values use Eurostat 1 January 2023 populations, are not age-standardised, and combine mortality with income-linked valuation. Further country-level metrics are in Supplementary Table S9.')

# S1 VSLY
w=wb.create_sheet('Table S1 VSLY'); title(w,'Table S1. VSLY derivation: national VSL, median age, remaining life expectancy, discount rate, annuity factor and VSLY.',8)
hdr(w,3,['Country','ISO','VSL national (EUR)','Median age (yr)','Remaining LE (yr)','Discount rate','Annuity factor','VSLY (EUR)'],[16,6,18,13,15,12,13,14]); row=4
for _,r in vd.sort_values('country').iterrows():
    for j,v in enumerate([r.country,r.geo,int(r.vsl_national),r.median_age,r.remaining_le_at_median_age,r.discount_rate,r.annuity_factor,int(r.vsly_eur)],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j in[3,8]:c.number_format='#,##0'
    row+=1
note(w,row,8,'VSLY = VSL / A. The annuity factor A = SUM over t=0..T of (1+r)^(-t) is an annuity-due (payment at the start of each year, t begins at 0), r = 0.03. This is the convention of Bencina et al. (2026) and yields a slightly lower VSLY than an end-of-year (t=1..T) annuity. T is remaining life expectancy at the general-population median age, rounded to the nearest whole year using round-half-to-even (e.g. 40.2->40 -> A=24.11; 44.5->44 -> A=25.25). Base-case VSL and VSLY values are those published by Bencina et al. and are used unchanged; the discount-rate and income-elasticity sensitivities (Table S2) re-derive VSLY from national VSL and are not copied values.')

# S2 Sensitivity
w=wb.create_sheet('Table S2 Sensitivity'); title(w,f'Table S2. Sensitivity analyses (base case = country-specific VSLY, r = 3%, standard midpoints, combined-sex; brain/CNS burden EUR {TC:,}).',4)
hdr(w,3,['Scenario','Brain/CNS burden (EUR)','Change vs base','Brain:bladder ratio'],[48,22,14,18]); row=4
disc=S['discount']; inc=S['income_elasticity']
rows=[('Base case',TC,'—',f"{R['ratio_burden']:.2f}"),
 ('Integer age-band midpoints (e.g. 62 for 60-64)',S['integer_mid']['burden'],f"{S['integer_mid']['pct']:+.1f}%",''),
 ('Sex-specific YLL (sex-specific mortality and life tables)',S['sex_specific']['burden'],f"{S['sex_specific']['pct']:+.1f}%",''),
 ('Uniform median VSLY (EUR %s)'%f"{S['uniform']['median_v']:,}",S['uniform']['median'],f"{S['uniform']['median_pct']:+.1f}%",''),
 ('Uniform mean VSLY (EUR %s)'%f"{S['uniform']['mean_v']:,}",S['uniform']['mean'],f"{S['uniform']['mean_pct']:+.1f}%",''),
 ('Discount rate 0% (undiscounted annuity)',disc['0.0']['brain'],f"{disc['0.0']['pct']:+.1f}%",f"{disc['0.0']['ratio']:.2f}"),
 ('Discount rate 1.5%',disc['0.015']['brain'],f"{disc['0.015']['pct']:+.1f}%",f"{disc['0.015']['ratio']:.2f}"),
 ('Discount rate 5.0%',disc['0.05']['brain'],f"{disc['0.05']['pct']:+.1f}%",f"{disc['0.05']['ratio']:.2f}"),
 ('VSL income elasticity 0.8',inc['0.8']['brain'],f"{inc['0.8']['pct']:+.1f}%",f"{inc['0.8']['ratio']:.2f}"),
 ('VSL income elasticity 1.0',inc['1.0']['brain'],f"{inc['1.0']['pct']:+.1f}%",f"{inc['1.0']['ratio']:.2f}"),
 ('VSL income elasticity 1.2',inc['1.2']['brain'],f"{inc['1.2']['pct']:+.1f}%",f"{inc['1.2']['ratio']:.2f}"),
 ('Discounted remaining life years (3%)',RV['discounted_yll']['brain_burden'],f"{RV['discounted_yll']['brain_pct_vs_base']:+.1f}%",f"{RV['discounted_yll']['ratio']:.2f}"),
 ('Common reference life table (Switzerland)',RV['common_lifetable']['brain_burden'],f"{RV['common_lifetable']['brain_pct_vs_base']:+.1f}%",f"{RV['common_lifetable']['ratio']:.2f}"),
 ('Fractional (unrounded) annuity horizon',RV['fractional_annuity']['brain_burden'],f"{RV['fractional_annuity']['pct_vs_base']:+.1f}%",''),
 ('Mean of 2021-2023 mortality years',RV['multiyear']['mean_burden'],f"{RV['multiyear']['mean_pct_vs_2023']:+.1f}%",'')]
for lab,val,pct,ratio in rows:
    for j,v in enumerate([lab,val,pct,ratio],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j==2:c.number_format='#,##0'
    row+=1
note(w,row,4,'Brain:bladder ratio compares brain/CNS with the recomputed 2023 bladder comparator under the same scenario. Under the annuitised-VSL framework a higher discount rate lowers the annuity factor and raises VSLY, so burden rises with r; because both cancers scale together the ratio is unchanged. Income-elasticity scenarios reconstruct national VSL from a German anchor scaled by GDP per capita. The 95+ open band contributes %d deaths and %d YLL (%.3f%% of total YLL). Brain/CNS burden exceeds bladder, and brain/CNS retains the highest YLL per death, in every scenario, including discounted life years and sex-specific life tables (Table S10). Because the valuation layer is common to all cancers, any proportional rescaling of national VSL (for example to the higher OECD 2025 base values) changes all totals by the same factor and leaves cross-cancer ratios and ranks unchanged.'%(S['band95']['deaths'],S['band95']['yll'],S['band95']['pct_yll']))

# S3 age-band
band_lab={'Y_LT1':'<1','Y1-4':'1-4','Y5-9':'5-9','Y10-14':'10-14','Y15-19':'15-19','Y20-24':'20-24','Y25-29':'25-29','Y30-34':'30-34','Y35-39':'35-39','Y40-44':'40-44','Y45-49':'45-49','Y50-54':'50-54','Y55-59':'55-59','Y60-64':'60-64','Y65-69':'65-69','Y70-74':'70-74','Y75-79':'75-79','Y80-84':'80-84','Y85-89':'85-89','Y90-94':'90-94','Y_GE95':'95+'}
border=list(band_lab); ab=yll.groupby('age').agg(deaths=('deaths','sum'),yll=('yll','sum'),mid=('age_mid','first')).reindex(border).reset_index()
ab['grp']=ab.age.map(band_lab); ab['dp']=(ab.deaths/ab.deaths.sum()*100).round(2); ab['yp']=(ab.yll/ab.yll.sum()*100).round(2); ab['yll']=ab.yll.round(0).astype(int)
ab[['grp','mid','deaths','dp','yll','yp']].rename(columns={'grp':'Age_group','mid':'Midpoint_age','deaths':'Deaths','dp':'Deaths_pct','yll':'YLL','yp':'YLL_pct'}).to_csv(os.path.join(_O,'tableS3_ageband.csv'),index=False)
w=wb.create_sheet('Table S3 Age bands'); title(w,'Table S3. Deaths and YLL by age band (all 31 countries), underlying Figure 2.',6)
hdr(w,3,['Age group (yr)','Midpoint (yr)','Deaths','Deaths (%)','YLL','YLL (%)'],[16,14,12,12,14,12]); row=4
for _,r in ab.iterrows():
    for j,v in enumerate([r.grp,r.mid,int(r.deaths),r.dp,int(r.yll),r.yp],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j in[3,5]:c.number_format='#,##0'
        if j in[4,6]:c.number_format='0.00'
    row+=1
for j,v in enumerate(['Total','—',TD,100.0,TY,100.0],1):
    c=w.cell(row=row,column=j,value=v); c.font=bff; c.border=bh
    if j in[3,5]:c.number_format='#,##0'
    if j in[4,6]:c.number_format='0.00'
row+=1; note(w,row,6,'Figure 2 combines the <1 and 1-4 bands into "0-4" for display; all other bands are shown separately. Bands are classified <65 if their midpoint is below 65.')

# S4 Shapley (brain vs recomputed bladder)
sh=R['shapley']['components']; diff=R['shapley']['diff']
w=wb.create_sheet('Table S4 Shapley'); title(w,'Table S4. Exact comparator inputs and Shapley decomposition of the brain/CNS vs bladder cancer burden difference (pooled 31-country totals).',4)
hdr(w,3,['Quantity','Brain/CNS (this study)','Bladder, recomputed (this study, primary)','Bladder, Bencina 2026 (published, external ref.)'],[30,22,26,26])
inp=[('ICD-10 code','C70-C72','C67','C67'),('Countries (n)',31,31,'32 (incl. UK)'),('Reference year',2023,2023,2024),
 ('Deaths',TD,B['deaths'],BENC['deaths']),('YLL',TY,B['yll'],BENC['yll']),
 ('YLL per death',round(TY/TD,2),B['ypd'],BENC['ypd_32']),
 ('Mean age at death (yr)',R['brain']['meanage'],B['meanage'],'—'),
 ('Total VSLY burden (EUR)',TC,B['burden'],BENC['burden']),
 ('Average VSLY per YLL (EUR)',round(TC/TY,0),B['avg_vsly'],round(BENC['burden']/BENC['yll'],0))]
row=4
for r in inp:
    for j,v in enumerate(r,1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if isinstance(v,(int,float)) and j in[2,3,4] and abs(v)>1000:c.number_format='#,##0'
    row+=1
row+=1; w.cell(row=row,column=1,value='Shapley decomposition of burden difference (brain/CNS - recomputed bladder = EUR %s)'%f'{diff:,}').font=bff; row+=1
hdr(w,row,['Factor','Contribution (EUR)','% of difference','',''],[30,22,16,2,2]); row+=1
for f,lab in [('ypd','Higher YLL per death'),('deaths','Difference in death count'),('avg','Difference in average VSLY')]:
    for j,v in enumerate([lab,sh[f]['eur'],f"{sh[f]['pct']:+.1f}%"],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j==2:c.number_format='#,##0'
    row+=1
for j,v in enumerate(['Total difference',diff,'100.0%'],1):
    c=w.cell(row=row,column=j,value=v); c.font=bff; c.border=bh
    if j==2:c.number_format='#,##0'
row+=1; note(w,row,4,'Primary comparator is the bladder estimate recomputed under the identical pipeline (C67, 2023, same 31 countries, same VSLY). The published Bencina bladder YLL per death (5.32) is roughly half the undiscounted remaining life expectancy used here (10.88); discounting at 3%% reduces the recomputed value only to %.2f, so the published figure reflects a different YLL construction. The published external reference reported age at diagnosis (approximately 73 years), not mean age at death, so no comparable mean age at death is shown for it. Shapley values are the mean marginal contribution of each factor (deaths x YLL-per-death x average VSLY) over all six orderings; the YLL-per-death contribution exceeds 100%% because it is partly offset by the smaller brain/CNS death count.'%R['bladder_ypd_discounted3pct'])

# S5 audit
w=wb.create_sheet('Table S5 Audit'); title(w,'Table S5. Pipeline audit: headline quantities, brain/CNS vs recomputed bladder (both 2023, 31 countries, identical method).',4)
hdr(w,3,['Metric','Brain/CNS','Bladder (recomputed)','Ratio brain:bladder'],[30,20,20,18]); row=4
aud=[('Total deaths',TD,B['deaths'],round(TD/B['deaths'],2)),('Total YLL',TY,B['yll'],round(TY/B['yll'],2)),
 ('YLL per death',round(TY/TD,1),B['ypd'],round((TY/TD)/B['ypd'],2)),('Mean age at death (yr)',R['brain']['meanage'],B['meanage'],''),
 ('VSLY-weighted burden (EUR)',TC,B['burden'],round(TC/B['burden'],2)),('Burden per death (EUR)',round(TC/TD),round(B['burden']/B['deaths']),round((TC/TD)/(B['burden']/B['deaths']),2)),
 ('Deaths <65',TD65,'—',''),('YLL <65',TY65,B['yll65'],round(TY65/B['yll65'],2)),('Burden <65 (EUR)',TC65,B['burden65'],round(TC65/B['burden65'],2))]
for r in aud:
    for j,v in enumerate(r,1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if isinstance(v,(int,float)) and j in[2,3] and abs(v)>1000:c.number_format='#,##0'
    row+=1
note(w,row,4,'Reference-year check: for the 15 countries with both years, total bladder deaths changed by %.1f%% from 2023 to 2024, so the residual reference-year difference relative to the published estimate is small.'%R['refyear']['pct'])

# S6 sex-specific by country
w=wb.create_sheet('Table S6 Sex-specific'); title(w,'Table S6. Sex-specific YLL sensitivity by country (sex-specific mortality and life tables; unknown-sex deaths valued with total-population life expectancy).',7)
STD={'Y_LT1':0.5,'Y1-4':3.0,'Y5-9':7.5,'Y10-14':12.5,'Y15-19':17.5,'Y20-24':22.5,'Y25-29':27.5,'Y30-34':32.5,'Y35-39':37.5,'Y40-44':42.5,'Y45-49':47.5,'Y50-54':52.5,'Y55-59':57.5,'Y60-64':62.5,'Y65-69':67.5,'Y70-74':72.5,'Y75-79':77.5,'Y80-84':82.5,'Y85-89':87.5,'Y90-94':92.5,'Y_GE95':97}
def LLk(sex):
    d={}
    for g in le[le.sex==sex].geo.unique():
        dd={}
        for _,r in le[(le.sex==sex)&(le.geo==g)].iterrows():
            a=r['age']
            if a=='Y_LT1':dd[0]=r.le_value
            elif a.startswith('Y'):
                try:dd[int(a.replace('Y',''))]=r.le_value
                except:pass
        d[g]=dd
    return d
def remf(ld,age):
    ags=sorted(ld)
    if age<=ags[0]:return ld[ags[0]]
    if age>=ags[-1]:return max(0,ld[ags[-1]])
    for i in range(len(ags)-1):
        if ags[i]<=age<=ags[i+1]:
            f=(age-ags[i])/(ags[i+1]-ags[i]);return ld[ags[i]]*(1-f)+ld[ags[i+1]]*f
    return 0
piv=mort[mort.age!='TOTAL'].pivot_table(index=['geo','age'],columns='sex',values='deaths',aggfunc='sum').reset_index().fillna(0)
piv['unknown']=(piv['T']-piv['M']-piv['F']).clip(lower=0)
LM,LF,LT=LLk('M'),LLk('F'),LLk('T')
rec={}
for _,r in piv.iterrows():
    g=r.geo; rec.setdefault(g,[0,0,0,0,0])  # md,my,fd,fy,uy
    rec[g][0]+=r['M']; rec[g][1]+=r['M']*remf(LM.get(g,{}),STD[r.age])
    rec[g][2]+=r['F']; rec[g][3]+=r['F']*remf(LF.get(g,{}),STD[r.age])
    rec[g][4]+=r['unknown']*remf(LT.get(g,{}),STD[r.age])
NAMES=dict(zip(cs.geo,cs.country)); vmap=dict(zip(vd.geo,vd.vsly_eur))
hdr(w,3,['Country','Male deaths','Male YLL','Female deaths','Female YLL','Combined (sex-specific) YLL','Combined-sex base YLL'],[15,11,11,12,12,20,17]); row=4
tot=[0,0,0,0,0,0]
for g in sorted(cs.geo,key=lambda x:NAMES[x]):
    md,my,fd,fy,uy=rec[g]; comb=round(my+fy+uy); base=int(cs.loc[cs.geo==g,'yll'].values[0])
    for j,v in enumerate([NAMES[g],int(md),round(my),int(fd),round(fy),comb,base],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j in[2,3,4,5,6,7]:c.number_format='#,##0'
    tot[0]+=md;tot[1]+=my;tot[2]+=fd;tot[3]+=fy;tot[4]+=comb;tot[5]+=base; row+=1
for j,v in enumerate(['Total',int(tot[0]),round(tot[1]),int(tot[2]),round(tot[3]),int(tot[4]),tot[5]],1):
    c=w.cell(row=row,column=j,value=v); c.font=bff; c.border=bh
    if j in[2,3,4,5,6,7]:c.number_format='#,##0'
row+=1; note(w,row,7,'Combined sex-specific YLL = male YLL (sex-specific life tables) + female YLL (sex-specific life tables) + unknown-sex YLL (total-population life tables). All %d deaths are retained. Total combined = %s YLL vs base %s (%+.2f%%); burden EUR %s (%+.2f%%).'%(TD,f'{int(tot[4]):,}',f'{tot[5]:,}',(tot[4]-tot[5])/tot[5]*100,f"{S['sex_specific']['burden']:,}",S['sex_specific']['pct']))

# S7 multi-cancer
w=wb.create_sheet('Table S7 Multi-cancer'); title(w,'Table S7. Method-matched comparison across cancers (2023, 31 countries, identical VSLY pipeline), ordered by mean age at death.',6)
hdr(w,3,['Cancer (ICD-10)','Deaths','YLL','VSLY burden (EUR)','YLL per death','Mean age at death (yr)'],[26,12,14,20,14,18]); row=4
for _,r in mc.iterrows():
    for j,v in enumerate([r.Cancer,int(r.Deaths),int(r.YLL),int(r.Burden_EUR),r.YLL_per_death,r.Mean_age_death],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j in[2,3,4]:c.number_format='#,##0'
        hl=('Brain' in str(r.Cancer)) or ('Bladder' in str(r.Cancer))
        if hl:c.font=Font(name='Arial',size=10,bold=True)
    row+=1
note(w,row,6,'All quantities recomputed under the present pipeline (undiscounted remaining life expectancy at standard age-band midpoints, combined-sex, same country VSLY). Brain/CNS has the youngest mean age at death and highest YLL per death; its total burden is smaller than several higher-incidence cancers, indicating that its distinctive feature is premature-mortality intensity rather than aggregate size.')

# S8 bladder country-level
w=wb.create_sheet('Table S8 Bladder'); title(w,'Table S8. Recomputed bladder cancer (C67) comparator by country (2023, identical pipeline).',5)
blad['cpc']=blad.cost/blad.geo.map(dict(zip(cs.geo,cs.population)))
hdr(w,3,['Country','Deaths','YLL','VSLY (EUR)','VSLY burden (EUR)'],[16,12,12,14,20]); row=4
for _,r in blad.sort_values('country').iterrows():
    for j,v in enumerate([r.country,int(r.deaths),int(r.yll),int(r.vsly),int(r.cost)],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j>1:c.number_format='#,##0'
    row+=1
for j,v in enumerate(['Total',B['deaths'],B['yll'],'—',B['burden']],1):
    c=w.cell(row=row,column=j,value=v); c.font=bff; c.border=bh
    if j in[2,3,5]:c.number_format='#,##0'
row+=1; note(w,row,5,'Bladder cancer recomputed for method-matching. Total burden EUR %s exceeds the published Bencina 32-country estimate (EUR %s) owing to the different YLL construction (see Table S4).'%(f"{B['burden']:,}",f"{BENC['burden']:,}"))

# S9 country-level metrics
w=wb.create_sheet('Table S9 Country metrics'); title(w,'Table S9. Country-level burden metrics, 2023 (crude, not age-standardised).',5)
hdr(w,3,['Country','Deaths per 100,000 (crude)','YLL per death','VSLY burden per capita (EUR)','VSLY burden per recorded death (EUR)'],[16,16,12,18,22]); row=4
for _,r in csa.iterrows():
    for j,v in enumerate([r.country,round(r.deaths_per_100k,1),round(r.yll_per_death,1),round(r.cost_per_capita),round(r.cost_per_death)],1):
        c=w.cell(row=row,column=j,value=v); c.font=df; c.border=bt
        if j in[4,5]:c.number_format='#,##0'
        if j in[2,3]:c.number_format='0.0'
    row+=1
note(w,row,5,'YLL per death is the country-level ratio (total YLL / total deaths). "VSLY burden per recorded death" is an accounting ratio, not the monetary value of an individual life. Rates are crude and reflect registry and coding practice as well as epidemiology.')

# S10 sex-specific nine-cancer comparison
sx=RV['sex_specific_nine']['table']
w=wb.create_sheet('Table S10 Sex-specific cancers'); title(w,'Table S10. Nine-cancer comparison recomputed with sex-specific mortality and sex-specific life tables (unknown-sex deaths valued with total-population life expectancy).',5)
hdr(w,3,['Cancer','Deaths','YLL (sex-specific)','YLL per death','VSLY burden (EUR bn)'],[24,12,16,14,18]); row=4
for k in sorted(sx, key=lambda k:-sx[k]['ypd']):
    v=sx[k]; hl='Brain' in k
    for j,val in enumerate([k,v['deaths'],v['yll'],v['ypd'],round(v['burden']/1e9,1)],1):
        c=w.cell(row=row,column=j,value=val); c.font=Font(name='Arial',size=10,bold=True) if hl else df; c.border=bt
        if j in[2,3]:c.number_format='#,##0'
        if j==5:c.number_format='0.0'
    row+=1
note(w,row,5,'Ordered by YLL per death. Brain/CNS retains the highest YLL per death; prostate cancer falls with male life tables and breast cancer rises with female life tables, as expected.')

# S11 multi-year
mm=RV['multiyear']['per_year']
w=wb.create_sheet('Table S11 Multi-year'); title(w,'Table S11. Brain/CNS mortality years 2021-2023 valued with constant 2023 life tables and VSLY (isolates mortality variability).',4)
hdr(w,3,['Mortality year','Deaths','YLL','VSLY burden (EUR bn)'],[14,12,14,18]); row=4
for yr in ['2021','2022','2023']:
    v=mm[yr]
    for j,val in enumerate([yr,v['deaths'],v['yll'],round(v['burden']/1e9,1)],1):
        c=w.cell(row=row,column=j,value=val); c.font=df; c.border=bt
        if j in[2,3]:c.number_format='#,##0'
        if j==4:c.number_format='0.0'
    row+=1
for j,val in enumerate(['Mean 2021-2023','','',round(RV['multiyear']['mean_burden']/1e9,1)],1):
    c=w.cell(row=row,column=j,value=val); c.font=bff; c.border=bh
    if j==4:c.number_format='0.0'
row+=1; note(w,row,4,'Life tables, VSLY values and populations held at 2023 so that year-to-year differences reflect mortality alone. All 31 countries have complete data in each year.')

wb.save(os.path.join(_O,'tables.xlsx'))
print('tables.xlsx saved with sheets:', wb.sheetnames)
print(f'Table1 total {TD}/{TY}/{TC:,}; bladder {B["burden"]:,}; ratio {R["ratio_burden"]}')
