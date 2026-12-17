# Choosing the analysis from what is in the folder

Decide from the data, then confirm the one or two genuinely ambiguous points with the user.

## Read the data first
- Units: ng per extracted volume, ng/mL, µM, nmol/g. Check the conversion arithmetic
  (ng/extract x 1000 / volume = ng/mL; ng/mL / MW = µM) and derive the MW the file used.
  Flag MWs that differ from the standard value.
- Tissue homogenates: values are per volume of homogenate unless a tissue weight or
  protein column exists. If none, say so in Standing Limitations and avoid comparing
  absolute tissue and plasma concentrations.
- Sample ID patterns: prefix letters usually encode group, trailing digits the replicate,
  shared IDs across sheets usually the same subject (confirm).
- Missing, zero or "<LLOQ" values: count them per analyte and group; decide on handling
  (report as below LLOQ, impute LLOQ/2 only with the user's agreement).

## Designs and default analyses

| Design | Primary analysis | Supporting analyses |
|---|---|---|
| 2 groups, independent | Welch t test on log2; Mann Whitney check | fold change with CI, dot plots |
| 3+ groups, independent | One way ANOVA on log2 with Tukey HSD; Kruskal Wallis check; BH across analytes per matrix | fold change vs reference group forest plot, heatmap, PCA |
| 2x2 factorial (only if the user confirms the factors) | Two way ANOVA on log2 with interaction | interaction plots |
| Same subject, two matrices | Spearman per analyte across subjects (asymptotic p, BH) | scatter coloured by group; note that pooled correlations include group effects |
| Paired within subject (e.g. tumour vs normal, pre vs post) | Paired t test on log2 differences or Wilcoxon signed rank; mixed model when unbalanced | within subject spaghetti plots; keep pairing in every analysis (permutations shuffle within subject) |
| Longitudinal (timepoints per patient) | Per patient change from baseline; linear mixed model log2 value ~ time + (1 | patient) as exploratory | spaghetti plot, percent of on treatment samples below baseline |
| Enantiomers or isomers (D/L) | Report each plus ratio (e.g. D/L) | ratio by group or tumour type |
| Pathway panel | Literature ratios with citations (e.g. GABR = Arg/(Orn+Cit), Arg/ADMA) | ratio plots |

## Small groups
With n = 2 or 3 per group, present per sample values and medians, run the tests but call
pairwise contrasts exploratory, and say so in Standing Limitations. Rank tests cannot reach
small p values at these sizes; mention that rather than hiding them.

## Multiple testing
Tukey controls error within an analyte; BH across analytes within a matrix for omnibus
tests. Keep ratio families separate from analyte families.

## Always include
- Sample inventory table (per group and matrix, paired subjects)
- Analyte table with role in the pathway (cited) and MW used
- Appendix with every sample level value
- Results workbook: tidy data, summaries, omnibus tests, all pairwise contrasts, ratios,
  correlations, PCA variance

## Clinical data
When the sample sheet holds outcome, progression, response, stage or other clinical
columns, plan the matching analyses and figures (survival association, progression,
biomarker discrimination) from the table in `expert_review.md` section C, within its
minimum numbers.

## Machine learning (large studies only, exploratory)
Considered only when the study has more than 20 samples with clearly annotated groups
(the facility profile's definition of a large study), the panel has about 10 analytes or more, and the
aim is classification, a biomarker panel or prediction. Rules and references:
`expert_review.md` section D. The expert reviewer confirms the decision either way.
