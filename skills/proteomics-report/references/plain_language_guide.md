# Plain language guide for lab reports

## Who reads the report
Mostly biologists: principal investigators, clinicians, postdocs and students in biology
and medicine, and the lab director. They know what a protein, peptide, gene, enzyme,
antibody, cell, tissue, plasma, serum, metabolite and amino acid are, and what a mean,
standard deviation and P value are. They are not specialists in mass spectrometry,
proteomics, metabolomics, statistics or bioinformatics, and they will not know every term
those fields use.

## Rules
1. Do not explain basic biology. Never write "proteins, the building blocks of cells" or
   "peptides (short chains of amino acids)". It reads as condescending.
2. Explain every field specific term the first time it appears in the body, in a short
   phrase in brackets or a clause, then list it in Table 1 (Abbreviations and technical
   terms). Use the meanings below so every report uses the same words.
3. Spell out every abbreviation at first use on the cover and again at first use in the
   body. One abbreviation, one meaning per report.
4. Prefer the plain word: "empty value" or "not detected" before "missing value";
   "adjusted for the number of proteins tested" before "multiplicity corrected"; "fold
   higher" beside every log2 fold change.
5. Say what each analysis is for before saying how it was done ("To find proteins
   recovered with the bait above the beads only background, ...").
6. Software names are named, not explained (limma, SAINTexpress, clusterProfiler); say
   in a clause what the software did.
7. Keep sentences short (about 25 words or fewer) and one idea per sentence.
8. The rules on dashes, positives only in Summary and Conclusions, and caveats in Standing
   Limitations still apply.

## Statistics in plain words
Most readers are biologists and do not want statistics jargon. The text says what was
found; how it was tested goes in Methods, figure legends, tables and the workbook. The
Summary of Findings, Key Points, Plain Language Summary and Conclusions carry no
statistics terms at all (the report gate checks this). In Results, at most one statistic
per finding, in brackets after it.

| Instead of this in the text | Write | The technical form goes in |
|---|---|---|
| log2FC = 1.2; logFC | "2.3 fold higher" | Volcano axis, tables, workbook |
| q < 0.05, FDR, BH adjusted P | "significant" (the threshold is stated once in Methods) | Methods, legends, workbook |
| P = 0.003 | Leave it out of the sentence | Tables, legends, workbook |
| limma, moderated t test, ANOVA, Tukey, Kruskal Wallis, mixed model | "We compared X with Y" | Methods |
| Nominal (P < 0.05 before adjustment) | "a weaker trend that did not pass the threshold" (Results only) | Tables, workbook |
| Imputation, imputed | "empty values were filled in for this analysis only" (Methods), or leave out | Methods |
| PCA, t-SNE | "a map of overall similarity between samples" | Figure legend names the method |
| AUC = 0.85 | "ranked a case above a control 85% of the time" | Table, legend |
| Random forest, elastic net, nested cross validation, balanced accuracy, permutation | "a computer classifier assigned 41 of 48 samples to the right group when tested on samples it had not seen, well above chance" | Methods, legend, workbook |
| CV of pooled QC | "repeat measurements of the same pooled sample varied by 12%" | QC table |
| SD, CI | Leave out of sentences; give a range in words if needed ("between 0.7 and 0.9") | Tables, legends |
| ORA, fold enrichment, hypergeometric P | "over-represented: seen 3 times more often than expected" | Methods, enrichment table |
| SAINT probability, BFDR | "high confidence" | Methods, workbook |

A statistics term that is used in Methods or a legend still goes in Table 1 with its
plain meaning below.

## Approved short meanings (copy, adapt to context, keep the meaning)

### Mass spectrometry and acquisition
- LC-MS/MS: liquid chromatography followed by tandem mass spectrometry; peptides or
  metabolites are separated over time, then weighed and fragmented in the instrument.
- MS1 / MS2: the survey scan that measures intact peptide or metabolite ions / the scan
  of their fragments, used for identification (and for quantification in DIA and MRM).
- Precursor: a peptide or metabolite ion selected for fragmentation (a peptide in one
  charge state).
- DDA (data dependent acquisition): the instrument picks the most intense precursors in
  each survey scan and fragments them one at a time; low abundance peptides are sampled
  irregularly, so empty values are common.
- DIA (data independent acquisition): the instrument fragments all precursors within
  successive mass windows, so every sample is measured the same way and empty values are
  fewer.
- DIA-PASEF / timsTOF: DIA with an added ion mobility separation (ions separated by size
  and shape) on the Bruker timsTOF instrument.
- Retention time: the time at which a compound leaves the chromatography column.

### Identification and quantification (proteomics)
- PSM (peptide spectrum match): one fragment spectrum matched to one peptide sequence.
- Spectral count: the number of PSMs for a protein; a simple count based measure of
  amount used mainly in DDA interaction experiments.
- Intensity / LFQ (label free quantification) / MaxLFQ: the summed signal of a protein's
  peptides, made comparable between samples by the software's algorithm; no isotope
  labels are used.
- Protein group: proteins that cannot be told apart by the peptides detected (for example
  closely related family members); reported as one row.
- Razor peptide: a peptide shared by several protein groups and assigned to the group
  with the most evidence.
- FDR (false discovery rate): the expected fraction of false results among those
  accepted; identifications were accepted at 1% FDR means about 1 in 100 is expected to
  be wrong.
- Decoy: reversed or shuffled sequences searched alongside real ones to estimate the FDR.
- Contaminant: a protein introduced during handling (for example human keratin from skin
  or trypsin used for digestion), removed or flagged before analysis.
- Depth: the number of proteins (or protein groups) detected in a sample.
- Empty value: no measurement was reported for a protein in a sample, usually because it
  was below detection or, in DDA, not selected for fragmentation. Not the same as zero.
- Imputation: filling empty values with estimated numbers so a calculation can run; say
  which method and where it was used.
- Normalization: adjusting each sample so that overall signal is comparable, removing
  differences in loading or instrument response.
- Pooled QC (quality control) sample: an equal mix of all samples injected repeatedly; its
  variation measures technical noise.

### Interaction proteomics
- Bait: the protein used to pull down partners, usually tagged or targeted by an
  antibody. Prey: a protein recovered with the bait.
- IP (immunoprecipitation): capture of the bait with an antibody on beads, carrying its
  partners with it. AP-MS (affinity purification mass spectrometry): capture of a tagged
  bait (FLAG, HA, Strep, GFP) followed by LC-MS/MS.
- BioID / TurboID (proximity labeling): the bait is fused to a biotin ligase that attaches
  biotin to nearby proteins in living cells; biotinylated proteins are captured with
  streptavidin. It reports neighbours, not only binding partners.
- Beads only, IgG and ligase only controls: pulldowns without the bait (or with an
  irrelevant antibody, or the ligase alone) that show which proteins stick to the
  materials regardless of the bait.
- Background subtraction / control subtraction: the signal of each protein in the
  controls is subtracted from its signal in each bait sample; what remains (the net
  value) is the part attributable to the bait. Proteins not seen in any control keep
  their full signal.
- SAINT / SAINTexpress (Significance Analysis of INTeractome): software that scores, from
  spectral counts in bait and control samples, the probability that each prey is a true
  bait associated protein. BFDR (Bayesian false discovery rate): the estimated FDR at a
  given SAINT score.
- SAINTexpress-spc and SAINTexpress-int: the same scoring run on spectral counts and on
  protein intensities. A prey "confident with both inputs" passes the BFDR threshold in
  both; this is the high confidence list.
- Reference proteome: the full set of protein sequences of an organism in UniProt,
  reviewed entries (Swiss-Prot) plus computer annotated entries (TrEMBL). Searching only
  the reviewed entries misses proteins in organisms where few entries are reviewed.
- Batch correction (ComBat for intensities, ComBat-seq for counts): a statistical
  adjustment that removes differences between sample batches processed at different
  times while keeping the difference between bait and control.
- CRAPome (contaminant repository for affinity purification): a public database of
  proteins found in control pulldowns across many laboratories.

### Statistics
- t-SNE (t-distributed stochastic neighbour embedding): a two dimensional map that
  places samples with similar protein profiles next to each other. It shows which
  samples are neighbours; the distance between separate clusters has no meaning.
- Random forest: a classifier built from many decision trees, each trained on a random
  part of the samples and proteins; its accuracy is always measured on samples it was
  not trained on (cross validation).
- Confusion matrix: a table of the true group of each sample against the group the
  classifier assigned.
- log2FC (log2 fold change): the difference between groups on a log2 scale; 1 means 2
  fold higher, -1 means 2 fold lower, 0.585 means 1.5 fold. Always give the fold beside it.
- Moderated t test (limma): a t test that borrows information about variability across
  all proteins, which makes it more reliable with few samples.
- q value / adjusted P (Benjamini Hochberg, BH): the P value adjusted for the number of
  proteins or terms tested; q < 0.05 keeps the expected false discoveries under 5%.
- Significant: passes the stated q and fold change thresholds. Nominal: P < 0.05 before
  adjustment only; reported but not called significant.
- CV (coefficient of variation): standard deviation divided by the mean, as a
  percentage; a measure of spread relative to size.
- PCA (principal component analysis): a summary that places samples on axes that capture
  the largest differences in the whole data set; samples close together have similar
  profiles.
- Permutation: repeating an analysis after shuffling group labels to see how often
  results as strong arise by chance.
- AUC (area under the ROC curve): the chance that a randomly chosen case has a higher
  value than a randomly chosen control; 0.5 is no separation, 1 is perfect.

### Bioinformatics
- ORA (over-representation analysis): tests whether proteins of a pathway or term appear
  in a list more often than expected by chance, given all proteins that could have been
  detected (the background).
- Background (universe): the set of proteins that could have made the list in this
  experiment.
- GSEA / ranked enrichment: tests whether proteins of a set sit towards the top or bottom
  of the full ranking of all tested proteins, without a cut off.
- Gene set / term: a named group of genes or proteins sharing a function, location or
  pathway.
- GO (Gene Ontology): a curated vocabulary of terms in three branches: biological process
  (BP, what the protein takes part in), cellular component (CC, where it is), molecular
  function (MF, what it does).
- Reactome: a curated database of human biological pathways and reactions. KEGG: a
  pathway database of metabolism and signalling. Hallmark: 50 MSigDB gene sets each
  summarizing a well defined biological state or process.
- Fold enrichment: the fraction of the list in a term divided by the fraction of the
  background in that term; 3 means three times more often than expected.
- Gene symbol / UniProt accession: the official short gene name (for example ALB) / the
  database identifier of the protein sequence (for example P02768).

### Targeted metabolomics
- MRM (multiple reaction monitoring): the instrument measures preselected precursor to
  fragment pairs (transitions) for each compound, which is selective and quantitative.
- Transition: one precursor ion and one of its fragments monitored together.
- Internal standard (stable isotope labelled): the same compound made with heavy atoms,
  added in a known amount to every sample to correct for losses and signal changes.
- Calibration curve: standards of known concentration used to convert signal into
  concentration.
- LLOQ / ULOQ (lower / upper limit of quantification): the lowest / highest concentration
  measured with acceptable accuracy and precision.
- Matrix effect: suppression or enhancement of signal by other components of the sample.
- Derivatization: a chemical reaction applied before analysis to make compounds easier to
  separate or detect.
- Peak area ratio: the compound's signal divided by its internal standard's signal.
