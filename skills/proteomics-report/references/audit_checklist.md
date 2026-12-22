# Audit before handover (proteomics)

## Identifiers and cohort
- [ ] `inspect_proteomics_matrix.py` warnings all resolved and explained in Methods.
- [ ] Label integrity: no make.unique artefacts in text, figures or tables:
      `pdftotext -layout report.pdf - | grep -oE '\b[A-Z][A-Z0-9]+\.[0-9]+\b' | sort | uniq -c`
      returns only legitimate names (protein names like "H1.4" must match their gene, e.g.
      H1.4 = H1-4). Every label in the top protein tables maps to its source group string.
- [ ] Subjects counted after harmonization; numbers per group match the sample accounting
      table, the cover footer and every sentence.

## Numbers (independent Python recomputation from the raw matrix)
- [ ] Samples, subjects per group, samples per group by timepoint.
- [ ] Protein groups detected, tested set size under the stated rule, missingness %, depth
      median and range.
- [ ] Top 10 proteins of each primary contrast: recompute the group difference of log2
      means (or subject means) with statsmodels or scipy; sign and magnitude agree with the
      reported log2FC; BH q recomputed from the reported p values agrees.
- [ ] p value histogram inspected for each primary contrast.
- [ ] No p value printed as 0.

## Group studies with a normal group, embeddings and classifiers (when applicable)
- [ ] Every group is compared with the normal group; the primary comparison is the one
      the user or the PI named, or the named group against normal.
- [ ] t-SNE: input, perplexity, initialisation and seed stated; coloured by group and by
      batch; legend says distances between clusters are not measurements.
- [ ] Classifier: nested participant grouped cross validation, permutation null, class
      sizes, confusion matrix; any class confounded with batch is named as such next to
      its performance; balanced accuracy recomputed in Python from the saved fold
      predictions.

## DDA and interaction experiments (when applicable)
- [ ] Acquisition mode (DDA or DIA), match between runs setting and the quantity used
      (intensity or spectral count) stated in Methods and consistent with the export.
- [ ] Every bait sample mapped to its matched control; technical replicates averaged, not
      counted as n; the mapping table is in the report.
- [ ] Independent Python recomputation for each bait: feature rule count, Tier 1 (bait
      only) list from the raw matrix, and log2FC of the top 10 enriched proteins.
- [ ] The bait protein ranks among the most enriched in its own pulldown; endogenous
      biotin carboxylases (PC, PCCA, MCCC1, ACACA, ACACB) are not called interactors in
      streptavidin pulldowns.
- [ ] No imputed values anywhere in DDA, KO or BioID analyses (Methods says so).
- [ ] Control subtraction recomputed in Python for the top 10 proteins of each bait
      (net value per replicate = bait value minus highest matched control value; 0
      background when absent from controls) and matches the workbook.
- [ ] Wording: "co-purified" for AP-MS and IP, "proximal" for BioID and TurboID; no
      "direct interactor" claims; samples described as proteins bound to beads that were
      digested before LC-MS/MS.
- [ ] Search database: name, date, number of sequences and isoform use are in Methods,
      and the number of sequences was compared with the organism's UniProt reference
      proteome (reviewed entries only is a FAIL where they cover few of the genes).
- [ ] Pulldown quantities follow the conventions of `interaction_proteomics.md` section 2: intensities only where the
      protein was identified by MS/MS in that sample; within condition median
      normalization (never bait and control together); spectral counts from
      `pd_psm_counts.py --proteins` (shared PSMs counted for each master protein, 0 where
      not identified); the median log2 bait over control ratio of all proteins reported.
- [ ] SAINTexpress options (-L, -R), the program build, and the numbers of preys
      submitted and scored per input are in Methods; the log2 ratio of the submitted
      intensities is given beside the SAINTexpress-int fold change; no ratio is shown
      for a prey without a control intensity.
- [ ] SAINTexpress: class counts (both inputs, intensities only, spectral counts only)
      recomputed in Python from the SAINT output files at the stated BFDR and equal to
      the text, Table 1 and the workbook; threshold stated; scored set = the
      proteins that passed the identification filters (the feature rule applies to the
      control subtraction and tiers only).
- [ ] Batches: batch against condition table shown; correction applied only when
      balanced; counts with and without correction reported for each input; preys
      confident only after correction flagged; spectral count preys with fewer than 5
      uncorrected spectra per bait replicate named lower confidence.
- [ ] Any modified SAINTexpress-int is named, each change described, listed as under
      validation in Standing Limitations, with the unmodified count beside it. No values
      filled by rule before scoring.
- [ ] "How to use these results" paragraph present; `SAINT_files` folder delivered and
      mentioned with ProHits-viz; a single bait pilot report holds no extended
      exploratory analyses.

## Enrichment
- [ ] Background stated (size and definition) in Methods and each enrichment legend, and
      it is the detected or assessed set, never the genome.
- [ ] Identifier mapping counts reported; up and down lists analysed separately.
- [ ] Recompute 3 top terms independently (scipy hypergeometric with the same list,
      background and term sizes) and match P to rounding.
- [ ] Database and package versions in Methods.

## Text (pdftotext -layout, sentence by sentence)
- [ ] Every number equals its table or object value (build the expected phrase from
      recomputed values and grep it, in a text audit script).
- [ ] No contradictions between sections (feature rule, tested number, normalization).
- [ ] Subject-level conclusions rest on subject-level inference.
- [ ] Exploratory analyses labelled exploratory; primary analysis named.
- [ ] Methods match the method document; search settings stated or listed as open items.
- [ ] Contributions: PI sentence, then the lab profile wording; the analyst sentence
      and the supervision sentence are present word for word.
- [ ] Key Points (three bullets) and Plain Language Summary (90 to 130 words, no P or q
      values, no undefined abbreviation) open the body; text follows `writing_style.md`
      (finding style Results headings, a callout after every result).
- [ ] `EXPERT_REVIEW_plan.md` and `EXPERT_REVIEW_report.md` are in the output folder, every
      MUST item is applied or declined with a reason, and open items are listed in
      ASSUMPTIONS_AND_OPEN_QUESTIONS.md.
- [ ] Citations support their sentences (PubMed abstract checked).
- [ ] Conventions: positives only in Summary and Conclusions, caveats only in Standing
      Limitations, no dashes, no line end hyphens, consistent terms.

## Figures and layout
- [ ] Every page rendered to PNG and looked at; labels readable at print size (no
      unreadable rows of hundreds of sample labels), legends complete, "significant" only for FDR hits.
- [ ] Figure numbers match the text; legends say whether imputed values were used.

## Gate
- [ ] `report_numbers.json` (R script) and `audit_numbers.json` (independent Python) hold
      the same keys; `scripts/report_gate.py` exits 0 and `gate_result.json` is in
      Report_output.

## Script
- [ ] Runs end to end from a clean output folder; ASCII only; client path default.

## Plain language (see plain_language_guide.md)
- [ ] No sentence explains basic biology (protein, peptide, gene, enzyme, antibody, cell).
- [ ] Every proteomics, statistics and bioinformatics term is explained at first use in
      the body and listed in Table 1 with the meaning from the guide.
- [ ] Every log2FC in the text has its fold equivalent beside it at first mention.
