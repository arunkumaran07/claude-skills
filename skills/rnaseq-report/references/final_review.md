# Final review of the finished report (SKILL.md step 7a)

One fresh agent, after the gate passes. It gets file paths only: the output folder, the raw counts, the sample sheet,
the method document and this file. It has not seen the conversation, the plan discussion or the audit code.

Prompt: "You are the independent reviewer of a bulk RNA-seq report. Follow <path to this file>. Edit nothing in the
report folder. Recompute from the raw counts with code you write yourself in Python (`pip install pydeseq2`); do not
run or copy the report's R script, `verify_rnaseq_stats.py` or `audit_numbers.json`. Return the output below."

## Recompute and check
1. The model received raw or estimated counts: open the source file and check it (whole numbers or Salmon
    or RSEM estimates; not a column total of 1,000,000, not logged, not "normalized"). The source is named
    in Methods. TPM, FPKM or normalized values in the model are a blocker.
2. Samples matched by name between counts and sample sheet. Sex marker genes (XIST, RPS4Y1, DDX3Y) agree with
    the recorded sex; the knocked out or overexpressed gene behaves as expected; paired samples resemble
    each other. A mismatch is a possible swap: blocker until explained.
3. Reads assigned and genes detected per sample; genes detected and genes tested under the stated rule. The
    tested number is the same on the cover, in the text, the enrichment legend and the workbook.
4. The design formula fits the study: pairing and batch are in the model, no batch corrected matrix was tested, lanes
    and wells are not counted as n, batch and group can be separated (cross table).
5. Refit with PyDESeq2 using the same genes and design, without independent filtering. Subjects and batches
    written as numbers must be categories in both programs: as a slope the pairing is lost and both agree
    on the wrong answer. Check the residual degrees of freedom. Fold changes should
    correlate above 0.98 and the significant lists should overlap by more than about 90%. limma voom
    reports: check the top 20 genes with a mixed or ordinary linear model on log2 CPM instead.
6. q recomputed from the workbook's P values (BH over every tested gene); counts higher and lower under the stated
    thresholds match text, volcano legend and workbook. Genes without a P value are counted and explained.
7. Direction: for three top genes read the counts per group and confirm which group is higher.
8. Headline genes: enough reads in every replicate, not carried by one sample, and still at least 1.5 fold
    on the shrunken estimate.
9. P value histogram of each comparison is flat with a peak near 0. Another shape without an explanation is major.
10. Enrichment: background is the tested genes that are annotated in the database, size stated; three top ORA terms
    match scipy's hypergeometric test; higher and lower lists are separate; gene set version stated, and the
    orthologue mapping when mouse or rat used human sets.
11. A claim that an effect differs between groups rests on an interaction test, not on comparing two lists.
12. Wording: transcripts are never called protein or pathway activity. "Zero and low counts" is present, says nothing
    was imputed, and its percentages are right. No gene name turned into a date in the workbook, no make.unique
    names. Contributions say where the RNA was prepared and sequenced, and hold no
    wording from another report type. No FASTQ or BAM in the output folder.
13. Text: every number in the Summary, Key Points, Results and Conclusions equals your value or the workbook. No
    contradiction between sections. Methods match the method document. Each reference exists and supports its sentence.
14. Look at every page as an image: readable labels, figures that show what the text claims, cover on one page.

## Output
```
VERDICT: READY | READY WITH FIXES | NOT READY
| # | Severity (blocker, major, minor) | Page or file | Issue | Evidence (your value against the report) | Fix |
Checked and correct: <items>
Could not verify: <items and why>
```
Any wrong headline number, swapped direction, lost pairing or unusable input is a blocker and means NOT READY. An item among 1 to
12 that could not be verified caps the verdict at READY WITH FIXES.
