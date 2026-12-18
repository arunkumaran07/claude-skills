---
name: proteomics-report
description: Build a report or start an analysis from a proteomics project folder (DIA or DDA; Spectronaut, DIA-NN, FragPipe, MaxQuant or Proteome Discoverer matrices, annotated xlsx, method docx), including IP, AP-MS, BioID and TurboID interaction experiments (SAINTexpress on spectral counts and intensities, beads only or control subtraction, small study and batch rules), ORA and pathway enrichment, with independent expert review and a numeric audit. Use when the user points to a proteomics folder and asks for analysis, figures, an R script and a report, or to review or audit one.
---

# Proteomics project report

Turn a proteomics project folder into, saved back in that folder:
1. One R script that reads the raw files and regenerates everything
2. Figures (PNG 300 dpi + vector PDF)
3. A PDF report whose first page is identical in every lab report (see
   `references/report_format.md`), plus a supplementary tables workbook with a README sheet

then audit everything before handover. Read `references/lab_profile.md` first: it
names the lab, the analyst, the supervisor who reviews reports, the Contributions
wording, the folders and the house rules. If it has not been filled in, ask the user for
the missing fields once (unattended: list them as open items); never invent them. Reports
go to the analyst, then the lab director, then the PI; the agent never sends a
report to a client. Targeted metabolomics folders use the metabolomics-report skill
instead.

Read `references/lessons_from_review.md` before designing anything: it lists errors
that are common in lab proteomics reports. Every one of them must be
prevented by design, not caught at the end. Also read `references/plain_language_guide.md`
(who the readers are and the approved meanings of technical terms) before writing any
text, and `references/enrichment_analysis.md` before any enrichment. For IP, AP-MS, BioID
or TurboID experiments read `references/interaction_proteomics.md` first; it replaces the
group comparison design. Read `references/writing_style.md` before writing report text
(a publication style for Results plus a plain language summary) and
`references/expert_review.md` before step 2a (an independent proteomics expert reviews
the analysis plan and the draft report, and the report is revised from that review).

## Workflow (track as tasks)

### 1. Inventory
- List the project folder recursively and read the quantification matrix, sample
  annotation, clinical/metadata files and method document (in the Claude apps with a
  linked computer: `device_list_dir`, then `device_stage_files`; on a local machine read
  the folder directly). Never edit originals.
