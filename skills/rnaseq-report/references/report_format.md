# Report format (RNA-seq)

The first page is the same in every report of the lab. Build it with
`assets/report_shell.R` (`render_report()`), never by hand.

## Page 1: cover (no running header)
Centred block:
- `<Lab name> Report` (large, bold; the name comes from the lab profile)
- Report title (huge, bold), e.g. "Transcriptional Response of Airway Smooth Muscle Cells to Dexamethasone"
- PI line, bold: "Dr. <PI>" or "Dr. A and Dr. B"
- One or two line subtitle: method and samples, e.g. "Bulk RNA sequencing of
  poly(A) selected libraries from ..."
- Thin horizontal rule

**Contributions**: "The principal investigator of this project is Dr. X." followed by three sentences: where the
RNA was prepared and sequenced ("RNA preparation and sequencing were performed ...", from the project's documents,
`method_document.md` rule 3), then the analysis sentence and the supervision sentence of `lab_profile.md`, both
always present, word for word.

**Summary of Findings**: one paragraph, positive findings only, numbers inline: what was
measured and how, samples and subjects per group, genes detected and tested,
the strongest results (number of genes higher and lower, top genes
with fold changes in words such as "3 fold higher", time course, enrichment), and a closing sentence naming the additional analyses.

No P, q, FDR, log2 or test names on the cover (`plain_language_guide.md`).

Bottom, after `\vfill`, a rule and three bold centred lines:
- `Materials & Analytes: <n> RNA samples | <n> <subjects> | <n> genes detected (<n> tested)`
- `Dataset: <matrix file name without extension> | Generated: <YYYY-MM-DD HH:MM>`
- `Report: <pages> pages | <figures> figures | <tables> tables` (automatic in the shell)

## Page 2: contents, list of figures, list of tables (automatic in the shell)

## Page 3: Key Points and Plain Language Summary
The body starts with two unnumbered sections, before Study Overview:
`\section*{Key Points}` (three one line findings with numbers) and
`\section*{Plain Language Summary}` (one paragraph, 90 to 130 words, for readers outside
the field). Rules in `writing_style.md` section 1. Positives only.

## Body
1. Study Overview: aim, design, samples and subjects table (sample accounting: received,
   excluded with reason, analysed, per group and timepoint), what was compared.
2. Materials and Methods: RNA extraction and library preparation, Sequencing (instrument, read
   length, depth), Read processing and quantification (tools, versions, genome build, annotation,
   strandedness), Statistical analysis (design formula in words, thresholds, multiple testing,
   enrichment and its background, software versions), Zero and low counts.
3. Results: samples and sequencing depth; overall similarity of samples; primary comparison;
   secondary comparisons; headline genes; pathways; exploratory analyses labelled as such.
   Each subsection: figure, table of top genes, numbers inline.
4. Conclusions (positives only)
5. Standing Limitations (every caveat: power, confounders not adjusted, library type, RNA
   quality, bulk averages, transcripts are not protein, missing settings, exploratory analyses)
6. References
Appendix A: sample QC table (reads, genes detected, mitochondrial share, flags per sample).
Supplementary workbook: README sheet defining every column, then one sheet per result
table, with gene ids. All tested genes are listed, not only the significant ones.

## Writing conventions (house rules)
- Write in the publication style: `writing_style.md` (first person
  plural, active voice, purpose first sentences, finding style Results headings, counts
  with denominators and percentages, a callout after every result, panel lettered legends).
- Positives only in Summary of Findings, Highlights and Conclusions; negatives and caveats
  only in Standing Limitations.
- No dashes in paragraphs; ranges as "x to y"; hyphenation off (the shell does this).
- Group codes exactly as supplied unless told what they mean.
- Between group differences: "higher in X than in Y", not "increased", unless longitudinal.
- A gene is "significant" only at BH FDR < 0.05 (and the fold change rule); nominal
  results are called nominal.
- Gene names: symbol as in the annotation (HLA-A, H1-2), italic in text and figures, never make.unique
  suffixes. Human symbols in capitals (*DUSP1*), mouse with one capital (*Dusp1*).
- One number per concept everywhere (samples, subjects, detected, tested).
- "-ize" spelling; tissue or cell line named the same way throughout.
- No separate Methods document; the R script is the method record. No change logs in
  script comments.
- Times font, 11 pt, 2.2 cm margins, "<Lab name>" header left, short title right,
  "Page x of N" footer (all in the shell).
- Numbers: log2FC two decimals, p and q as "< 0.001" or three decimals, percentages one
  decimal.
- References: verified in PubMed in this session; format Authors. Title. Journal.
  Year;Vol(Issue):pages. PMID. doi. Heading "References".
