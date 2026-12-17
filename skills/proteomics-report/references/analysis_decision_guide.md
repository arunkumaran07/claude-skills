# Proteomics analysis decision guide

## 1. Ingest
| Source | Quantity column | IDs to keep |
|---|---|---|
| Spectronaut (pivot / ConditionSetup) | `PG.Quantity` or `[n] sample.PG.Quantity` | PG.ProteinGroups, PG.Genes |
| DIA-NN `report.pg_matrix.tsv` | one column per run | Protein.Group, Genes |
| FragPipe `combined_protein.tsv` | `MaxLFQ Intensity` columns | Protein ID, Gene |
| MaxQuant `proteinGroups.txt` | `LFQ intensity` columns (DDA counts: `MS/MS count`) | Majority protein IDs, Gene names; drop Reverse, Potential contaminant, Only identified by site |
| FragPipe DDA | `MaxLFQ Intensity` (counts: `Spectral Count`) | Protein ID, Gene |
| Proteome Discoverer protein export | `Abundance: F<n>: ...` or `Abundances (Normalized): ...` (state which) | Accession, Gene Symbol or Description (GN=); drop contaminant rows; keep only master proteins (Master = IsMasterProtein) when that column exists |
| Proteome Discoverer 3.x text export (folder of `<study>_*.txt`) | `*_Proteins.txt`: `Abundance F<n> Sample` (raw) or `Abundances Normalized F<n> Sample`; `Abundances Scaled` (rescaled to 100) and `Abundances Count` (quantified peptides) are not abundances | master rows only (Master = IsMasterProtein; the rest are isoforms and candidates); F-numbers to samples from `*_StudyInformation.txt` or `*_InputFiles.txt`; settings from `*_Methods.txt` and `*_SearchParameters.txt`; `Found in Sample` = High (identified) or Peak Found (quantified by feature mapping only) |
| Annotated xlsx (metadata rows above the samples) | sample columns under metadata rows | Genes (first column) |

- Detect scale: values under about 40 are log2 already; otherwise log2 transform.
- 0 and NaN are missing ("not detected"), never zero abundance.
- Metadata rows (Condition_Label, Timepoint, Replicate, Batch) beat sample ID parsing.
- Technical replicate injections: keep separate and block on subject, or average before
  subject-level analysis; state which.

## 1a. Acquisition mode: DDA or DIA
Decide from the method document and the export (DIA-NN, Spectronaut and DIA-PASEF are
DIA; MaxQuant, Proteome Discoverer and FragPipe exports with spectral counts are usually
DDA; ask if unclear). Write the mode in Methods and Table 1.
- DDA usually has more empty values than DIA, and they depend on abundance and on chance
  selection for fragmentation. Report the real figure from
  `inspect_proteomics_matrix.py`; never quote a typical value.
- Match between runs (MaxQuant, FragPipe) transfers identifications across runs and fills
  many empty values; record whether it was on. It raises depth but can transfer wrong
  identifications, so mention it in Methods.
- Use intensities (LFQ, MaxLFQ, Abundance) for group comparisons; use spectral counts
  only for interaction scoring (SAINT) or when no intensities exist.
- Consider a stricter feature rule for DDA group comparisons (at least 70% per group is
  the default; never lower it to rescue proteins) and always run the detection analysis
  (section 6) for proteins outside the tested set.
- Imputation (facility rule): impute only in large DIA data sets. Never impute small DDA
  data sets, especially knockout (KO) and BioID experiments: tests use measured values,
  PCA and clustering use proteins measured in every sample, and proteins missing from
  one group go to the detection analysis (section 6). Say in Methods that nothing was
  imputed.

## 1b. Experiment type: whole proteome or interaction
If any sample is an IP, affinity purification, BioID, TurboID or APEX pulldown, or any
sample is a beads only, IgG, mock, empty vector or ligase only control, follow
`interaction_proteomics.md` for the analysis and the report structure. Whole proteome
designs follow sections 2 to 9 below.

## 2. QC (always)
- Depth (protein groups per sample) by group, batch and timepoint; test depth vs outcome.
- Missingness per sample and per protein; detection rate vs abundance.
- Intensity distribution summary per sample (median, IQR), sample correlation (same
  subject vs different subjects), PCA coloured by group, batch and depth.
- Pooled QC CVs (median CV of proteins in QC injections).
- Plasma/serum: erythrocyte, platelet and coagulation quality marker panels (Geyer et al.,
  verify in PubMed) with number of panel members measured.
- Outliers: flag by depth and correlation, exclude only with a stated rule, list them.

## 3. Feature rule
Default: protein measured in at least 70% of samples of at least one group (or at least n
per group by timepoint cell for longitudinal designs). Report how many proteins enter
testing and how this subset differs in abundance from the rest. One tested set, one number.

## 4. Normalization
Use what the search engine did (ask if unknown). If none: median centring of log2 values
on proteins detected in all samples. State it in Methods; never normalize silently.

## 5. Models

