#!/usr/bin/env python3
"""Step 6: Generate Figures 1-3 (Figure 1 = rank transition) and Supplementary Figures S1-S2 in a restrained, low-ink journal style (pastel palette,
slim marks, minimal furniture). Exports vector PDF plus 600 dpi PNG and TIFF."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.ticker as mticker, matplotlib.patches as mpatches
_D=os.path.join(os.path.dirname(__file__),'..','data'); _O=os.path.join(os.path.dirname(__file__),'..','output'); os.makedirs(_O,exist_ok=True)

# soft, desaturated, colour-blind-safe palette
TEAL='#6ea6ab'; GREY='#c7d0d3'; PALE='#e7ecec'; BLUEGREY='#c3ccd0'; BRICK='#b06a63'
TEALLINE='#5f9096'; AXCOL='#5a5a5a'; GRID='#f1f3f3'
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','Arial','Helvetica','DejaVu Sans'],
 'axes.edgecolor':AXCOL,'axes.linewidth':0.4,'xtick.color':AXCOL,'ytick.color':AXCOL,
 'text.color':'#262626','axes.labelcolor':'#262626','font.size':9})
AXT=10; TICK=8.5; PANEL=10.5; SMALL=8
def save(fig,name):
    fig.savefig(os.path.join(_O,f'{name}.pdf'),bbox_inches='tight',facecolor='white')
    fig.savefig(os.path.join(_O,f'{name}.png'),bbox_inches='tight',facecolor='white',dpi=600)
    fig.savefig(os.path.join(_O,f'{name}.tiff'),bbox_inches='tight',facecolor='white',dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    plt.close(fig)

# ================= FIGURE 1: rank transition (deaths -> YLL -> VSLY burden) =================
rk=pd.read_csv(os.path.join(_D,'table1_ranks.csv'))
stages=['rank_deaths','rank_yll','rank_burden']; stage_labels=['Deaths','YLL','VSLY burden']
fig,ax=plt.subplots(figsize=(6.8,5.6)); fig.subplots_adjust(left=0.20,right=0.80,top=0.90,bottom=0.10)
xs=[0,1,2]
for _,r in rk.iterrows():
    n=r.Cancer.split(' (')[0]
    ys=[r[s] for s in stages]
    if 'Brain' in n: c,lw,z,fw=BRICK,2.0,6,'bold'
    elif 'Bladder' in n: c,lw,z,fw=TEALLINE,1.3,5,'normal'
    else: c,lw,z,fw='#b9c2c6',1.0,3,'normal'
    ax.plot(xs,ys,color=c,linewidth=lw,zorder=z,solid_capstyle='round')
    ax.scatter(xs,ys,s=16,color=c,zorder=z+1)
    ax.text(-0.06,ys[0],f'{n}',fontsize=SMALL,ha='right',va='center',color=c if c!='#b9c2c6' else '#4a5256',fontweight=fw)
    ax.text(2.06,ys[2],f'{n}',fontsize=SMALL,ha='left',va='center',color=c if c!='#b9c2c6' else '#4a5256',fontweight=fw)
ax.set_xlim(-0.7,2.7); ax.set_ylim(9.6,0.4)
ax.set_xticks(xs); ax.set_xticklabels(stage_labels,fontsize=AXT)
ax.set_yticks(range(1,10)); ax.set_yticklabels([f'{i}' for i in range(1,10)],fontsize=TICK)
ax.set_ylabel('Rank among the nine cancers (1 = largest)',fontsize=AXT)
for s in ['top','right','left','bottom']: ax.spines[s].set_visible(False)
ax.grid(axis='y',color=GRID,linewidth=0.5,zorder=0)
ax.tick_params(length=0)
save(fig,'figure1')

# ================= FIGURE 2 =================
yll=pd.read_csv(os.path.join(_D,'yll_detail.csv'))
disp={'Y_LT1':'0-4','Y1-4':'0-4','Y5-9':'5-9','Y10-14':'10-14','Y15-19':'15-19','Y20-24':'20-24','Y25-29':'25-29','Y30-34':'30-34','Y35-39':'35-39','Y40-44':'40-44','Y45-49':'45-49','Y50-54':'50-54','Y55-59':'55-59','Y60-64':'60-64','Y65-69':'65-69','Y70-74':'70-74','Y75-79':'75-79','Y80-84':'80-84','Y85-89':'85-89','Y90-94':'90-94','Y_GE95':'95+'}
yll['ag']=yll.age.map(disp)
order=['0-4','5-9','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49','50-54','55-59','60-64','65-69','70-74','75-79','80-84','85-89','90-94','95+']
g=yll.groupby('ag').agg(deaths=('deaths','sum'),yll=('yll','sum')).reindex(order).reset_index()
g['dp']=g.deaths/g.deaths.sum()*100; g['yp']=g.yll/g.yll.sum()*100
u65=order[:13]; colr=[TEAL if a in u65 else BLUEGREY for a in g.ag]
fig,(a1,a2)=plt.subplots(1,2,figsize=(8.4,6.4),sharey=True); fig.subplots_adjust(wspace=0.12,bottom=0.14,top=0.92)
yy=np.arange(len(g)); pl_letter={'Deaths':'a','Years of life lost':'b'}
for ax,vals,lab,pl in [(a1,g.dp,'Share of total deaths (%)','Deaths'),(a2,g.yp,'Share of total YLL (%)','Years of life lost')]:
    ax.barh(yy,vals,color=colr,height=0.52,zorder=3)
    ax.set_xlim(0,16); ax.set_xticks([0,4,8,12,16]); ax.set_xlabel(lab,fontsize=AXT)
    ax.grid(axis='x',color=GRID,linewidth=0.5,zorder=0)
    for s in ['top','right','left']: ax.spines[s].set_visible(False)
    ax.tick_params(axis='y',length=0); ax.tick_params(axis='x',length=2.5,labelsize=TICK)
    ax.text(0.0,1.02,pl_letter[pl],transform=ax.transAxes,fontsize=PANEL+0.5,fontweight='bold',va='bottom',ha='left',color='#222')
    ax.text(0.045,1.02,pl,transform=ax.transAxes,fontsize=PANEL,fontweight='semibold',va='bottom',ha='left',color='#333')
a1.set_yticks(yy); a1.set_yticklabels(g.ag,fontsize=TICK); a1.set_ylabel('Age group (years)',fontsize=AXT); a1.set_ylim(-0.8,len(g)+0.6)
fig.legend(handles=[mpatches.Patch(color=TEAL,label='Age under 65'),mpatches.Patch(color=BLUEGREY,label='Age 65 and over')],
           loc='lower center',ncol=2,fontsize=SMALL,frameon=False,bbox_to_anchor=(0.5,0.01))
save(fig,'figure2')

# ================= FIGURE 3 =================
mc=pd.read_csv(os.path.join(_D,'tableS7_multicancer.csv')); K=0.0060
fig,ax=plt.subplots(figsize=(7.6,5.6)); fig.subplots_adjust(right=0.77,left=0.10,bottom=0.12,top=0.97)
for _,r in mc.iterrows():
    n=r.Cancer
    if 'Brain' in n: fc,ec,lw=BRICK,'white',0.8
    elif 'Bladder' in n: fc,ec,lw=PALE,TEALLINE,1.3
    else: fc,ec,lw=PALE,'white',0.8
    ax.scatter(r.Mean_age_death,r.YLL_per_death,s=K*r.Deaths,color=fc,alpha=0.9,edgecolor=ec,linewidth=lw,
               zorder=5 if 'Brain' in n else (4 if 'Bladder' in n else 3))
ax.set_xlim(63.5,83.2); ax.set_ylim(8,22)
off={'Brain/CNS':(14,3,'left'),'Lung':(-7,20,'center'),'Melanoma':(8,20,'left'),'Breast':(27,2,'left'),
     'Stomach':(-22,-8,'right'),'Pancreas':(28,-6,'left'),'Colorectal':(5,-22,'left'),
     'Bladder':(12,13,'left'),'Prostate':(14,-2,'left')}
for _,r in mc.iterrows():
    n=r.Cancer; nm=n.split(' (')[0]
    dx,dy,ha=off[n.split(' (')[0]]
    if 'Brain' in n: c,fw=BRICK,'bold'
    elif 'Bladder' in n: c,fw=TEALLINE,'normal'
    else: c,fw='#4a5256','normal'
    ax.annotate(nm,(r.Mean_age_death,r.YLL_per_death),xytext=(dx,dy),textcoords='offset points',fontsize=SMALL,ha=ha,va='center',
                color=c,fontweight=fw,arrowprops=dict(arrowstyle='-',color='#ccd2d4',lw=0.5,shrinkA=0,shrinkB=3))
ax.set_xlabel('Weighted mean age at death, years',fontsize=AXT); ax.set_ylabel('YLL per death, years',fontsize=AXT)
for s in ['top','right']: ax.spines[s].set_visible(False)
ax.grid(color=GRID,linewidth=0.5,zorder=0); ax.tick_params(length=2.5,labelsize=TICK)
# --- custom size legend: 3 non-overlapping circles in a side axes ---
lax=fig.add_axes([0.79,0.30,0.20,0.56]); lax.set_xlim(0,1); lax.set_ylim(0,1); lax.axis('off')
lax.text(0.06,0.97,'Deaths (bubble area)',fontsize=SMALL,fontweight='semibold',va='center',ha='left',color='#333')
for d,yc in [(50000,0.18),(150000,0.46),(250000,0.80)]:
    lax.scatter(0.32,yc,s=K*d,facecolor=PALE,edgecolor='#c4cbce',linewidth=0.6,clip_on=False)
    lax.text(0.66,yc,f'{d:,}',fontsize=SMALL,va='center',ha='left',color='#333')
save(fig,'figure3')

# ================= SUPPLEMENTARY FIGURE S1: crude mortality per 100,000 =================
cs2=pd.read_csv(os.path.join(_D,'country_results.csv')).sort_values('deaths_per_100k')
fig,ax=plt.subplots(figsize=(6.4,9.0)); fig.subplots_adjust(left=0.16,right=0.97,top=0.96,bottom=0.06)
yv=np.arange(len(cs2)); ax.barh(yv,cs2.deaths_per_100k,color=TEAL,height=0.55,zorder=3)
medr=cs2.deaths_per_100k.median(); ax.axvline(medr,color='#c2cacd',linestyle=(0,(4,4)),linewidth=0.6,zorder=2)
ax.text(medr,len(cs2)-0.1,f'Median, {medr:.1f}',fontsize=7.5,color='#8b9195',ha='center',va='bottom')
ax.set_yticks(yv); ax.set_yticklabels(cs2.country,fontsize=TICK); ax.set_ylim(-0.9,len(cs2)+0.3)
ax.set_xlabel('Deaths per 100,000 population (crude)',fontsize=AXT)
ax.grid(axis='x',color=GRID,linewidth=0.5,zorder=0)
for sp in ['top','right','left']: ax.spines[sp].set_visible(False)
ax.tick_params(axis='y',length=0,labelsize=TICK); ax.tick_params(axis='x',length=2.5,labelsize=TICK)
save(fig,'figureS1')
# ================= SUPPLEMENTARY FIGURE S2: per-capita VSLY burden =================
cs=pd.read_csv(os.path.join(_D,'country_results.csv')).sort_values('cost_per_capita')
med=cs.cost_per_capita.median(); small=set(cs[cs.population<2_000_000].geo)
cols=[PALE if r.geo in small else (TEAL if r.cost_per_capita>=med else GREY) for _,r in cs.iterrows()]
fig,ax=plt.subplots(figsize=(6.4,9.0)); fig.subplots_adjust(left=0.16,right=0.97,top=0.95,bottom=0.06)
yv=np.arange(len(cs)); ax.barh(yv,cs.cost_per_capita,color=cols,height=0.55,zorder=3)
ax.axvline(med,color='#c2cacd',linestyle=(0,(4,4)),linewidth=0.6,zorder=2)
ax.text(med,len(cs)-0.1,'Median, EUR 174',fontsize=7.5,color='#8b9195',ha='center',va='bottom')
ax.set_yticks(yv); ax.set_yticklabels(cs.country,fontsize=TICK); ax.set_ylim(-0.9,len(cs)+0.3)
ax.set_xlim(0,315); ax.set_xlabel('VSLY burden per capita, EUR',fontsize=AXT)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_:f'{x:,.0f}'))
ax.grid(axis='x',color=GRID,linewidth=0.5,zorder=0)
for s in ['top','right','left']: ax.spines[s].set_visible(False)
ax.tick_params(axis='y',length=0,labelsize=TICK); ax.tick_params(axis='x',length=2.5,labelsize=TICK)
save(fig,'figureS2')


print('Figures 1-3 + Supplementary S1-S2 saved (PDF + 600 dpi PNG/TIFF)')