- Run `scripts/inspect_proteomics_matrix.py <matrix>` on every matrix. Read all of it. It
  reports format, scale, missingness, depth per sample, metadata rows, sample ID tokens,
  duplicated symbols, symbols a naive isoform strip would merge, contaminants, and subject
  prefixes that look like batch variants (S03 vs S03b). For DDA exports it lists the
  quantity families (LFQ intensity, Intensity, MS/MS count, Spectral Count, Abundance,
  # PSMs) and analyses one; rerun with `--quant "<family>"` for the counts when the
  interaction module needs them. It guesses DDA or DIA and flags bait like and control
  like sample names (IP, BioID, beads only, IgG, empty vector). Resolve every WARNING.
- Proteome Discoverer 3.x folders hold one study exported as many `<study>_*.txt` files.
  The quantification matrix is `*_Proteins.txt` (master protein rows only; the inspector
  filters them); `*_ProteinGroups.txt` has detection flags but no abundances;
  `*_StudyInformation.txt` or `*_InputFiles.txt` map F-numbers to raw files and samples
  (the inspector reads them automatically); `*_Methods.txt` and `*_SearchParameters.txt`
  give the search and quantification settings for Methods; `*_PSMs.txt` gives per sample
  spectral counts through `scripts/pd_psm_counts.py --proteins <Proteins.txt>` (shared
  PSMs counted for each master protein, counts kept only where the protein was
  identified in that sample; run it on the machine that holds the
  file, which can be hundreds of MB). `*_PeptideGroups.txt` is used only if a
  peptide level check is needed. The `.pdResult` file (a large binary database) and the
  workflow `.xml` files are never staged or read; `*_MSMSSpectrumInfo.txt` is not needed.
- Decide two things and write them down: acquisition mode (DDA or DIA, from the method
  document; `analysis_decision_guide.md` section 1a) and experiment type (whole proteome
  group comparison, or interaction experiment with baits and controls; section 1b).
- Method document: a .docx in the project folder, or (if none) a file from the method
  library named in the lab profile, found by investigator name and date. Lab
  method forms are often two column Word tables: run `scripts/parse_mm_form.py` and
  follow `references/method_document.md` (convert rows to paragraphs, PI from the PI row,
  Contributions in the lab profile wording, never copy an options list or a default
  row that the data contradict).
- Dump method and metadata documents (pandoc / python-docx). Record: species, matrix
  (plasma vs serum: use the tube actually used, consistently), sample prep, LC gradient,
  instrument and acquisition (DIA-PASEF windows etc.), search engine and its version,
  FASTA, q value cut offs, match between runs (DDA), and the normalization setting. If
  the normalization setting is not stated, it goes on the list of questions: a global
  shift cannot be interpreted without it.
- If the lab profile lists earlier pipelines or scripts, reuse ideas and code from
  them only after checking `references/lessons_from_review.md` (the gene symbol merging
  bug described there is common in older scripts).

### 2. Design, then one round of questions
Map the study onto `references/analysis_decision_guide.md`. Decide for every variable
whether it varies within subject (timepoint, treatment day, region) or only between
subjects (diagnosis, disease status, genotype, sex): that decides the model.
Normal group rule (lab profile): whenever a normal or control group exists (healthy
tissue, wild type, untreated), compare every other group with it; the project's
named group against normal is the primary comparison unless told otherwise
(`analysis_decision_guide.md` section 5).
Ask with AskUserQuestion, once, only what changes the analysis: group meanings (offer
"keep codes as is"), subject identity across batches or matrices, primary comparison,
normalization setting if missing, clinical covariates that must be adjusted for.
Also ask, when the files do not say: the aim of the study in the PI's words (for example
biomarkers that separate two groups) and why each sample preparation method was used.
For interaction experiments ask instead: which samples are baits and which are controls,
which control matches which bait, the bait gene, the labeling time and biotin use
(proximity labeling), whether replicates are biological or technical, expected partners
the PI wants checked, the confidence threshold if the PI has one, whether this is a
single bait pilot or part of a larger bait set, the batches the samples were processed
in, and which SAINTexpress build is to be used (the standard one, or a lab
modified build and where it is).
Never invent clinical meanings, covariates, settings, aims or method rationales.

### 2a. Analysis plan and expert review 1 (before any statistics)
Write `analysis_plan.md` (contents listed in `references/expert_review.md`): data type
(DDA or DIA), experiment type (total proteome or interaction), unit of analysis,
comparisons and models, empty value handling, enrichment, figure list, what the clinical
columns allow (survival association, progression, biomarker discrimination), and the
machine learning decision (considered only for more than 20 samples with clearly
annotated groups). Then run expert review 1 as that file describes: a fresh proteomics
expert agent that has not seen this conversation checks that the data type was handled
accordingly, that the comparisons and figures fit the aim, and whether clinical or
machine learning analyses and new figure types should be added. Apply its MUST items or
decline them with evidence, and save `EXPERT_REVIEW_plan.md`. A STOP verdict is handled
like a failed sanity check: memo to the user, no full report.

### 3. Environment
```bash
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  r-base-core r-cran-ggplot2 r-cran-readxl r-cran-dplyr r-cran-tidyr r-cran-patchwork \
  r-cran-rmarkdown r-cran-knitr r-cran-ggrepel r-cran-kableextra r-cran-openxlsx \
  r-cran-scales r-cran-matrixstats r-cran-lme4 r-bioc-limma r-cran-rtsne \
  r-cran-ranger r-cran-glmnet r-cran-proc texlive-latex-extra texlive-plain-generic
pip install -q --break-system-packages statsmodels scipy openpyxl python-docx pandas
```
Enrichment (ORA and pathway enrichment) needs clusterProfiler, ReactomePA, the organism
package (org.Hs.eg.db, org.Mm.eg.db or org.Rn.eg.db) and msigdbr; ranked tests use limma
camera or fgsea. Install with apt where available, otherwise BiocManager or
install.packages, and confirm each loads before writing the analysis. Interaction
experiments scored with SAINTexpress need its binary (also bundled with FragPipe); if it
cannot be obtained, use the limma route in `interaction_proteomics.md` and say so.
Batch correction of balanced pulldown batches uses ComBat and ComBat_seq from the
Bioconductor package sva.

