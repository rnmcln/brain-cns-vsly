#!/usr/bin/env python3
"""Step 6: Figures 1-2 and Supplementary Figures S1-S2.
Low-ink style: no titles inside figures, thin axes, no chart boxes, greyscale with one muted
accent colour (brain and other CNS cancers), direct labelling. Exports vector PDF and SVG plus
600 dpi PNG and LZW-compressed TIFF, sized for 180 mm (double-column) width."""
import os
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

D = os.path.join(os.path.dirname(__file__), '..', 'data')
O = os.path.join(os.path.dirname(__file__), '..', 'output'); os.makedirs(O, exist_ok=True)
MM = 1 / 25.4
INK = '#2E3440'; MID = '#4C566A'; LIGHT = '#AEB4BE'; RULE = '#D8DEE9'; ACCENT = '#5E81AC'
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7, 'axes.labelsize': 7, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
    'axes.edgecolor': MID, 'axes.labelcolor': INK, 'xtick.color': MID, 'ytick.color': MID, 'text.color': INK,
    'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'lines.linewidth': 0.8,
    'pdf.fonttype': 42, 'svg.fonttype': 'none', 'savefig.dpi': 600, 'svg.hashsalt': 'brain-cns-yll'})


def save(fig, name):
    meta = {'pdf': {'CreationDate': None, 'ModDate': None}, 'svg': {'Date': None}, 'png': {}}
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(os.path.join(O, f'{name}.{ext}'), bbox_inches='tight', facecolor='white', pad_inches=0.02, metadata=meta[ext])
    fig.savefig(os.path.join(O, f'{name}.tiff'), bbox_inches='tight', facecolor='white', pad_inches=0.02,
                pil_kwargs={'compression': 'tiff_lzw'})
    plt.close(fig)


def clean(ax, left=True):
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    if not left: ax.spines['left'].set_visible(False)


# ---------------- Figure 1: age distribution of deaths and YLL (brain/CNS) ----------------
y = pd.read_csv(f'{D}/yll_detail.csv')
disp = {'Y_LT1': '0-4', 'Y1-4': '0-4', 'Y_GE95': '95+'}
y['ag'] = y.age.map(lambda a: disp.get(a, a[1:]))
order = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59',
         '60-64', '65-69', '70-74', '75-79', '80-84', '85-89', '90-94', '95+']
g = y.groupby('ag').agg(deaths=('deaths', 'sum'), yll=('yll', 'sum')).reindex(order)
dp = g.deaths / g.deaths.sum() * 100; yp = g.yll / g.yll.sum() * 100
x = np.arange(len(order))
fig, ax = plt.subplots(figsize=(120 * MM, 62 * MM))
ax.axvline(12.5, color=RULE, lw=0.6, zorder=0)
ax.text(12.62, 15.6, 'Age 65', fontsize=6, color=MID, va='top', ha='left')
ax.plot(x, dp, color=MID, lw=0.7, zorder=2)
ax.plot(x, dp, 'o', ms=3.0, mfc='white', mec=MID, mew=0.7, zorder=3)
ax.plot(x, yp, color=ACCENT, lw=0.8, zorder=2)
ax.plot(x, yp, 'o', ms=3.0, mfc=ACCENT, mec=ACCENT, mew=0.7, zorder=3)
ax.text(x[15] + 0.35, dp.iloc[15] + 0.25, 'Deaths', color=MID, fontsize=6.5, ha='left', va='bottom')
ax.text(8.55, 7.7, 'Years of life lost', color=ACCENT, fontsize=6.5, ha='right', va='bottom')
ax.set_xticks(x); ax.set_xticklabels(order, rotation=45, ha='right', rotation_mode='anchor')
ax.set_xlim(-0.6, len(order) - 0.4); ax.set_ylim(0, 16)
ax.set_yticks([0, 4, 8, 12, 16]); ax.set_ylabel('Share of total (%)'); ax.set_xlabel('Age group (years)')
clean(ax)
save(fig, 'figure1')

# ---------------- Figure 2: 21 cancer sites, deaths, YLL and YLL per death ----------------
b = pd.read_csv(f'{D}/allsites_base.csv'); b = b[b.code != 'C_OTH'].sort_values('yll_per_death', ascending=True)
yy = np.arange(len(b)); isb = (b.code == 'C70-C72').values
fig, axes = plt.subplots(1, 3, figsize=(180 * MM, 92 * MM), sharey=True, gridspec_kw={'wspace': 0.12})
panels = [('deaths', 'Deaths (thousands, log scale)', 1e3, True, 'rank_deaths'),
          ('yll', 'Years of life lost (thousands, log scale)', 1e3, True, 'rank_yll'),
          ('yll_per_death', 'Years of life lost per death', 1, False, 'rank_yll_per_death')]
