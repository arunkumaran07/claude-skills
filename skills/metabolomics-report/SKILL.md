---
name: metabolomics-report
description: Build a report or start an analysis from a project folder of targeted metabolomics or small molecule LC-MS/MS data (Excel results, Word method, sample sheets), with independent expert review and a numeric audit. Use when the user points to a folder and asks for figures, an R script and a report, or to audit one.
---

# Targeted metabolomics project report

Turn a client project folder (quantified LC-MS/MS data in Excel, a Word method document,
optional sample metadata) into three deliverables saved back in that folder:

1. One self contained R script that reads the raw files and regenerates everything
2. Figures (PNG at 300 dpi and vector PDF)
3. A PDF report in the lab format, plus a results workbook (.xlsx)

Then audit everything before handing over. Read `references/lab_profile.md` first:
it names the lab, the analyst, the supervisor who reviews reports, the Contributions
wording, the folders and the house rules. If it has not been filled in, ask the user for
the missing fields once (unattended: list them as open items); never invent them. Reports
go to the analyst, then the lab director, then the PI; the agent never sends a
report to a client.

Read `references/writing_style.md` before writing report text (a publication style for
Results plus a plain language summary) and `references/expert_review.md`
before step 2a (an independent targeted metabolomics expert reviews the analysis plan and
the draft report, and the report is revised from that review).

## Workflow

Track these as tasks so progress is visible.

### 1. Inventory the folder

- List the project folder (in the Claude apps with a linked computer: `device_list_dir`
  recursive, then stage the data and method files with `device_stage_files`; on a local
  machine read the folder directly). Do not edit the originals.
- Method document: the .docx in the project folder (or the method library named in the
  lab profile, if it holds metabolomics methods). If there is none, ask (unattended:
  stop and report the project as waiting for its method file). If the document is a
  lab method form (a two column Word table), run `scripts/parse_mm_form.py` and
  follow `references/method_document.md`: convert rows to paragraphs, PI from the PI row,
  Contributions in the lab profile wording, never copy an options list below the
  table.
- Run `scripts/inspect_folder.py <staged dir>` to dump every Excel sheet (all rows, merged
  header rows included) and the text of every .docx. Read the whole dump.
- From the dump, record: matrices (plasma, tissue homogenate, CSF, cells...), units and
  extraction volumes, analytes, sample IDs, how IDs encode group / animal / patient /
  timepoint, any QC or LLOQ information, and the Contributions paragraph in the method doc.

### 2. Decide the design, ask only what cannot be inferred

Read `references/analysis_decision_guide.md` and map the data onto one of its designs
(group comparison, paired within subject, longitudinal, two matrices from the same
subjects, enantiomer or ratio focused, dose response).

Ask the user with AskUserQuestion, in ONE round, only about things that change the
analysis and are not stated in the files. Typical questions:
- What group codes mean (offer "keep the codes as is" as an option)
- Whether the same ID across matrices or timepoints is the same subject
- Which comparison is primary
- The aim of the study in the PI's words (for example biomarkers, or the effect of a
  treatment) and why each matrix, analyte panel or preparation was chosen, when the
  files do not say
Never invent treatment meanings, LLOQs, sex, or timepoints. If the user keeps codes as
is, report codes as is and do not speculate about treatments anywhere.

While waiting, set up the environment (step 3).

### 2a. Analysis plan and expert review 1 (before any statistics)

Write `analysis_plan.md` (contents listed in `references/expert_review.md`): matrix and
units, quantification and QC, values below LLOQ, batches, unit of analysis, comparisons
and tests, ratios, figure list, what the clinical columns allow (survival association,
progression, biomarker discrimination), and the machine learning decision (considered
only for more than 20 samples with clearly annotated groups). Then run expert review 1 as
that file describes: a fresh targeted metabolomics expert agent that has not seen this
conversation checks that the data were handled as quantitative targeted data, that the
comparisons and figures fit the aim, and whether clinical or machine learning analyses
and new figure types should be added. Apply its MUST items or decline them with evidence,
and save `EXPERT_REVIEW_plan.md`. A STOP verdict means a memo to the user and no full report.

### 3. Environment (cloud workspace)

The workspace usually lacks R. Install once per session:

```bash
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  r-base-core r-cran-ggplot2 r-cran-readxl r-cran-dplyr r-cran-tidyr r-cran-patchwork \
  r-cran-rmarkdown r-cran-knitr r-cran-ggrepel r-cran-kableextra r-cran-ggbeeswarm \
  r-cran-openxlsx r-cran-scales texlive-latex-extra texlive-plain-generic
pip install -q --break-system-packages statsmodels scipy openpyxl python-docx
```

`texlive-plain-generic` supplies `ulem.sty`, which kableExtra needs; without it the PDF
build fails. Add r-cran-lme4 / r-cran-emmeans for mixed models when the design needs them.

### 4. Write the R script