### 4. R script
Structure: configuration block (client Windows path default, env var override) →
ingest with identifier integrity (one quantity family, named) → sample accounting table
(for interaction experiments: the bait to control mapping table) → QC → filtering rule →
models (or background subtraction and tiers per bait) → enrichment (ORA and pathway
enrichment, background stated) → figures → supplementary workbook → report via
`assets/report_shell.R` (`render_report()`; the body is an R Markdown raw
string with every number inline). Keep the script ASCII only; micro as `\textmu{}`.
Show the R script to the user (in the Claude apps: SendUserFile, display "render").

The script also writes `Report_output/report_numbers.json` with every headline number the
text uses (samples, subjects, n per group, protein groups detected and tested, hits per
contrast, and for interaction experiments preys per tier and per SAINT class), as `{"numbers": {<key>: <value>}, "in_text": [<keys printed in the
report>]}`. The same objects feed the inline text, so the file and the report cannot
disagree. The audit in step 7 recomputes these keys independently and
`scripts/report_gate.py` compares them.

All text is written in the session from computed objects. Do not call an LLM API from
the client pipeline to write Results or Conclusions at run time: the text would change
on every run and its numbers would be unverifiable.

### 5. Figures (main report: 6 to 10; the rest go to supplementary)
Default set, adapted to the design: sample accounting/cohort; QC (depth per sample
sorted, missingness, intensity distribution summarized as median and IQR per sample, not
hundreds of boxplots; CV of pooled QC injections when present); PCA coloured by group and
by depth/batch; variance partition when there are repeated measures; volcano per primary
contrast (colour only BH significant points as significant; nominal points separately
labelled "nominal"); p value histograms; heatmap of significant proteins; time course
plots for longitudinal designs; enrichment dot plot. Group studies with more than 20
samples always carry the standard set of `analysis_decision_guide.md` section 8b
(heatmap, a volcano per comparison against the normal group, PCA and t-SNE coloured by
group and by batch) and, when the groups are disease subtypes, the random forest
classification of section 8 with its confusion matrix and top protein plots.
Interaction experiments use the
figure set in `interaction_proteomics.md` section 5 instead. Use the dataviz skill if
available. Look at every figure image.

### 6. Report
Follow `references/report_format.md` exactly (identical first page to the metabolomics
reports, contents page, section order, positives only in Summary and Conclusions, every
caveat in Standing Limitations, no dashes, hyphenation off). Write the text in the style
of `references/writing_style.md`: first person plural and active voice, purpose first
sentences, Results headings that state the finding, counts with denominators and
percentages, a figure or table callout after every result, panel lettered legends. The
body opens with `\section*{Key Points}` (three bullets) and
`\section*{Plain Language Summary}` (one paragraph for readers outside the field).

**Contributions (required wording).** After the PI sentence, print the three sentences of
the lab profile word for word: sample preparation and measurement; data analysis and
report preparation; supervision. Only the first may change, and only when the method
document names other people or another site for preparation or MS analysis
(`method_document.md` rule 3). The analyst sentence is in every report. One number per concept
(samples, subjects, proteins detected, proteins tested) is defined once in code and used
everywhere. References: only PubMed verified in this session, each supporting its exact
sentence.

**AI disclosure (required in every report).** On the cover, directly after the Summary of
Findings and before the `\vfill` footer block, add an unnumbered section
`\section*{Artificial Intelligence (AI) Disclosure}` containing exactly this text, with no
additions or rewording:

> AI was used in preparation of this document. AI may make mistakes.

`assets/report_shell.R` prints this section on the cover by itself, so do not add it a
second time. Add "AI" (artificial intelligence) to Table 1. The cover must still fit on one page: shorten the Summary, not
the disclosure. Apply the same text when re issuing an older report.

### 6a. Readability (required): write for scientists who are not specialists
Readers are scientists. They know what a protein, peptide, gene, enzyme, antibody and
cell are; never explain those. They do not know every term of mass spectrometry,
proteomics, statistics and bioinformatics, so every such term (DDA, DIA, PSM, spectral
count, LFQ, protein group, FDR, q value, imputation, bait, beads only control, SAINT,
BFDR, ORA, background, GO, Reactome, fold enrichment ...) is explained in a short phrase
at first use and listed in Table 1, using the meanings in
`references/plain_language_guide.md` so every report uses the same words. The
lab director reads every report this way; a report full of undefined terms is sent back.
Apply all of the following.

- **Aim first.** Open the Study Overview with the aim in the PI's terms, then why each
  sample preparation or method was used and what it does (one or two sentences each, with
  a PubMed verified reference), what was measured, the samples and batches, any known
  problem (batch effect, missing common pool) and how it was handled, and a short "How to
  read this report" paragraph.
