# Interaction proteomics: IP, AP-MS, BioID, TurboID

Use this module when any sample is an immunoprecipitation (IP, co-IP), an affinity
purification (FLAG, HA, Strep, GFP-Trap, pulldown) or a proximity labeling experiment
(BioID, BioID2, TurboID, miniTurbo, APEX) with a streptavidin pulldown. The question is
not "which proteins differ between groups" but "which proteins are specifically recovered
with the bait above the background that sticks to beads, antibody, tag or ligase".

## 1. Recognise the design (inventory step)
- Sample names, annotation or method document contain: IP, coIP, AP, pulldown, FLAG, HA,
  Strep, GFP, bait, BioID, BirA, TurboID, miniTurbo, APEX, biotin, streptavidin.
- Control samples contain: beads (beads only), IgG (isotype), mock, empty vector (EV),
  GFP only, BirA only (ligase alone), untransfected, parental, no biotin, no bait, ctrl,
  control. `inspect_proteomics_matrix.py` flags these tokens; confirm every assignment.
- Record for each bait sample: the bait gene symbol, the tag, the control it must be
  compared with (matched by cell line, tag, ligase and batch), and whether replicates are
  biological (separate cultures or animals) or technical (re-injections). Technical
  replicates are averaged, never counted as n.

Ask in the single round of questions (never guess): which samples are baits and which are
controls, which control matches which bait, the bait gene, the labeling time and biotin
use for proximity labeling, and the confidence threshold the PI expects if stated. Also
ask whether this is the first experiment of a project (a pilot with one bait) or part of
a larger bait set, and in which batches the samples were submitted and processed.

## 2. Quantity to use
| Software | Counts (preferred for SAINT) | Intensity (preferred for limma) |
|---|---|---|
| MaxQuant proteinGroups.txt | `MS/MS count <sample>` | `LFQ intensity <sample>` (else `Intensity <sample>`) |
| FragPipe combined_protein.tsv | `<sample> Spectral Count` | `<sample> MaxLFQ Intensity` (else `Intensity`) |
| Proteome Discoverer protein export (older Excel style) | `# PSMs` per file if exported | `Abundance: F<n>: ...` (state whether the Normalized columns were used) |
| Proteome Discoverer 3.x text export (`*_Proteins.txt`, master rows only) | per sample PSMs from `*_PSMs.txt` with `scripts/pd_psm_counts.py` (`Abundances Count` is NOT a spectral count) | `Abundance F<n> Sample` (raw); `Abundances Normalized` only if justified; never `Abundances Scaled` |
| Spectronaut / DIA-NN | not available | protein group quantity per run |

Record whether the search engine normalized intensities across samples (MaxLFQ
normalization, Proteome Discoverer total peptide normalization). Global normalization
assumes most proteins do not change, which is false between a bait pulldown and a beads
only control (the control holds far fewer proteins). If it was applied, say so in Methods
and Standing Limitations.

**Conventions for pulldown quantities.**
- Intensities: the raw protein abundance (Proteome Discoverer `Abundance F<n> Sample`),
  log2, used only for samples in which the protein was identified by MS/MS (`Found in
  Sample` = High); values from feature mapping alone (match between runs) are left out.
- Normalization: within condition median normalization. Each sample is shifted so that
  its median matches the mean of the sample medians of its own condition. Replicates of a
  condition are aligned; the overall difference between bait and control is kept. Never
  median normalize bait and control samples together.
