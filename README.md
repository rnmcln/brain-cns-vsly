# Value of a statistical life year (VSLY) burden of brain and CNS cancer mortality in Europe

Analysis code and data for a study estimating the VSLY-based mortality burden of brain and
central nervous system (CNS) cancers (ICD-10: C70–C72) across 31 European countries, with a
method-matched comparison against bladder cancer and seven other cancers. All quantities are
computed from public Eurostat data using a single, transparent pipeline.

## Summary of the work

**Question.** Incidence, survival, and direct-expenditure metrics convey the burden of
low-incidence, high-premature-mortality cancers incompletely. This analysis values premature
mortality explicitly, using the value of a statistical life year (VSLY) framework, and asks how
the relative burden of brain and CNS cancers changes under that lens.

**Data.** Age-specific cause-of-death counts (Eurostat `hlth_cd_aro`, 2023), single-year period
life tables by sex (`demo_mlexpec`), general-population median age (`demo_pjanind`), and GDP per
capita (`nama_10_pc`), for 31 European countries. Country-specific VSLY values are those published
by Bencina et al. (*J Cancer Policy* 2026;48:100728), derived from national value of a statistical
life (VSL) at a 3% discount rate. Data extracted 1 July 2026; 2023 is the most recent year with
complete coverage (2024 covered only 16 countries at extraction). The United Kingdom is excluded
because Eurostat C70–C72 data end in 2018.

**Method.** Years of life lost (YLL) are computed as undiscounted remaining life expectancy at the
standard five-year age-band midpoint, multiplied by deaths, summed by country. VSLY-based burden is
YLL × country VSLY. To keep cross-cancer comparisons method-matched and reproducible, bladder cancer
and seven other cancers are recomputed under the identical pipeline for 2023 rather than taken from
published totals. A Shapley decomposition partitions the brain/CNS versus bladder difference into
death count, YLL per death, and average VSLY per YLL.

**Key results.**

- Brain/CNS: 34,103 deaths, 688,800 YLL, VSLY burden **EUR 85.4 billion** (2023, 31 countries).
- Mean age at death 66.1 years; 40.7% of deaths but 64.6% of YLL and 64.7% of the burden before age 65.
- Recomputed identically, this is **about 1.6 times** the bladder cancer burden (EUR 52.0 billion),
  reflecting a mean age at death ~13 years younger and ~1.9 times the YLL per death, partly offset by
  fewer deaths. The published Bencina bladder estimate (EUR 28.5 billion) is lower because its YLL per
  death (5.3) is about half the undiscounted remaining life expectancy used here; recomputation removes
  this incompatibility.
- Among nine cancers recomputed under the same framework, brain/CNS has the **youngest mean age at
  death and the highest YLL per death**, though its total burden is smaller than lung, colorectal,
  breast, and pancreatic cancer.
- Among the nine cancers, brain/CNS ranks eighth by deaths, sixth by YLL and burden, and first by YLL
  per death in every scenario; the brain-to-bladder ratio spans 1.40 (consistently discounted life
  years) to 1.70 across sex-specific YLL, a common reference life table, discount rate (0%/1.5%/5%),
  VSL income elasticity (0.8/1.0/1.2), midpoint choice, uniform-VSLY, fractional-annuity, and
  2021–2023 multi-year scenarios.

The result is a measurement contribution: it shows the relative burden changes substantially when
premature mortality is valued explicitly. It does not, by itself, establish that resource allocation
across cancers is disproportionate.

## Requirements

Python 3.10+. `pip install -r requirements.txt`.

## Pipeline

Run in order from `scripts/`. Step 1 requires internet; steps 2–6 run offline from cached data.

1. `01_fetch_data.py` — fetch mortality (brain, bladder, seven other cancers; sex-specific; 2021–2023), life tables, median age, GDP per capita
2. `02_compute_yll.py` — brain/CNS YLL (base case: combined-sex, standard midpoints)
3. `03_compute_burden.py` — apply country VSLY, compute burden
4. `04_sensitivity.py` — recompute comparators, sensitivity analyses, Shapley decomposition
5. `07_extended_sensitivities.py` — discounted life years, common reference life table, sex-specific nine-cancer comparison, fractional annuity, 2021–2023 mortality, rank table
6. `05_generate_tables.py` — Tables 1–2 and Supplementary Tables S1–S11
7. `06_generate_figures.py` — Figures 1–3 (Figure 1 = rank transition) and Supplementary Figures S1–S2

`config.py` holds shared constants; `yll_lib.py` holds the YLL functions. To verify reproducibility,
re-run steps 2–6 and confirm the printed totals.

## VSLY derivation

For each country *i*: `VSLY_i = VSL_i / A_i`, with annuity-due factor
`A_i = sum_{t=0}^{T_i} (1+r)^{-t}`, `r = 0.03`, and `T_i` the remaining life expectancy at the
general-population median age, rounded to the nearest whole year (round-half-to-even) before computing
`A_i` (e.g. T = 40.2 → 40 → A = 24.11; T = 44.5 → 44 → A = 25.25). Base-case values follow Bencina
et al. (2026); discount-rate and income-elasticity sensitivities re-derive VSLY from national VSL.

## Data sources

| Dataset | Eurostat code | Use |
|---|---|---|
| Cause-of-death mortality, by sex and age | `hlth_cd_aro` | deaths (C70–C72; C67; seven other cancers) |
| Period life tables, by sex and single year of age | `demo_mlexpec` | remaining life expectancy |
| Population structure indicators (median age) | `demo_pjanind` | VSLY annuitisation base |
| GDP per capita, current prices | `nama_10_pc` | income-elasticity sensitivity |

## Repository structure

```
scripts/   config.py, yll_lib.py, 01–06 pipeline scripts
data/      vsly_derivation.csv, derived results, and raw/ (Eurostat extracts)
output/    figure1-3 and figureS1-S2 (PDF vector + 600 dpi PNG + TIFF), table1-2 (CSV), tableS3/S9 (CSV), tables.xlsx (Tables S1-S11)
```

## License

- Data: Eurostat open data (CC BY 4.0).
- Code: MIT License (see `LICENSE`).