| Design | Primary model | Notes |
|---|---|---|
| 2 or more independent groups, one sample per subject | limma (lmFit + eBayes) on log2, BH | covariates (sex, batch, depth) as fixed effects |
| Within-subject contrast (timepoints, pre/post, tumour vs normal pairs) | limma with subject blocking (duplicateCorrelation) or paired design | keep pairing in permutations |
| Subject-level variable with repeated samples | one value per subject (mean of draws after removing draw effects) with limma; or lmer with Kenward-Roger df; calibrate with subject-level permutation | consensus duplicateCorrelation is anticonservative here |
| Longitudinal trajectory | group x time in a mixed model; time course within groups | do not claim group difference in course unless the interaction is tested |
| Continuous exposure (dose, days, score) | limma or lmer with the exposure; justify transform a priori; sensitivity to coding | check truncation and competing risks |
| Multiple tissues from the same animals | per tissue models; cross tissue concordance of log2FC | the multi-omics integration is a separate project |
| Bait pulldown versus matched control (IP, AP-MS, BioID, TurboID) | SAINTexpress on spectral counts and on intensities (confident with both = high confidence), with control subtraction (bait minus highest control) and tiers; one sided limma on proteins measured in both when SAINTexpress cannot run; no imputation | database check, batch table, with and without batch correction, small study rules: `interaction_proteomics.md` section 8 |

**Normal or control group (facility standing rule).** Whenever the study holds a normal
group (healthy or unaffected tissue, healthy donors, wild type, untreated, vehicle),
every other group is compared with it, and the comparison of the group the project is
named for against the normal group is the primary comparison unless the user or the PI names
another. Comparisons between disease groups (one tumour subtype against another) are
kept as secondary. Tumour and normal tissue differ in a large share of the proteome, so
give the number of proteins that differ in each direction, show the subtype specific
part (proteins that differ from normal in one subtype and not in the others), and run
the enrichment on both. Never guess that a group is the normal one from its code: take
it from the sample sheet, the method document or the user.

Defaults: BH FDR 0.05 with |log2FC| >= log2(1.5) = 0.585 unless the project specifies 2
fold. Always plot p value histograms; a spike near 1 or a U shape signals a problem.

## 6. Missingness beyond the tested set
Detection analysis: per protein, proportion detected by group (logistic or Fisher on
subjects, not samples); report as exploratory.

## 7. Enrichment
Follow `enrichment_analysis.md`. Whole proteome comparisons: ranked tests (limma
camera/cameraPR or fgsea on the moderated t) with Hallmark and Reactome gene sets, plus
ORA of the significant up and down lists separately with GO and Reactome; background =
tested proteins. Interaction experiments: ORA of the high confidence interactors of each
bait; background = all proteins assessed for that bait. Report redundancy between
overlapping sets.

## 8. Machine learning (large studies only, exploratory)
Considered only when the study has more than 20 samples with clearly annotated groups
(the facility profile's definition of a large study) and the aim is classification, a biomarker panel or
prediction. Classification of tumour subtypes (or other disease subtypes) in such a
cohort is a standard use: random forest, with elastic net beside it. Never for
interaction experiments, 20 samples or fewer, or confounded designs. Nested, repeated,
participant grouped cross validation, every data dependent step inside the folds, a
label permutation null, per class sensitivity and a confusion matrix for more than two
classes, AUC with CI and balanced accuracy, class imbalance stated. Full rules and
references: `expert_review.md` section D. The expert reviewer confirms the decision
either way.
- Random forest needs a complete matrix: use the proteins measured in every included
  sample, or apply the large DIA imputation rule of the facility profile inside the training folds only and
  say which.
- A class that sits mostly in its own acquisition batch cannot be told apart from the
  batch by any classifier. Report its performance with that statement, add a model on
  the classes that share batches as the clean reference, and show whether the top
  ranked proteins of the confounded class also differ in its samples from shared batches.
- Figures: confusion matrix or ROC curves with the permutation band, and the top
  proteins by importance (selection frequency across folds) as dot plots by group.

## 8b. Standard figure set for group studies (more than 20 samples)
Heatmap of the significant proteins of the primary comparison (and one of subtype
specific proteins when there are several disease groups), a volcano plot for every
comparison against the normal group and for the main secondary comparisons, PCA, and
t-SNE, each embedding coloured once by group and once by batch.
- t-SNE (R package Rtsne): input = the proteins measured in every included sample (no
  imputation) or their leading principal components; one point per participant when
  participants have several runs; perplexity below (n - 1) / 3 and stated; PCA
  initialisation and a fixed seed, stated (Kobak and Berens 2019, PMID 31780648; verify
  again before citing). Say in the legend that t-SNE shows which samples are neighbours
  and that distances between separate clusters are not measurements; PCA stays the
  figure for global structure. Exploratory: no test is run on the embedding.

## 8a. Clinical data
When the sample sheet holds outcome, progression, response, stage or other clinical
columns, plan the matching analyses and figures (survival association, progression,
biomarker discrimination) from the table in `expert_review.md` section C, within its
minimum numbers.

## 9. Small n
n of 2 or 3 per group: show per sample values, call contrasts exploratory, prefer
moderated statistics (limma) over plain t tests.
