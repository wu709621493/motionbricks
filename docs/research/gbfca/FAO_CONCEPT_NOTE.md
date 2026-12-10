# Global Bovine Fecal Chemical Atlas (GBFCA)

**Independent FAO concept note v0.1 · 11 December 2026 · PT-PYI-BEM-001 (provisional)**
  
*A One Health initiative to quantify biochemical convergence and environmental signatures in dairy cattle.*

For consideration by the FAO Animal Production and Health Division. This is an independent research proposal, not an FAO-endorsed project, approved protocol, or funding commitment.

> Harmonize the methods by which we measure the world, not the world itself.

## Executive proposition and request

Dairy cattle of the same breed consume markedly different feeds and water under different climates and production systems. We propose a coordinated, non-invasive international study to quantify how much of their fecal chemistry is conserved, and how much reflects diet, environment, physiology and microbial metabolism. The study would establish an openly documented, comparable reference atlas rather than a single global similarity percentage.

Consider convening a technical scoping group with interested Member countries, veterinary authorities, producer representatives and analytical laboratories to agree on a minimum measurement standard, assess existing datasets, and design a voluntary multi-country pilot. Subject to feasibility, explore a larger atlas aligned with the Quadripartite One Health Joint Plan of Action, extended through 2029 [1–2]. No funding or participation is assumed.

Existing metabolomics and fecal metagenomics support a conserved-function hypothesis, while showing sensitivity to diet, heat stress and physiological state [3–6]. A preliminary reanalysis of published SCFA summaries illustrates why relative and concentration-based similarity must be reported separately.

Expected public value: comparable reference ranges for animal nutrition and gut health, environmental and feed-related surveillance, manure resource characterization, and laboratory capacity building across production systems. Food safety, antimicrobial residues and environmental pathways require separately validated modules; the atlas alone cannot establish milk safety, antimicrobial resistance or disease status.

## 1. Study architecture

Start with adult lactating Holstein cows with documented breed, age, parity and days in milk. Retain local management; do not alter feeding or induce disease. Recruit farms within predefined climate and production strata (grazing, mixed and housed systems), randomly select eligible cows within farms, record refusals and coverage. Do not claim national representativeness without probability sampling and defensible weights.

| Stage | Illustrative recruitment | Purpose |
|---|---|---|
| Pilot | 6 countries × 6 farms × 10 cows = 360 cows; two locally defined seasons (720 cow-visits if complete) | Recruitment, cold chain, analytical reproducibility, missingness and variance components |
| Expansion | 20 countries × 20 farms × 10 cows = 4,000 cows; two seasons (8,000 cow-visits if complete) | Cross-system and cross-country variation; alternative: 10 farms × 20 cows per country |

### Specimens and metadata

Core: freshly voided, individually attributed feces; matched representative feed and drinking-water samples at farm/visit level; pH, dry matter, diet composition, feeding time, climate, health status, medication, housing, parity and milk yield. Add routine milk and soil samples where feasible; blood is an optional, separately justified and approved sub-study. Record timing, handling and limits of quantification. Feed/water are not necessarily individual exposures.

### Harmonized measurement and quality gates

Use targeted isotope-dilution LC-MS/MS or validated GC-based assays for SCFAs and a selected core panel; targeted LC-MS/MS for amino acids, bile acids and other metabolites; LC-HRMS for discovery; ICP-MS for elements; validated bulk nutrient assays for fiber, nitrogen and ash. Report concentrations per dry mass with wet-mass values and moisture retained. Untargeted features and identified chemicals are separate evidence tiers; microbial gene pathways indicate potential, not flux.

Split common reference materials across laboratories; distribute countries and seasons across batches rather than confounding country with instrument. Include blanks, pooled QC, internal standards, matrix-matched calibration and blinded replicates. Proposed pilot gates: at least 90% of scheduled core specimens analytically usable; median pooled-QC CV no more than 20% for quantified core analytes and inter-lab reference bias no more than 20% where appropriate. Final analyte-specific limits, stability and correction rules must be agreed and validated before expansion.

## 2. Analysis and preliminary evidence

Report (i) presence/absence Jaccard similarity on a shared validated detection panel; (ii) Bray–Curtis similarity on absolute dry-weight concentrations and separately on closed within-class compositions; (iii) separately, microbial functional pathway similarity. Publish class-stratified results and log-ratio sensitivity analyses so abundant SCFAs do not mask low-abundance signals. A provisional core analyte is above a common validated threshold in at least 90% of sampled cows in at least 80% of participating countries; report country-wise prevalence and clustered uncertainty, not a universal biological constant.

Estimate country-balanced within- and between-country similarity distributions with matched physiological strata where feasible. Hierarchically resample farms and cows, retaining repeated visits; avoid treating all cow pairs as independent. Fit mixed models for log concentrations with farm and cow nested in country, season, feed, water, parity and health covariates and crossed laboratory/batch effects. Describe confounding, missingness and dispersion; restrict permutations to justified exchangeability. Use prespecified equivalence margins rather than nonsignificance. Hold out entire farms for geography prediction and use held-out countries for transfer evaluation, not classification of unseen labels.

### Published-summary reanalysis (executed)

Seven fecal SCFAs from Neubauer et al. [3], comparing 40% concentrate baseline to three time points on 60% concentrate. Close rounded molar proportions to one; approximate concentration profiles by multiplying closed group proportions by published total SCFA. This product of group averages is not an individual-level mean.

