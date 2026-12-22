---
name: rnaseq-report
description: Build a report or manuscript draft from a bulk RNA-seq project folder (raw gene counts from featureCounts, STAR, HTSeq, Salmon, RSEM or nf-core/rnaseq, Excel counts, sample sheet, method document), with QC, DESeq2 or limma voom differential expression, pathway enrichment, figures, R script, workbook, independent expert reviews and a numeric audit. Use when the user points to an RNA-seq or transcriptomics folder and asks for analysis, figures, a script or a report, or to audit one. Not for single cell data.
---

# Bulk RNA-seq project report

Turn an RNA-seq project folder into, saved back in that folder:
1. One R script that reads the raw counts and regenerates everything
2. Figures (PNG 300 dpi + vector PDF)
3. A PDF report whose first page is the same in every report
   (`references/report_format.md`), plus a results workbook with a README sheet

then audit everything before handover. Read `references/lab_profile.md` first: it names the lab, the analyst, the
supervisor, the Contributions wording, the folders and the house rules. If it has not been filled in, ask the user for the
missing fields once (unattended: list them as open items); never invent them. Reports go to the analyst, then the lab
director, then the PI; the agent never sends a report to a client. RNA preparation and sequencing are often done at a
different facility, so counts and library details may come from outside.

Read before designing: `references/analysis_decision_guide.md` and `references/common_errors.md`.
Read before the plan: `references/expert_review.md`. Before any enrichment:
`references/enrichment_analysis.md`. Before writing text: `references/plain_language_guide.md`,
`references/writing_style.md`, `references/report_format.md` and `references/method_document.md`.

## Workflow (track as tasks)

### 1. Inventory
- List the project folder (in the Claude apps with a linked computer: `device_list_dir` recursive, then stage the
  count files, sample sheet, method document and MultiQC report with `device_stage_files`; on a local machine read
  the folder directly). Never edit originals. **Never stage or upload FASTQ, BAM or CRAM files**: they are huge and human ones carry the donor's genotype.
- Only FASTQ or BAM in the folder: stop here and follow `analysis_decision_guide.md` section 1a
  (write the sample sheet and nf-core command for the user, ask for the count files back).
- `python3 -I scripts/inspect_folder.py <dir>` dumps the Excel, csv and Word files.
- `python3 -I scripts/inspect_counts_matrix.py <counts> --samples <sheet> --group-col <col>
  [--sex-col <col>]` on every matrix. Read all of it and resolve every WARNING. It reports the value
  type (raw, estimated, TPM, logged), identifiers and organism, duplicated symbols, Excel dates,
  leftover summary rows, library sizes, genes detected, copied columns, sex marker genes, and
  whether a sheet variable is confounded with the group.
- From the method document or pipeline files record: species, tissue or cells, treatment, library type,
  strandedness, read length, genome and annotation, tools and versions, batches, RNA quality, and
  which facility prepared and sequenced the RNA (`references/method_document.md`).

### 2. Design, then one round of questions
Map the study onto `analysis_decision_guide.md` sections 1b to 8. Decide for every variable whether it
varies within a subject or only between subjects, what a biological replicate is, and what the
batches are. Normal or control group rule: when one exists, every other group is compared with
it and the project's named group against it is the primary comparison unless told otherwise.
Ask with AskUserQuestion, once, only what changes the analysis and is not in the files: group
meanings (offer "keep codes as is"), the control group, primary comparison, pairing, batches,
library type and strandedness, raw counts when only TPM is there, the name of the sequencing
facility, the aim in the PI's words, and genes the PI wants shown.
Never invent treatments, kits, covariates, aims or names. Unattended: take the safest reading, list
it in ASSUMPTIONS_AND_OPEN_QUESTIONS.md, and stop with a memo when section 2a gives STOP.