- Because that difference is kept, report the median log2 ratio (bait over control) of
  all proteins quantified in both: it is the baseline against which an intensity ratio
  is read. Abundant proteins whose ratio sits near that baseline are background even
  when their BFDR passes; name them so in the workbook (column "ratio near global
  baseline") and in Standing Limitations.
- Spectral counts: the number of high confidence PSMs assigned to each master protein in
  each sample; a PSM shared by several master proteins is counted for each of them; a
  count is kept only where the protein was identified in that sample (`Found in Sample`
  = High) and is 0 otherwise. `scripts/pd_psm_counts.py --proteins <Proteins.txt>` does
  exactly this and prints how many counts were set to 0.
- CV per condition on linear, normalized intensities, no imputation, for proteins
  quantified in at least two replicates of the condition.

## 3. Background subtraction (the core analysis)
**No imputation (facility rule).** Interaction experiments are small DDA data sets: never
impute empty values, in baits or in controls, for any test, figure or ranking. An empty
value means "not detected" and is used only as that. Empty cells stay empty in the
matrix, in every figure and in every supplementary table. Do not fill them by a rule
before scoring either (a fraction of the control mean, a detection limit): such a rule
is tuned to one data set and does not carry over to the next (section 8d). The only place a missing control value gets a
number is inside SAINTexpress-int, as a setting of the scoring model; that setting is
named in Methods and never written back into a table.

Never use plain set subtraction ("remove every protein seen in any control") as the only
rule: one stray count in one control removes a true partner, and abundant true partners
also bind beads at a low level. Report it as Tier 1 below, next to the quantitative rules.

**Feature rule.** A protein is assessed for a bait if it is detected in at least 2 of that
bait's biological replicates (at least 2 of 3, or 3 of 4; state the rule once).

**3a. Control subtraction (required for BioID and TurboID; also run for IP and AP-MS).**
Subtract the control signal from each bait replicate, protein by protein, on the original
(linear) scale, separately for spectral counts and for intensities when both exist:
- net value in bait replicate r = value in r minus the control background, where the
  control background is the highest value of that protein across the matched control
  replicates (conservative default). Repeat with the mean of the controls as a
  sensitivity check and report both.
- A protein not detected in any matched control has a background of 0: nothing is
  subtracted. This is the definition of "no detected background", not an imputed value;
  say so in Methods.
- A protein not detected in a bait replicate has no net value for that replicate (it is
  not set to 0 and not imputed).
- Net positive: net value > 0 in at least the feature rule number of bait replicates.
  Report per protein: net value per replicate, mean net value, number of replicates net
  positive, control background used (max and mean), and the fold over the highest control
  value (shown as "bait only" when the control background is 0; no pseudocount).
- Report total counts (or summed intensity) per sample beside the subtraction. Bait
  pulldowns often carry more total signal than controls, which makes many abundant
  background proteins net positive; that is why Tier 2 also needs 3b. Do not rescale to
  total signal by default (the bait itself adds signal); if totals differ more than about
  2 fold, add a total scaled subtraction as a sensitivity check and note it in Standing
  Limitations.
- For spectral counts, also report the average bait count minus the average control
  count, and their ratio when the control count is above 0.

**3b. Statistical scoring, chosen by what the data allow.**
1. At least 2 bait replicates and at least 2 controls: SAINTexpress (Teo et al. 2014, PMID
   24513533; original SAINT Choi et al. 2011, PMID 21131968), run twice on the same bait
   to control mapping whenever both quantities exist (section 8):
   - SAINTexpress-spc on spectral counts (Proteome Discoverer counts come from
     `scripts/pd_psm_counts.py`).
   - SAINTexpress-int on protein intensities. The protein intensity model of SAINTexpress
     is the one SAINTq uses when it is given protein level intensities (Teo et al. 2016,
     PMID 27119218), so write "SAINTexpress-int", not a new method name.
   Report SaintScore (AvgP, the probability of a true interaction averaged over the bait
   replicates used) and BFDR (Bayesian false discovery rate: 1 minus the mean score of
   all preys of the same run that score higher) for each input. Default threshold BFDR
   <= 0.01 for proximity labeling and <= 0.05 for AP-MS and IP, unless the PI states
   another; give the count at 0.05 as well when 0.01 is used (Table 1: preys scored, BFDR
   <= 0.05, BFDR <= 0.01 per bait and input). Submit every protein that passed the
   identification filters (high confidence master proteins, contaminants removed);
   SAINTexpress lists only preys seen in at least one bait sample, and a prey found in a
   single replicate rarely reaches confidence. The feature rule above applies to the 3a
   subtraction and tiers. State the options used: -L (number of control samples used)
   and -R (bait replicates used for scoring), set to the numbers of controls and bait
   replicates in small studies (-L 2 -R 2 for 2 and 2). Protein lengths come from the
   search results. SAINTexpress-int standardizes ln intensities, so the means and fold
   changes it prints are on its own scale: always give the log2 ratio of the submitted
   intensities (mean bait over mean control) beside them, and no ratio at all for a prey
   without a control intensity. SAINTexpress is a separate program (also bundled with
   FragPipe). If it cannot be installed in the workspace, use option 2 and say so in
   Methods; never imitate SAINT scores. Missing values in SAINTexpress-int: section 8d.
2. Intensities without SAINT: limma moderated t test of bait versus matched control on
   log2 intensities, one sided for enrichment, only for proteins measured in at least 2
   bait AND at least 2 control replicates (no imputation; proteins absent from controls are
   handled by 3a and Tier 1, without a P value). Enriched when log2FC >= 1 (2 fold) and
   BH q < 0.05.
3. One replicate per bait or no matched control: no statistics. Report the 3a subtraction
   only, labelled exploratory, and say in Standing Limitations what design would allow
   inference.

**Confidence classes when SAINTexpress ran (the headline of the report).**
- Confident with both inputs: BFDR at or below the threshold with spectral counts AND
  with intensities. These are the high confidence interactors: one number, used
  everywhere, listed in the Summary ordered by abundance in the bait samples.
- Confident with intensities only, and confident with spectral counts only: candidate
  interactors, reported with their counts and listed in the workbook. A prey confident
  with spectral counts only that has fewer than 5 spectra per bait replicate is named
  lower confidence.
- When only one quantity exists (counts only, or a DIA pulldown with intensities only),
  high confidence means BFDR at or below the threshold for that input; say which.
- Every prey also carries its 3a evidence as columns: Tier 1 (bait only), net positive,
  fold over the highest control. Table 1 of the report gives the counts per class:
  both, intensities only, spectral counts only.

**Tiers from 3a (reported for every bait; the headline only on the limma route).**
- Tier 1, bait only: detected in at least the feature rule number of bait replicates and
  in no control replicate (control background 0 in 3a).
- Tier 2, enriched: seen in controls but net positive in 3a with the max control
  background AND passing 3b (SAINT BFDR threshold, or limma q and fold rule).
- Net positive only: net positive in 3a but not passing 3b (or 3b not possible); reported
  in the supplementary workbook and named as lower confidence.
- Background: everything else assessed.
On the limma route (option 2), high confidence interactors = Tier 1 plus Tier 2.

**Optional annotation.** CRAPome frequency (Mellacheruvu et al. 2013, PMID 23921808):
add the percentage of CRAPome control experiments containing each protein when the user
provides the CRAPome export or the site is reachable. It annotates; it never removes a
protein on its own.

## 4. Sanity checks (Results, QC subsection)
- The bait itself is among the most enriched proteins in its own pulldown (proximity
  labeling baits biotinylate themselves). If not, stop and ask.
- Streptavidin pulldowns: endogenously biotinylated carboxylases (PC, PCCA, MCCC1, ACACA,
  ACACB) should be at similar levels in baits and controls; if they are called
  interactors, the control does not match.
- Depth (proteins per sample) for baits and controls; controls with very low depth inflate
  Tier 1. Report depth per sample.
- Replicate agreement: correlation of log2 intensities between replicates of each bait.
- Known partners: if the PI names expected partners, show where they rank (from the data,
  never asserted from memory; any literature statement needs a PubMed verified reference).

## 5. Figures (adapt; 6 to 10 in the main report)
1. Sample accounting and depth per sample (baits and controls).
2. Replicate correlation heatmap.
3. Enrichment volcano per bait (log2FC versus control on x, minus log10 q on y), bait
   protein labelled, Tier 1 and Tier 2 coloured, threshold lines drawn.
4. Control subtraction plot per bait: net value (bait minus highest control) for the top
   proteins, one point per replicate, Tier 1 and Tier 2 coloured; and a tier bar chart
   (Tier 1, Tier 2, net positive only, background).
5. Dot plot of high confidence interactors across baits (colour = log2FC, size = average
   count or intensity), the ProHits-viz style layout without needing that tool.
6. Overlap between baits (UpSet style bars rather than Venn diagrams when more than 3).
   With one bait: overlap of the two SAINT inputs (both, intensities only, spectral
   counts only) as a bar chart, and BFDR with spectral counts against BFDR with
   intensities as a scatter.
7. Enrichment dot plots (see `enrichment_analysis.md`).
8. Box plots for the preys confident with both inputs (up to 20, ranked by abundance in
   the bait samples): spectral counts and log2 intensities in control and bait samples,
   one point per sample, a line joining the control and bait sample of the same batch, a
   cross for a sample without a value, BFDR of each input in the panel title.
9. Bait panel: bait abundance per sample (not quantified shown as such) and, when a
   custom bait sequence was searched, its sequence coverage by condition.
10. Supplementary SAINT diagnostics: bait against control quantity of every scored prey
   with the endogenously biotinylated carboxylases labelled; 1 minus BFDR against
   SaintScore; SaintScore distribution; agreement table of the two inputs (scored,
   confident, both, either, Jaccard overlap).
11. When samples came in batches: variance explained by batch and by condition before and
   after batch correction, and the PCA after correction (section 8c). Supplementary:
   replicate correlations before and after.

## 6. Wording
- AP-MS and IP: proteins "co-purified with" or "were recovered with" the bait; a
  co-purifying protein can bind indirectly through a complex.
- BioID and TurboID: proteins "proximal to" or "labeled near" the bait (within the
  labeling radius during the labeling time), not "binding" (BioID: Roux et al. 2012, PMID
  22412018; TurboID: Branon et al. 2018, PMID 30125270). Verify these references again
  in PubMed in the session before citing them in a report.
- Never call a protein a "direct interactor" from these data alone.

## 7. Cover footer for interaction reports
`Materials & Analytes: <n> bait samples | <n> control samples | <n> baits | <n> proteins assessed | <n> high confidence interactors`

## 8. Small pulldown and proximity labeling studies
Most pulldown projects are small: one or two baits, 2 or 3 replicates, sometimes spread
over batches. Apply all of these rules.

**8a. Check the search database first.** Read the FASTA name, source and number of
sequences from the search parameters. The database must cover the organism's protein
coding genes. For an organism whose reviewed (Swiss-Prot) set is much smaller than its
gene count, the search must use the full UniProt reference proteome (Swiss-Prot plus
TrEMBL, with or without isoforms as the facility does), not the reviewed entries alone,
which can miss a large part of the proteome.
Compare the number of sequences searched with the organism's reference proteome on
UniProt (look it up in the session, never from memory). If the searched set is clearly
smaller than the reference proteome: stop before the analysis and ask for a new search
(unattended: sanity FAIL, "database incomplete: reviewed entries only"). Methods state
the database, its release or download date, the number of sequences and whether isoforms
were included.

**8b. Keep the report proportionate.** For a single bait pilot (the first experiment of a
project, to which controls such as the ligase alone, or more baits, may be added later),
write a short report: depth and replicate agreement, bait recovery, the batch table,
scoring, the interactor list and its enrichment. Leave out extended exploratory analyses;
they are redone when the full bait set arrives. Say in Conclusions which added controls
or baits would strengthen the next round, as a suggestion (ligase alone control, more
replicates), without claiming results they would give.

**8c. Batches.** Tabulate batch against condition before anything else.
- Balanced (every batch holds bait and control samples): batch correction is allowed.
  Intensities: ComBat (R package sva) on the normalized log2 values, parametric empirical
  Bayes, batch means only (`mean.only = TRUE`), condition as covariate (Johnson et al.
  2007, PMID 16632515). Spectral counts: ComBat-seq (sva; negative binomial model,
  condition as the biological group), which keeps integer counts (Zhang et al. 2020,
  PMID 33015620; built for RNA sequencing counts, so its use on spectral counts is an
  adaptation and is said so in Methods). Both corrected inputs go to SAINTexpress so that
  the two scorings are comparable. The same corrected intensities are used for the
  correlation, clustering and PCA figures.
- Nothing is filled in to make the correction possible. ComBat needs a value in every
  sample, so it is fitted on the proteins quantified in every sample. Proteins with empty
  values are left uncorrected unless the facility has its own documented method for them;
  give the numbers corrected and left uncorrected in Methods. ComBat-seq adjusts the
  proteins with counts in every batch and leaves the others unchanged; report that
  number too.
- Report ComBat's shrinkage of the batch effects when it is close to 1: with one sample
  of each condition per batch there is no shrinkage and ComBat simply removes each
  protein's batch difference.
- Not balanced or fully confounded (bait in one batch, controls in another): no batch
  correction. A correction that keeps the condition effect can create false differences
  when groups are spread unevenly over batches (Nygaard et al. 2016, PMID 26272994).
  Score within batch where a batch holds both, otherwise report descriptively and put the
  confounding first in Standing Limitations.
- Always run SAINTexpress on the uncorrected inputs too and report both: confident
  without correction, confident with correction, and confident either way, for each
  input. In a study with one sample of each condition per batch, correction can more than
  double the spectral count calls, mostly by raising preys with 2 or 3 spectra and no
  control spectra. So: every prey gets a column "confident without batch correction (yes
  or no)"; a prey confident only after correction is flagged in the table; and a spectral
  count prey with fewer than 5 uncorrected spectra per bait replicate is lower confidence
  whatever its corrected count.