for ax, (col, lab, div, logx, rk), letter in zip(axes, panels, 'abc'):
    v = b[col].values / div
    for yi in yy: ax.axhline(yi, color=RULE, lw=0.35, zorder=0)
    ax.plot(v[~isb], yy[~isb], 'o', ms=3.2, mfc='white', mec=MID, mew=0.7, zorder=3)
    ax.plot(v[isb], yy[isb], 'o', ms=3.6, mfc=ACCENT, mec=ACCENT, mew=0.7, zorder=4)
    r = int(b.loc[isb, rk].iloc[0])
    suf = {1: 'st', 2: 'nd', 3: 'rd'}.get(r, 'th')
    ax.annotate(f'{r}{suf} of 21', (v[isb][0], yy[isb][0]), xytext=(5, 0), textcoords='offset points',
                fontsize=6, color=ACCENT, va='center', ha='left')
    if logx:
        ax.set_xscale('log')
        ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda t, _: f'{t:,.0f}'))
        ax.xaxis.set_minor_locator(mt.NullLocator())
    ax.set_xlabel(lab)
    clean(ax, left=False); ax.tick_params(axis='y', length=0)
    ax.text(-0.02 if letter != 'a' else -0.02, 1.01, letter, transform=ax.transAxes, fontsize=8, va='bottom', ha='left', color=INK)
axes[0].set_xlim(2.5, 400); axes[0].set_xticks([3, 10, 30, 100, 300])
axes[1].set_xlim(35, 5500); axes[1].set_xticks([50, 100, 300, 1000, 3000])
axes[2].set_xlim(8, 22.5); axes[2].set_xticks([8, 12, 16, 20])
axes[0].set_yticks(yy); axes[0].set_yticklabels(b.site.values)
for t, flag in zip(axes[0].get_yticklabels(), isb):
    if flag: t.set_color(ACCENT)
axes[0].set_ylim(-0.7, len(b) - 0.3)
save(fig, 'figure2')

# ---------------- Supplementary Figure S1: crude mortality by country ----------------
cs = pd.read_csv(f'{D}/country_results.csv')
small = cs.population < 2_000_000
c1 = cs.sort_values('deaths_per_100k'); yv = np.arange(len(c1))
fig, ax = plt.subplots(figsize=(90 * MM, 110 * MM))
for yi in yv: ax.axhline(yi, color=RULE, lw=0.35, zorder=0)
sm = (c1.population < 2_000_000).values
ax.plot(c1.deaths_per_100k.values[~sm], yv[~sm], 'o', ms=3.2, mfc=MID, mec=MID, zorder=3)
ax.plot(c1.deaths_per_100k.values[sm], yv[sm], 'o', ms=3.2, mfc='white', mec=MID, mew=0.7, zorder=3)
ax.set_yticks(yv); ax.set_yticklabels(c1.country.values); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Deaths per 100,000 population (crude)'); ax.set_xlim(3, 11); ax.set_ylim(-0.7, len(c1) - 0.3)
clean(ax, left=False)
save(fig, 'figureS1')

# ---------------- Supplementary Figure S2: VSLY-valued burden per capita by country ----------------
c2 = cs.sort_values('cost_per_capita'); yv = np.arange(len(c2)); sm = (c2.population < 2_000_000).values
fig, ax = plt.subplots(figsize=(90 * MM, 110 * MM))
for yi in yv: ax.axhline(yi, color=RULE, lw=0.35, zorder=0)
ax.plot(c2.cost_per_capita.values[~sm], yv[~sm], 'o', ms=3.2, mfc=MID, mec=MID, zorder=3)
ax.plot(c2.cost_per_capita.values[sm], yv[sm], 'o', ms=3.2, mfc='white', mec=MID, mew=0.7, zorder=3)
ax.set_yticks(yv); ax.set_yticklabels(c2.country.values); ax.tick_params(axis='y', length=0)
ax.set_xlabel('VSLY-valued burden per capita (EUR, 2024 prices)'); ax.set_xlim(50, 310); ax.set_ylim(-0.7, len(c2) - 0.3)
clean(ax, left=False)
save(fig, 'figureS2')
print('Figures 1-2 and S1-S2 written (PDF, SVG, PNG, TIFF).')