Start from `assets/example_two_matrix_group_report.R` (a worked example on synthetic data:
an amino acid panel in two matrices from the same animals, four groups). To see it run,
create its input with `assets/make_example_data.py`. Replace its placeholders (lab
name, PI, Contributions, Methods values, file names), rewrite the text for the real study,
and keep its structure:

- Configuration block at the top: input folder defaulting to the client's Windows path,
  overridable with an environment variable (`PROJECT_DIR`) so it also runs in the workspace.
- Robust Excel parsing that finds header rows by content (e.g. "Sample ID"), not by fixed
  row numbers, and asserts units and analyte names.
- Tidy long data → summaries → tests → figures → results workbook → report rendered with
  rmarkdown to PDF. The Rmd lives inside the script as a raw string (`r"---[ ... ]---"`).
- Every number in the report text is an inline R expression, never typed by hand.
- Keep the script ASCII only: write µ as `\textmu{}` (via an R variable), ° as
  `\textdegree{}`, non ASCII letters via `"\u00f6"` escapes. This avoids encoding damage
  on Windows R.
- Copy figure PDFs into a temp build directory and knit there (paths with spaces such as
  `C:/Lab/Projects/...` break LaTeX includes).

Show the R script to the user (in the Claude apps: SendUserFile with display "render").

The script also writes `Report_output/report_numbers.json` with every headline number the
text uses (samples, n per group, analytes measured and tested, values below LLOQ, hits
per contrast), as `{"numbers": {<key>: <value>}, "in_text": [<keys printed in the
report>]}`. The same objects feed the inline text, so the file and the report cannot
disagree. The audit in step 7 recomputes these keys independently and
`scripts/report_gate.py` compares them.

### 5. Figures

Use the dataviz skill if available. Default set, adapted to the design:
per sample dot plots by group with median bars and Tukey brackets (one per matrix),
fold change versus reference with family wise CIs, z score heatmap, PCA with loadings,
derived ratio plots, cross matrix scatter for paired subjects, longitudinal spaghetti
plots when there are timepoints. Okabe Ito colours, consistent per group across figures.
Look at every figure image before using it (overlapping labels, legend glyphs, dodge
misalignment when shape and colour differ: set `group =` explicitly).

### 6. Report

Follow `references/report_format.md` exactly: cover page layout, contents page, section
order, writing conventions (positives only in Summary and Conclusions, every caveat in
Standing Limitations, no dashes in paragraphs, hyphenation off). Scientific statements in
the report need a reference that was verified in PubMed in this session (title, PMID,
DOI) and that actually supports the sentence. No reference from memory.

Write the text in the style of `references/writing_style.md`: first person plural and
active voice, purpose first sentences, Results headings that state the finding, counts
with denominators and percentages, a figure or table callout after every result, panel
lettered legends. The body opens with `\section*{Key Points}` (three bullets) and
`\section*{Plain Language Summary}` (one paragraph for readers outside the field).

**Contributions (required wording).** After the PI sentence, print the three sentences of
the lab profile word for word: sample preparation, LC-MS/MS analysis and
quantification; statistical analysis and report preparation; supervision. Only the first
may change, and only when the method document names other people or another site
(`method_document.md` rule 3). The analyst sentence is in every report.

**AI disclosure (required in every report).** On the cover, directly after the Summary of
Findings and before the `\vfill` footer block, add an unnumbered section
`\section*{Artificial Intelligence (AI) Disclosure}` containing exactly this text, with no
additions or rewording:

> AI was used in preparation of this document. AI may make mistakes.

Keep it in the R script's Rmd so every rebuild carries it, and add "AI" (artificial
intelligence) to Table 1. The cover must still fit on one page: shorten the Summary, not
the disclosure. Apply the same text when re issuing an older report.

### 6a. Readability (required): write for scientists who are not specialists

Read `references/plain_language_guide.md` before writing any text. Readers are
scientists: they know what a metabolite, amino acid, protein, enzyme, cell, plasma and
tissue are, and what a mean, standard deviation and P value are; never explain those. They
do not know every term of mass spectrometry, metabolomics, statistics and
bioinformatics, so every such term (LC-MS/MS, MRM, transition, internal standard,
calibration curve, LLOQ, ULOQ, matrix effect, derivatization, peak area ratio, retention
time, QC sample, CV, adjusted P, fold change, PCA, AUC ...) is explained in a short phrase
at first use and listed in Table 1, using the meanings in the guide so every report
uses the same words. The lab director reads every report this way; a report full of undefined
terms is sent back. Apply all of the following.

- **Aim first.** Open the Study Overview with the aim in the PI's terms, then why each
  matrix, analyte panel and preparation was used and what it does (one or two sentences
  each, with a PubMed verified reference where a scientific statement is made), what was
  measured, the samples and groups, any known problem and how it was handled, and a short
  "How to read this report" paragraph.
