# GBFCA v0.1 — Biochemical Environmental Memory

**PT-PYI-BEM-001 (provisional) | Perception Theory / PyIgnite / OpenIRB-style review | 2026-12-11**

Public research proposal for discussion. Not a formal ethics approval, FAO submission or endorsement. No new animal study, external correspondence or funding. See [English concept note](FAO_CONCEPT_NOTE.md).

Research question: how much of the chemical information in feed, water and environment is retained, transformed or erased by the host and gut microbial metabolism? Separate material presence, absolute abundance and composition, and microbial metabolic potential. Country is not an intrinsic biological property or a causal exposure; control for management, laboratory, physiology and sampling. No claim of national rankings.

## Reproduce

Install Python 3, NumPy and SciPy in an isolated environment.

```sh
python -m pip install numpy scipy
python gbfca_analysis.py --out results
```

The script includes the source values and regenerates:
- results/published_scfa_input.csv
- results/published_summary_reanalysis.csv
- results/power_sensitivity.csv
- results/validation.json

The input table is from Neubauer et al., Animals 2020, 10:1727, Table 1 (https://doi.org/10.3390/ani10101727); credit the original authors. Original table checked again before publication. Close group molar proportions and multiply by published total SCFA concentration for approximate group concentration profiles. No individual-level sample matrix was available, no individual-level confidence interval can be calculated from these summaries, and no country-level estimate was made. Seven SCFAs only. The power model assumes balanced independent farms, Gaussian marginal variance and one prespecified two-country contrast; the 50,000-run simulation independently generates Gaussian farm means, not empirical animals. ICC and effect sizes are hypothetical. The 190-pair Bonferroni rows are a sensitivity scenario, not a multivariate atlas power calculation. The noncentral-t integral is evaluated by generalized Gauss-Laguerre quadrature.

## Execution record

Re-executed original Python script locally before dispatch. All six assertions passed; the four output files matched the original technical package byte-for-byte in that runtime. Seed 20261211; analytic power 0.7929117586110958; simulated power 0.79244 (50,000 trials). At ICC 0.10, increasing from 10 farms × 20 cows to 20 farms × 10 cows gives power 0.9422919984382835 for the same hypothetical contrast. Published-summary composition similarity 97.1–98.4%; approximate concentration similarity 76.8–80.2%. These values concern a single diet study, not a global similarity estimate.

The public version uses Markdown and reproducible Python rather than uploading the original DOCX and ZIP binaries. Generated CSV/JSON files can be reproduced locally; no individual-animal files are redistributed. No full-repository CI or independent remote module execution claimed.

## Source registry and scope

- Kim et al., Animal Bioscience 36:53–62, DOI 10.5713/ab.22.0124: reported nominal differential metabolite fractions across rumen, urine, feces. No raw values or multiplicity-adjusted inference claimed.
- Ruiz-González et al., Metabolites 2022, 12:142, DOI 10.3390/metabo12020142: targeted panel dominated by VFAs in measured molar amounts; not total fecal mass.
- Teseo et al., Microbiome 2022, DOI 10.1186/s40168-022-01357-1: 436 bovine fecal metagenomes, six countries; genetic metabolic potential rather than measured chemistry.
- Castillo-Lopez et al. 2026, DOI 10.1007/s11306-026-02519-0; Mendeley Data V2 https://data.mendeley.com/datasets/2w4fk6vc3k/2 (CC BY 4.0): listing includes Fecal_Metabolome_Data_May16.xlsx. Listing reconfirmed; workbook not downloaded. Obtain and verify sample IDs, diet and period metadata, units, annotation, missingness, repeated animals, and license before individual-level reanalysis.
- MetaboLights MTBLS2441, reported by DOI 10.1128/spectrum.01972-22: raw LC-MS/MS accession identified; not downloaded. Disease case/control is not a general healthy population reference. Verify accession and metadata before use.

## OpenIRB-style preliminary review

Disposition: scientifically plausible; suitable to circulate a concept for discussion, not approved for sampling. Feces collected after natural voiding with individual attribution; no experimental disease induction, intentional diet change or treatment withdrawal. Obtain local animal-use determinations and farm consent, and optional blood approvals separately. Maintain biosafety, controlled specimen transfers, confidentiality, equitable participation and data access; no country rankings. Use pilot to estimate variance, cost, retention, analytical comparability and country/management overlap. Gate larger study on verified QC, preregistered endpoint and equivalence definitions, statistical plan and local approvals. Source accession identification is not raw-data validation. OpenIRB and PyIgnite are workflow labels here; no executable service was exposed, so the review and computation were performed locally rather than submitted to an external module.

> 我們要統一的是測量世界的方法，而不是世界本身。
