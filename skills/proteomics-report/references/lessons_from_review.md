# Lessons for core facility proteomics reports

Each rule describes an error that is easy to make in a client report. Prevent them by design, not by catching them at the end.

## Identifiers
1. **Never strip "-number" from gene symbols.** A line such as `sub("-[0-9]+$", "", x)`,
   meant for UniProt isoform suffixes (P02768-2), also turns IGHV3-74 into "IGHV3" and
   H1-2 into "H1". Many protein groups then share one label, `make.unique()` renames them
   IGHV3.1, IGHV3.2 ..., and a report can end up naming the wrong protein (a label "H1.4"
   that is really H1-2, while the real H1-4 carries another label). Rule: keep the
   original symbol; strip isoform suffixes only from accessions; label duplicated symbols
   with their accession, e.g. "SPP1 (P10451)"; never use make.unique() suffixes as names.
2. Multi-gene groups ("A;B;C"): show the first symbol plus "+n" (e.g. "IGHV3-30 +1") and
   keep the full group string and accessions in every table.
3. Remove or flag contaminants (keratins, cRAP, CON__ entries) explicitly and say how many.
4. Check sample IDs for typos and use the metadata rows, not ID parsing, as the source of
   truth when they disagree; report the disagreement.

## Subjects and cohort
5. **Harmonize subject identity before counting.** Samples with a batch suffix on the
   subject prefix can be extra draws of subjects already counted, which inflates the
   number of subjects per group. Batch suffixed prefixes are a warning sign; confirm with
   the user.
6. Reconcile the proteomic cohort with any clinical Table 1. A clinical table and a
   proteomic set of different sizes need an explanation. Always give a sample accounting
   table: received, excluded (with reason), analysed, per group and timepoint.

## Statistics
7. **Model by the level at which a variable varies.** For a subject level variable
   (diagnosis, outcome, genotype) with several samples per subject, limma with
   duplicateCorrelation and one consensus correlation is anticonservative: label
   permutations can produce "hits" far more often than the nominal rate. Use one
   value per subject (subject means after removing draw effects), a mixed model, or
   calibrate with permutation of subject labels. duplicateCorrelation is appropriate for
   within subject contrasts (time).
8. **Depth is a covariate candidate.** Protein groups per sample can drive the first
   principal component and can be a subject trait. Always report depth by group, test its
   association with the outcome, and show results with depth adjustment as sensitivity.
9. **One feature rule, stated once, used everywhere.** A report that says "pre-specified
   completeness threshold" in one section, "no completeness filter" in another, and
   quotes three different numbers of tested proteins cannot be checked. Decide the rule
   (for example at least 70% valid in at least one group), compute one tested set, and
   quote that number everywhere.
10. Missingness is informative. Test on measured values, and add a detection (presence or
   absence) analysis for proteins outside the tested set. Impute only as the facility
   profile allows (default: large DIA data sets only, and then only for PCA, clustering
   and machine learning), and say so in each figure legend.
11. When pooled QC injections exist, compute technical CVs and show them. Effects smaller
   than technical noise are not findings.
12. Batch nested in subjects or enrolment period is a between subject factor; merge tiny
   batches or justify them, and never accept "partial NA coefficients" silently.
13. Classifiers: subject grouped cross validation only, report AUC or balanced accuracy,
   never plain accuracy under class imbalance (an accuracy of 0.85 with an 80% majority
   class is meaningless), and permute at the subject level.
14. Pre-specify the primary analysis. When the primary comparison is null, further
   analyses are exploratory and must be labelled so, with the full list of analyses tried
   disclosed in Methods.
15. Plasma and serum quality panels (erythrocyte, platelet, coagulation) are computed on a
   sparse matrix: state how many panel members were measured per sample.

## Reporting
16. Text written by an LLM API at pipeline run time is not reproducible and its numbers
   are unverified. Write the text in the session from computed objects with inline
   values, and audit every number (build each expected phrase from recomputed values and
   require an exact match).
17. Summary and Highlights must state findings, not methods ("Repeated measures design
   modelled with ..." is not a finding), and only positives. Caveats live in Standing
   Limitations.
18. Volcano plots must not call nominal p < 0.05 points "Significant".
19. Do not quote a protein in Results as a candidate biomarker while a known confounder
   (a comorbidity, organ function, depth) is unadjusted: put the confounder in the model
   or in Standing Limitations.
20. Keep the client report focused (about 20 to 35 pages): 6 to 10 main figures with
   legends beside them, everything else in the supplementary workbook and a supplementary
   figure PDF. A report several times that length hides the result.
21. R's pdf device writes hyphens as Unicode minus signs; render through LaTeX (the
   report shell) so text uses real hyphens and no dashes appear.

## Pulldown and proximity labeling reports
Rules are in `interaction_proteomics.md` section 8.
22. A search against reviewed (Swiss-Prot) entries only can miss most of the proteome of
   an organism with few reviewed entries; searching the full reference proteome can
   double the identifications. Check the database size before analysing any pulldown.
23. An extensive QC and batch analysis is out of proportion for a single bait pilot to
   which controls or baits will be added. Keep it short.
24. Score with spectral counts and with intensities, and tell the reader how to combine
   the two; do not leave two lists side by side without guidance.
25. Filling missing values by a rule tuned to one data set before SAINTexpress-int does
   not carry over to other projects. Missing values are handled inside the scoring
   program, disclosed, and a modified program is "under validation" until benchmarked.
26. Batch correction changes SAINT scores and can add many low count preys. Report
   results with and without it, and name low count preys lower confidence.
27. "Undigested samples were analysed" is wrong: undigested proteins on beads were
   received, digested, and the peptides analysed.