### 2a. Analysis plan and expert review 1 (before any statistics)
Write `analysis_plan.md` (contents in `expert_review.md`) with every comparison and its design
formula. Then run review 1 as that file describes: two fresh agents that have not seen this conversation, a
transcriptomics reviewer and a statistics reviewer. Apply their MUST items or decline them with evidence, and
save both in `EXPERT_REVIEW_plan.md`. STOP from either (no replication, batch equal to group, no usable
counts) means a memo to the user and no report.

### 3. Environment
On Debian or Ubuntu with root access, for example the cloud workspace of the Claude apps (CRAN is usually blocked there,
Bioconductor and conda-forge usually reachable):
```bash
bash <skill_dir>/scripts/setup_r.sh human      # or mouse, rat; then use /opt/rnaseq/bin/Rscript
```
It installs DESeq2, limma, edgeR, tximport, ashr, the organism package, Reactome, GO and MSigDB Hallmark (7.5.1)
gene sets, LaTeX and the Python audit packages. `rna_sets_hallmark()`, `rna_sets_reactome()`, `rna_sets_go()`,
`rna_ora()` and `rna_ranked()` need nothing else. With another prefix set RNA_PREFIX to it. clusterProfiler and
goseq are optional and slow to add (`micromamba install -p /opt/rnaseq -c conda-forge -c bioconda
bioconductor-clusterprofiler`).
Load every package before writing the analysis. If one cannot be installed, use the fallback named in the
guide and say so in Methods. Record the versions (`sessionInfo.txt`). On other systems
install the same packages with BiocManager; the Hallmark sets then come from msigdbr.

### 4. R script
Start from `assets/rnaseq_core.R` (tested functions) and `assets/report_shell.R` (cover and PDF).
`assets/example_paired_report.R` is a complete worked project on public data: copy its structure,
never its sentences. The deliverable holds one script, so paste the core and shell functions into the
top of the project script. Order: configuration block (the user's path as default, env var
override) → ingest, samples matched by name → sample accounting → QC → `rna_check_design()` →
`rna_filter()` → `rna_fit()` and `rna_contrast()` per comparison → enrichment → figures →
workbook → report.
- Counts only in the model. One tested set per design. Zeros stay zeros; nothing is imputed.
- Batch and pairing go in the design formula. `removeBatchEffect` is for pictures only.
- Thresholds: q < 0.05 and at least 1.5 fold, unless the project asks for 2 fold. Headline genes must
  also reach it on the shrunken estimate.