- **Abbreviations.** Spell out every abbreviation where it first appears on the cover
  (title, subtitle, Summary) and again where it first appears in the body. Collect them
  with plain meanings in "Table 1: Abbreviations and technical terms" in the Study
  Overview, including the statistical terms (log2FC, P, q and FDR, significant versus
  nominal, SD, CV, AUC, imputation, permutation) and the study terms (batch, run, pool,
  depth), and, when used, the acquisition, interaction and enrichment terms (DDA, DIA,
  spectral count, bait, prey, IP, AP-MS, BioID, SAINT, BFDR, ORA, background, GO,
  Reactome). One abbreviation, one meaning: when two collide (PCA for perchloric acid and for
  principal component analysis), keep the abbreviation for the study term and always
  write the other in full, in text, figure axes and file names. Give the UniProt protein
  name beside the gene symbol of headline proteins at first mention, read from the FASTA
  header or UniProt, never from memory.
- **Why and what.** Every Results section starts with "**Why this was done.**" (one or two
  sentences tied to the study question) and ends with "**What it shows.**" (the takeaway
  in plain words, numbers still computed inline). In Methods, every analysis states its
  purpose in one clause before the technical description.
- **Statistics stay in the background.** Most readers are biologists: write what was
  found, not how it was tested. In the Summary of Findings, Key Points, Plain Language
  Summary and Conclusions, use no statistics terms at all (no P, q, FDR, log2, test or
  model names, imputation, AUC, PCA, t-SNE, cross validation); `scripts/report_gate.py`
  fails the report if one appears there. In Results, say the finding in words with fold
  changes as "2.3 fold higher" and "significant" meaning that it passed the threshold
  stated once in Methods; at most one statistic per finding, in brackets after it. Test
  names, P and q values, log2 values, model settings and cross validation details go in
  Methods, figure legends, tables and the workbook. Use the translations in
  `plain_language_guide.md` ("Statistics in plain words"). Explain a technical term that
  stays in the text in a few words where it is used ("precursor (a peptide
  in one charge state)"), not basic biology.
- **Interaction wording.** AP-MS and IP: "co-purified with" the bait; BioID and TurboID:
  "proximal to" the bait. Never "direct interactor". Explain in the Study Overview, in two
  sentences, what the controls capture and why proteins were subtracted against them.
  Samples are "undigested proteins bound to beads" that were digested with trypsin before
  LC-MS/MS; never "undigested samples were analysed".
- **Small pulldown studies (most BioID, TurboID and IP projects).** Follow
  `interaction_proteomics.md` section 8: check that the search database covers the organism's genes
  before anything else; keep a single bait pilot report short; score with SAINTexpress
  on spectral counts and on intensities and headline the preys confident with both;
  correct batches only when they are balanced, and always report the uncorrected result
  beside it; disclose any modified SAINTexpress-int as under validation; add the "How to
  use these results" paragraph and the SAINT files for ProHits-viz.
- **Empty values.** Methods always has a subsection "Empty (missing) values" that answers:
  what an empty cell means in this software's export, whether any zeros occur (count them
  in the script and assert), whether anything was imputed, how empty values enter each
  calculation, the rule a feature must pass to be tested, what was done with features
  measured too rarely, and the percentage of empty values among detected and among tested
  features. For DDA say that empty values also arise when a peptide was not selected
  for fragmentation, and whether match between runs was used. For interaction
  experiments say that nothing was imputed, that a protein absent from the controls had
  a background of 0 in the control subtraction, that bait only proteins form Tier 1, and
  how SAINTexpress-int treated missing control values (a setting of the scoring model,
  `interaction_proteomics.md` section 8d).
  Imputation is used only in large DIA data sets, never in small DDA, KO or BioID data.
- **Answer the aim directly.** Include the analysis that speaks to the stated goal and
  report it in the Summary. For biomarker studies: per feature discrimination (AUC) inside
  each batch that holds both groups, the number of features that discriminate in every
  such batch compared with label permutations, and a shortlist with a stated rule and
  tiers, with confounders already in a model (lesson 19). When asked to look at one batch
  or group on its own (heatmap of its most variable features), compare that variability
  with the technical variability of the pool injections, follow the features up where
  both groups exist, and check whether the same features are equally variable in controls
  or follow depth or injection order.