| Contrast vs baseline | Composition similarity | Approx. concentration similarity | Total SCFA change |
|---|---:|---:|---:|
| High concentrate wk 2 | 97.1% | 76.8% | +59.6% |
| High concentrate wk 3 | 98.4% | 80.2% | +49.0% |
| High concentrate wk 4 | 97.2% | 78.4% | +54.4% |

Interpretation: stable relative profiles can coexist with large concentration differences. Descriptive group-summary comparisons from one study of 16 cows, not individual confidence intervals or multinational evidence. Public raw files identified [6–7] but not retrieved; no cross-country raw-data analysis is claimed.

## 3. Statistical feasibility and safeguards

For one prespecified two-country contrast of a continuous endpoint (e.g., log total SCFA per dry mass), two-sided alpha = 0.05. Assume equal farms per country k, m cows per farm, equal marginal variance, independent Gaussian farm effects, ICC rho, and standardized difference d = 0.5. Farm-mean variance in marginal SD units is v = rho + (1-rho)/m. The t test on farm means has 2k-2 degrees of freedom and noncentrality d/sqrt(2v/k). One season only; repeated cows do not count as independent animals.

| ICC | Effective n/country (10 × 20) | Power 10 × 20 | Power 20 × 10 |
|---:|---:|---:|---:|
| 0.01 | 168.1 | 99.1% | 99.7% |
| 0.05 | 102.6 | 92.3% | 98.1% |
| 0.10 | 69.0 | 79.3% | 94.2% |
| 0.20 | 41.7 | 57.9% | 82.9% |

Approximate effective sample size = 200/[1 + (m-1)rho]. At ICC 0.10, analytic power 79.29%, vs 79.24% in 50,000 simulated Gaussian farm-mean trials. The 80% detectable effect in the original design is d approximately 0.505. At 10% cow loss (18 cows/farm), power 77.9%.

The expanded farm design is favored at equal cow counts, but farm costs and access must be assessed. ICC and effect sizes are assumptions. No guarantee applies to 190 country pairs, multivariate endpoints, equivalence or rare contaminants; the accompanying Python script also examines Bonferroni correction. Re-estimate variance and lab QC from the pilot; preregister final endpoints, margins, missing-data rules and power model before confirmatory sampling.

### Ethics, biosafety and data rights

Obtain local animal-use determination or approval and owner consent; avoid forced collection and withholding veterinary treatment. Use trained personnel, risk-assessed specimen handling and compliant waste disposal. Prefer local analysis with shared noninfectious reference materials; cross-border specimen transfer requires veterinary/import permissions and material-transfer agreements. Keep farm identifiers and exact locations restricted; publish aggregate metadata and deidentified data under agreed licenses. Give participating laboratories equitable governance, training, access and recognition. No punitive country or farm rankings.

## 4. Implementation and coordination

| Proposed phase | Deliverable and gate |
|---|---|
| Months 0–3 | Voluntary scoping group; protocol, data dictionary, lab feasibility, ethics/biosafety and data agreements |
| Months 4–12 | Pilot collection and ring trial; preregistered QC report, measured ICC, missingness, cost and representativeness review |
| Months 13–18 | Pilot atlas and reproducible methods; independent scientific and governance review; scale only if gates pass |
| Expansion | Subject to new approvals, resources and participation: 20-country atlas and public aggregate reporting |

Suggested FAO lead: Animal Production and Health Division, with sustainable animal production/feed/genetics and livestock innovation teams; invite One Health colleagues as relevant. UNEP could advise on environmental exposures, WHO on public-health interfaces and WOAH on animal health and welfare. Proposed roles, not commitments. Country partners retain approval authority and co-design sampling and governance.

## References and data access

1. FAO Animal Production and Health Division: https://www.fao.org/agriculture/animal-production-and-health/en/
2. Quadripartite One Health Joint Plan of Action extension through 2029 (14 Aug 2026): https://www.woah.org/en/quadripartite-collaboration-extends-the-one-health-joint-plan-of-action-to-2029/
3. Neubauer et al. (2020), Animals 10:1727, Table 1: https://doi.org/10.3390/ani10101727
4. Ruiz-González et al. (2022), Metabolites 12:142: https://doi.org/10.3390/metabo12020142
5. Kim et al. (2023), Animal Bioscience 36:53–62: https://doi.org/10.5713/ab.22.0124; Teseo et al. (2022), Microbiome: https://doi.org/10.1186/s40168-022-01357-1
6. Castillo-Lopez et al. (2026), Metabolomics: https://doi.org/10.1007/s11306-026-02519-0; public dataset V2 (CC BY 4.0): https://data.mendeley.com/datasets/2w4fk6vc3k/2
7. Altered fecal microbiome and metabolome in dairy cows with left displaced abomasum (2022): https://doi.org/10.1128/spectrum.01972-22; reported raw LC-MS/MS accession: https://www.ebi.ac.uk/metabolights/MTBLS2441 (verify metadata before use).

Status: technical concept and planning analysis only. No new animal sampling, formal institutional ethics approval, FAO submission, endorsement or funding. Proponent and affiliations require confirmation before external circulation. See README and reproducible Python analysis for scope and limitations.