- Subjects and batches are factors, also when they are written as numbers. Interaction designs use
  `rna_contrast(effect =, label =)`. Workbook sheet names have at most 31 characters (Excel's limit), and the
  same names are the keys in the JSON files.
- A helper returns NULL when nothing can be drawn (no headline genes, no terms): leave that figure and its
  callout out of the report.
- limma voom designs (random subject effect) are written in the script with the same output columns.
- Write `Report_output/report_numbers.json` with `rna_numbers()`: samples, subjects, genes detected,
  genes tested, `n_higher_<sheet>` and `n_lower_<sheet>` per comparison. The same objects feed the text.
- ASCII only; seeds set; no LLM API call at run time.
Show the script to the user (in the Claude apps: SendUserFile, display "render").

### 5. Figures (6 to 10 in the report; the rest supplementary)
The set in `analysis_decision_guide.md` section 10, adapted to the design. Show every sample when n is
small; no bar plots of means alone. Use the dataviz skill if available. Look at every image.

### 6. Report
Follow `report_format.md` exactly. Text in the style of `writing_style.md`: first person plural, finding
style headings, counts with denominators, a callout after every result.

**Contributions (required wording).** PI sentence; then where the RNA was prepared and sequenced ("RNA preparation and
sequencing were performed ...", from the project's documents, `method_document.md` rule 3); then the analysis sentence
and the supervision sentence of the lab profile, word for word. Never copy staff names or wording from another report
type.

**AI disclosure (required).** On the cover, directly after the Summary of Findings, the shell prints an unnumbered
section `\section*{Artificial Intelligence (AI) Disclosure}` with exactly this text (do not add it a second time):

> AI was used in preparation of this document. AI may make mistakes.

Add "AI" to Table 1. The cover must fit on one page: shorten the Summary, not the disclosure.

**Readability (required).** Readers are biologists.
- The body opens with `\section*{Key Points}` (three bullets) and `\section*{Plain Language Summary}`
  (90 to 130 words). The Study Overview opens with the aim, then why RNA-seq was used, the samples and
  batches, and a short "How to read this report".
- Abbreviations spelled out at first use on the cover and again in the body; terms explained once with
  the meanings in `plain_language_guide.md` and collected in Table 1. Never explain basic biology.
- Every Results section starts with "**Why this was done.**" and ends with "**What it shows.**".
- No statistics terms in the Summary of Findings, Key Points, Plain Language Summary or Conclusions (the
  gate checks). In Results write "2.3 fold higher"; tests, P, q and log2 values go in Methods, legends
  and tables.
- Methods always has a subsection titled "Zero and low counts".
- Transcripts are not proteins: "expression of *GENE* was higher", never "protein increased" or
  "pathway activated".
- Positives only in Summary and Conclusions; every caveat in Standing Limitations. No dashes in text.
- References: only those opened in PubMed in this session, each supporting its sentence.

### 6b. Expert review 2 and revision
Run review 2 from `expert_review.md` section B on the draft PDF, script, workbook and figures, again with a
fresh transcriptomics reviewer and a fresh statistics reviewer. Fix every MUST item or decline with evidence,
rebuild, send back once if either says REVISE; at most two rounds. Save both in `EXPERT_REVIEW_report.md`. Open
items go to ASSUMPTIONS_AND_OPEN_QUESTIONS.md.

### 7. Audit (always, on the revised report)
Work through `references/audit_checklist.md`. For every comparison run
```bash
python3 -I scripts/verify_rnaseq_stats.py --counts <raw counts> --samples <analysed samples> \
  --sample-col <col> --cell-col <smallest design cell> --results <workbook> \
  --contrast "<sheet>:<column>:<A>:<B>" --pydeseq2 "<design formula>" --out recomputed.json
```
It recomputes the tested set, normalization, q values and gene counts without R and refits the model
with PyDESeq2, a separate program. Name measurements such as age in `--continuous`; every other design column is
treated as a category. For interaction terms and limma voom write your own check. Then write `Report_output/audit_numbers.json` with the same keys as
`report_numbers.json`, using only values computed in Python from the raw files.

**Gate (the definition of done).** `python3 <skill_dir>/scripts/report_gate.py <output folder>
--lab-profile <skill_dir>/references/lab_profile.md`. The
report is ready only when it exits 0. When it fails, fix the analysis or the text; never edit the gate,
the required wording, `audit_numbers.json` or a threshold to make it pass. If something still
fails, deliver the report as "needs attention" with the gate output first. The gate does not replace the
checklist.

### 7a. Final review (after the gate passes)
Spawn one fresh agent as `references/final_review.md` describes. It recomputes the report from the raw counts with its own
code and returns READY, READY WITH FIXES or NOT READY. Fix blockers and major issues, rebuild, and rerun the audit and the
gate. Save its review as `Report_output/FINAL_REVIEW.md`. Skip this step only when the user asks.

### 8. Deliver
Into the output folder pattern of the lab profile (default `<project folder>/Report_<YYYYMMDD>/`). Never write into a
folder the profile marks read only. Build in the working directory first (in the Claude apps the session's outputs folder,
then `device_commit_files`; on a local machine write there directly): script at top level, everything
else under `Report_output/` (`figures/`, PDF, workbook, `analysis_plan.md`, all three reviews, the JSON
files, `sessionInfo.txt`, ASSUMPTIONS_AND_OPEN_QUESTIONS.md). No FASTQ, BAM or patient identifiers.
Send the PDF and the script (render). Final message: the gate summary line, 3 to 5 key findings,
decisions made, what the reviewers changed and the final verdict, and open items (sequencing facility, library details,
batches, covariates, lab director review).