- **Method document.** Carry the preparation and acquisition details from the method
  document into Methods with units and suppliers. A method document can be a general
  template: when a sentence does not match the data (serum where the project says plasma,
  pooled preparations where the data hold separate runs), do not copy it and do not
  guess; state the mismatch and ask.
- **Format still applies.** Positives only in Summary and Conclusions, caveats in Standing
  Limitations, cover on one page. Plain language makes the Summary longer: after
  rendering, confirm the cover footer block is still on page 1 and shorten the Summary if
  it is not.

### 6b. Expert review 2 and revision (after the first complete build)
Run expert review 2 from `references/expert_review.md` section B on the draft PDF, R
script, workbook and figures: a fresh proteomics expert agent judges whether the plan was
followed, whether each figure is the right type and shows what the text claims, which
figure or analysis is missing for the aim, and whether the interpretation is supported.
Revise the script and report for every MUST item (or decline with evidence), rebuild, and
send it back once if the verdict was REVISE; at most two rounds. Save
`EXPERT_REVIEW_report.md` with the response to each item. Open items go to
ASSUMPTIONS_AND_OPEN_QUESTIONS.md and the final message. This review judges the science;
it does not replace the audit below or any separate report review step you run.

### 7. Audit (always, on the revised report)
Follow `references/audit_checklist.md`: independent Python recomputation of counts,
depth, missingness, filter result and a spot check of the top proteins; label integrity
scan; sentence by sentence text check; page rendering check. Readability check: list
every capitalised abbreviation in the PDF text and confirm each is spelled out at first
use and listed in Table 1; confirm no abbreviation has two meanings; confirm every
Results section has both "Why this was done" and "What it shows"; confirm Methods has the
empty values subsection; confirm the cover is one page; confirm no sentence explains basic
biology and every field term uses the meaning in the plain language guide. Interaction and
enrichment checks: the items in the DDA, interaction and enrichment sections of the audit
checklist (bait to control mapping, Tier 1 recomputed in Python, bait recovered, background
stated, top terms recomputed with scipy, control subtraction recomputed, no imputed values
in DDA, KO or BioID data, search database size against the reference proteome, SAINT
class counts recomputed from the SAINT output files, results with and without batch
correction both reported). AI disclosure check: confirm the
AI disclosure section is on page 1 of the PDF text, directly after the Summary of
Findings, with the exact wording from step 6, and that "AI" is in Table 1. Contributions
check: the analyst sentence and the supervision sentence are present word for word. Style
check: Key Points and Plain Language Summary are present and the text follows
`writing_style.md`. Expert review check: both review files exist and every MUST item has
a response. Fix, rebuild, re audit.

**Gate (the definition of done).** Write the audit's own recomputed values, from your
Python code on the raw files and not the R script's, to `Report_output/audit_numbers.json`
with the same keys as `report_numbers.json`. Then run
`python3 <skill_dir>/scripts/report_gate.py <output folder> --lab-profile <skill_dir>/references/lab_profile.md`.
It checks the required files, the analysis and supervision sentences from the lab
profile, the AI disclosure on page 1, Key Points and Plain Language Summary, that every
reported number equals its recomputation and appears in the text, that no P value is
printed as 0 and no dash is used, and that the Summary of Findings, Key Points, Plain
Language Summary and Conclusions use no statistics terms. The report is ready only when
the gate exits 0. When it fails, fix the analysis or the text, because the gate encodes
rules made before this project; never edit the gate, the required wording,
`audit_numbers.json` or a threshold to make it pass. If it still fails after the fixes you
can make, deliver the report as needs attention with the gate output listed first. The
gate does not replace the checklist: most of the audit needs judgement and stays manual.

### 8. Deliver
Where outputs go: the output folder pattern of the lab profile (default
`<project folder>/Report_<YYYYMMDD>/`). Never write into an input folder the profile
marks read only, and never create test files. If the user or a scheduled task names
another output folder, use that.
Write outputs to the working directory first (in the Claude apps, the session's outputs
folder, then `device_commit_files` into that output folder; on a local machine write
there directly): script at top level, everything else under `Report_output/` (`figures/`, PDF,
supplementary .xlsx, `analysis_plan.md`, `EXPERT_REVIEW_plan.md`, `EXPERT_REVIEW_report.md`).
Send PDF and script (render). Final message: the gate summary line, what was produced,
3 to 5 key findings,
decisions made, what the expert reviews changed and what stayed open, open items
(normalization setting, QC CVs, covariates, for interaction experiments the control
matching and the threshold used, lab director review).