- Standing Limitations state that batch corrected values are not independent
  measurements and that correction changes the control distribution each replicate is
  scored against, so it changes the SAINT scores and their stringency.
- QC shown for batches, all on the proteins quantified in every sample (no imputation):
  the share of total variance explained by batch, then condition, and the residual
  (sequential sums of squares of per protein linear models, summed over proteins) for
  raw, normalized and batch corrected values; Pearson correlations before and after;
  PCA before and after (centred, not scaled). With one sample of each condition per
  batch, say that the residual is where the batches disagree about the condition
  difference, which correction cannot remove.

**8d. Missing values in SAINTexpress-int.**
- Describe in Methods how the SAINTexpress-int build that was run treats a prey with no
  intensity in the controls (read the program's documentation or source; do not describe
  it from memory). A baseline that is high relative to the data makes preys found only
  with the bait barely stand out; a low baseline makes them stand out strongly.
- Input: the normalized (and, when batches are balanced, batch corrected) intensities on
  the linear scale; an empty value is left out of that sample's input, never filled.
- A facility may run a modified build of SAINTexpress-int (for example a different
  baseline for missing intensities or a different minimum separation between the
  interaction and background distributions). Use it only when the facility supplies the
  build, or its source, in a form that runs where the analysis runs. Then: name it "a
  modified build of SAINTexpress <version>" in Methods with each change listed, state in
  Standing Limitations whether it has been benchmarked on a data set with known
  interactors ("scoring method under validation" until it has), and report the count
  from the unmodified program beside it. Never rebuild or imitate a modification from a
  description, and never present unmodified results under a modified program's name.
