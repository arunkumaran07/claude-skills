# Report format (proteomics)

The first page is identical to the lab's metabolomics reports. Build it with
`assets/report_shell.R` (`render_report()`), never by hand.

## Page 1: cover (no running header)
Centred block:
- `<Lab name> Report` (large, bold; the name comes from the lab profile)
- Report title (huge, bold), e.g. "Plasma Proteome of Treated and Untreated Mice"
- PI line, bold: "Dr. <PI>" or "Dr. A and Dr. B"
- One or two line subtitle: method and samples, e.g. "DIA LC-MS/MS of depleted plasma:
  proteomes of ..."
- Thin horizontal rule

**Contributions**: the wording of `lab_profile.md`, in every report (do not reword
it): "The principal investigator of this project is Dr. X." followed by the profile's
three sentences (sample preparation and MS analysis; data analysis and report
preparation; supervision). Only the sentence on sample preparation and MS analysis may
change, and only when the method document or a method form's acknowledgment row names
other people or another site (`method_document.md` rule 3). The analyst sentence and the
supervision sentence are always present, word for word.

**Summary of Findings**: one paragraph, positive findings only, numbers inline: what was
measured and how, samples and subjects per group, protein groups detected and tested,
depth, the strongest results (number of proteins that differed significantly, top proteins
with fold changes in words such as "3 fold higher", time course, enrichment), and a closing sentence naming the additional analyses.

Interaction experiments (IP, AP-MS, BioID, TurboID): the Summary names the baits, the
controls, the number of high confidence interactors per bait (confident with both SAINT
inputs; Tier 1 plus Tier 2 on the limma route) and the candidates confident with one
input, the top interactors ordered by abundance in the bait samples, and the top enriched
pathways or terms. No P, q, FDR or test names on the cover (`plain_language_guide.md`). Highlight order: `interaction_proteomics.md` section 8e. Use the interaction footer from `interaction_proteomics.md` section 7.

Bottom, after `\vfill`, a rule and three bold centred lines:
- `Materials & Analytes: <n> <matrix> samples | <n> <subjects> | <n> protein groups (<n> tested)`
- `Dataset: <matrix file name without extension> | Generated: <YYYY-MM-DD HH:MM>`
- `Report: <pages> pages | <figures> figures | <tables> tables` (automatic in the shell)

## Page 2: contents, list of figures, list of tables (automatic in the shell)

## Page 3: Key Points and Plain Language Summary
The body starts with two unnumbered sections, before Study Overview:
`\section*{Key Points}` (three one line findings with numbers) and
`\section*{Plain Language Summary}` (one paragraph, 90 to 130 words, for readers outside
the field). Rules in `writing_style.md` section 1. Positives only.

## Body
1. Study Overview: design, samples and subjects table (sample accounting: received,
   excluded with reason, analysed, per group and timepoint), what was compared.
2. Materials and Methods: sample preparation, LC-MS/MS, from the method document (typos
   fixed, past tense); Data processing (search engine, version, FASTA, q value cut offs,
   normalization setting, contaminant handling, identifier handling); Statistical analysis
   (feature rule, models matched to the level of each variable, multiple testing,
   enrichment, software versions).
3. Results: QC and depth; global structure (PCA, variance partition); primary contrast;
   secondary contrasts; time course if longitudinal; enrichment; exploratory analyses
   labelled as such. Each subsection: figure, table of top proteins, numbers inline.
   Interaction experiments instead: QC (depth, replicate agreement, bait recovery,
   background checks, batch table and batch correction when batches are balanced);
   SAINTexpress scoring with spectral counts and with intensities (Table 1: confident
   with both, intensities only, spectral counts only; with and without batch
   correction); control subtraction per bait (tiers, top interactor table); "How to use
   these results"; comparison across baits; ORA and pathway enrichment of interactors.
   A single bait pilot keeps to these and nothing more.
4. Conclusions (positives only)
5. Standing Limitations (every caveat: power, confounders not adjusted, depth, serum
   pre-analytics, missing settings, exploratory analyses)
6. References
Appendix A: sample QC table (depth, missingness, flags per sample).
Supplementary workbook: README sheet defining every column, then one sheet per result
table, with full protein group strings and accessions.

## Writing conventions (house rules)
- Write in the publication style: `writing_style.md` (first person
  plural, active voice, purpose first sentences, finding style Results headings, counts
  with denominators and percentages, a callout after every result, panel lettered legends).
- Positives only in Summary of Findings, Highlights and Conclusions; negatives and caveats
  only in Standing Limitations.
- No dashes in paragraphs; ranges as "x to y"; hyphenation off (the shell does this).
- Group codes exactly as supplied unless told what they mean.
- Between group differences: "higher in X than in Y", not "increased", unless longitudinal.
- A protein is "significant" only at BH FDR < 0.05 (and the fold change rule); nominal
  results are called nominal.
- Protein names: gene symbol as in the source (IGHV3-74, H1-2), never make.unique suffixes.
- One number per concept everywhere (samples, subjects, detected, tested).
- "-ize" spelling; matrix named consistently (plasma or serum, as collected).
- No separate Methods document; the R script is the method record. No change logs in
  script comments.
- Times font, 11 pt, 2.2 cm margins, "<Lab name>" header left, short title right,
  "Page x of N" footer (all in the shell).
- Numbers: log2FC two decimals, p and q as "< 0.001" or three decimals, percentages one
  decimal.
- References: verified in PubMed in this session; format Authors. Title. Journal.
  Year;Vol(Issue):pages. PMID. doi. Heading "References".