- **Abbreviations.** Spell out every abbreviation where it first appears on the cover
  (title, subtitle, Summary) and again where it first appears in the body. Collect them
  with plain meanings in "Table 1: Abbreviations and technical terms" in the Study
  Overview, including the measurement terms (LC-MS/MS, MRM, internal standard, LLOQ, QC)
  and the statistical terms (fold change, P, adjusted P, confidence interval, SD, CV).
  One abbreviation, one meaning: when two collide, keep the abbreviation for the study
  term and always write the other in full, in text, figure axes and file names.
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
  stays in the text in a few words where it is used ("internal standard (the same
  compound made with heavy isotopes, added in a known amount to every sample)"), not basic biology or chemistry.
- **Empty values.** Methods always has a subsection "Empty, zero and below LLOQ values"
  that answers: what an empty cell, a zero or a below LLOQ flag means in the results
  file, how many there are per analyte and group (count them in the script), whether
  anything was replaced or imputed, how these values enter each calculation, and which
  analytes were left out of testing because too few values were measured.
- **Answer the aim directly.** Include the analysis that speaks to the stated goal and
  report it in the Summary. For biomarker studies add a per analyte measure of how well
  individual samples of the two groups are separated (AUC) beside the group comparison.
- **Method document.** Carry the preparation and acquisition details from the method
  document into Methods with units and suppliers. A method document can be a general
  template: when a sentence does not match the data, do not copy it and do not guess;
  state the mismatch and ask.
- **Format still applies.** Positives only in Summary and Conclusions, caveats in Standing
  Limitations, cover on one page. Plain language makes the Summary longer: after
  rendering, confirm the cover footer block is still on page 1 and shorten the Summary if
  it is not.

### 6b. Expert review 2 and revision (after the first complete build)

Run expert review 2 from `references/expert_review.md` section B on the draft PDF, R
script, workbook and figures: a fresh targeted metabolomics expert agent judges whether
the plan was followed, whether each figure is the right type and shows what the text
claims, which figure or analysis is missing for the aim, and whether the interpretation
is supported. Revise the script and report for every MUST item (or decline with
evidence), rebuild, and send it back once if the verdict was REVISE; at most two rounds.
Save `EXPERT_REVIEW_report.md` with the response to each item. Open items go to
ASSUMPTIONS_AND_OPEN_QUESTIONS.md and the final message. This review judges the science;
it does not replace the audit below or any separate report review step you run.

### 7. Audit (always, on the revised report, before saying it is ready)

Follow `references/audit_checklist.md`. In short:
- Recompute every statistic independently in Python from the raw Excel
  (`scripts/verify_group_stats.py` covers group summaries, ANOVA on log2, Tukey, Kruskal
  Wallis, BH, Spearman) and compare with the R results workbook. Differences must be
  rounding only.
- Read the full PDF text (`pdftotext -layout`) sentence by sentence against the data,
  the method document and the references.
- Render pages to PNG and look at them.
- Readability check: list every capitalised abbreviation in the PDF text and confirm each
  is spelled out at first use and listed in Table 1; confirm no abbreviation has two
  meanings; confirm every Results section has both "Why this was done" and "What it
  shows"; confirm Methods has the empty values subsection; confirm the cover is one page;
  confirm no sentence explains basic biology and every field term uses the meaning in the
  plain language guide.
- AI disclosure check: confirm the AI disclosure section is on page 1 of the PDF text,
  directly after the Summary of Findings, with the exact wording from step 6, and that
  "AI" is in Table 1.
- Contributions, style and expert review check: the analyst sentence and the supervision
  sentence are present word for word; Key Points and Plain Language Summary are present
  and the text follows `writing_style.md`; both expert review files exist and every MUST
  item has a response.
Fix, rebuild, re audit until clean.

**Gate (the definition of done).** Write the audit's own recomputed values, from your
Python code on the raw Excel and not the R script's, to `Report_output/audit_numbers.json`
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

- Where outputs go: the output folder pattern of the lab profile (default
  `<project folder>/Report_<YYYYMMDD>/`). Never write into an input folder the profile
  marks read only, and never create test files. If the user or a scheduled task names
  another output folder, use that.
- Write outputs to the working directory first (in the Claude apps, the session's
  outputs folder, then `device_commit_files` into that output folder; on a local machine
  write there directly): the script at the folder top level, everything else under
  `Report_output/` (`figures/`, the PDF, the results .xlsx, `analysis_plan.md`,
  `EXPERT_REVIEW_plan.md`, `EXPERT_REVIEW_report.md`).
- Send the PDF (render) and the R script (render) to the chat.
- Only after `scripts/report_gate.py` exits 0 is the report ready; put its summary line in
  the final message.
- Final message: what was produced, key findings in 3 to 5 bullets, decisions made, what
  the expert reviews changed and what stayed open, and
  anything the user must check before sending (missing normalisation data, LLOQs,
  provisional results, lab director review).