- Without it: run the unmodified program and rely on spectral counts and on Tier 1 of 3a
  for preys seen only with the bait.
- Either way, a fold change for a prey with no control intensity rests on the baseline,
  not on a measurement: show "not quantified in controls" instead of a ratio, and do not
  rank such a prey above preys supported by both inputs.

**8e. What the report says and delivers.**
- Samples and Methods wording: samples are received as undigested proteins bound to
  beads; the proteins are digested with trypsin and the peptides are analysed by
  LC-MS/MS. Never write that "undigested samples were analysed".
- Summary highlights, in this order when the data hold them: proteins and peptide groups
  identified; proteins quantified in at least one sample and in every sample; median CV
  per condition; variance explained by batch and by condition before and after
  correction; replicate correlation range; the bait quantified in every bait sample and
  in no control; confident interactors by class (both inputs, spectral counts only,
  intensities only); the both inputs list ordered by abundance in the bait samples.
- A short "How to use these results" paragraph in Results: start from preys confident
  with both inputs; treat preys confident with one input as candidates to validate;
  spectral count only preys with few spectra are the weakest; a prey absent from this
  list is not shown to be absent from the bait's surroundings.
- Supplementary files: (1) protein intensity matrix, (2) SAINTexpress results for both
  inputs, with and without batch correction, with the class and the 3a columns,
  (3) search parameters, and (4) the SAINT input files (bait, prey, interaction) and
  output lists in a `SAINT_files` folder, which load directly into ProHits-viz
  (prohits-viz.org; Knight et al. 2017, PMID 28661499) for dot plots and further
  visualisation. Say so in the report.
- Standing Limitations for a small pulldown study always cover: scores rest on few
  measurements (for example 2 bait replicates against 2 controls); spectral counts are
  coarse for low abundance proteins, while intensities depend on normalization and on
  how missing values are handled; preys confident with one input are mostly close to
  the threshold; batch corrected values are not independent measurements; a high SAINT
  score shows enrichment over the controls, not direct binding; when the control carries
  no ligase (a wild type strain, beads only), it does not account for labeling by the
  ligase itself; candidates need independent confirmation.
- Open items for the user (ASSUMPTIONS_AND_OPEN_QUESTIONS.md, not the client report):
  which search engine was used and whether another would improve identification, and
  which SAINTexpress build was run.

Verify every reference in this section again in PubMed in the session before citing it
in a report.
