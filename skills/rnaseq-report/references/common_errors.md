# Errors to prevent by design in RNA-seq reports

Part A holds rules learned from reviewing omics reports in general, part B known pitfalls of RNA-seq from the
literature, package documentation and tests of this skill. Add your own lessons after each internal review.

## A. General
1. **Never strip "-number" from gene symbols and never use make.unique() names.** H1-2, HLA-A and
   NKX2-1 are whole names. Duplicated symbols are labelled "SYMBOL (gene id)". Remove only the
   Ensembl version (ENSG00000000003.15), and only in the copy used for mapping.
2. Count subjects after harmonizing their names (S03 and S03b can be the same patient).
3. Sample accounting table: received, excluded with the reason, analysed, per group.
4. The unit of analysis is the subject, animal or independent culture, not the sample.
5. One feature rule and one tested number, quoted the same everywhere.
6. Name the primary comparison before looking; label the rest exploratory.
7. The word "significant" and the coloured volcano points are for genes that pass q and fold.
8. Text is written in the session from computed objects, never by an API call at run time.
9. Summary states findings, positives only. Caveats live in Standing Limitations.
10. Keep it focused: 6 to 10 main figures, the rest in the workbook. A small pilot gets a short report.

## B. Specific to RNA-seq
11. **TPM, FPKM or normalized counts given to DESeq2 or edgeR.** They need raw counts.
    `rna_check_counts()` stops on TPM and logged values, but "normalized counts" can pass: read the
    column totals from the inspector.
12. **Excel dates.** SEPT2, MARCH1 and DEC1 become dates; about one fifth of papers with
    supplementary Excel gene lists carry such errors (Ziemann et al. 2016, PMID 27552985). Start from the text
    file; write symbols as text; the gate scans the workbook.
13. **Samples matched by position.** Counts and sample sheet are matched by name, and the script asserts it.
14. **Wrong strand setting.** Counting a reverse stranded library as forward loses most reads. Low
    assignment in all samples is the sign.
15. **Batch corrected twice**: a corrected matrix tested with batch in the design.
16. **Pairing ignored**, or samples of one donor treated as independent.
16b. **Subject numbers fitted as a slope.** Donor 1, 2, 3, 4 as a number is one trend, not four donors. In a test
    with 4 pairs all 231 true hits disappeared and every check still passed. Use `factor()`.
17. **Reference level.** The direction of every contrast is written out (`c("group", "KO", "WT")`) and
    checked on one gene whose direction is known or can be read from the counts.
18. **Fold changes from almost no reads.** Report the shrunken value beside the raw one; headline genes
    need both.
19. **A gene significant in one comparison and not in another is not a difference between them.** Test
    the interaction.
20. **Enrichment against the whole genome.** The background is the tested set (`enrichment_analysis.md`).
21. **Knockout gene still "expressed".** Counts cover the whole gene; a small deletion or frame shift can leave
    reads. Look at the exon if the BAM is available, and ask before calling it a problem.
22. **Cell mix read as regulation.** In tissue, immune or muscle genes moving together often mean a
    different mix of cells.
23. **RNA described as protein.** RNA-seq measures transcripts. Write "transcript level", "expression of the
    gene"; never "protein increased" or "pathway activated".
24. **P = 0.** Very small P values underflow; print "< 0.001".
25. **Human reads outside the institution.** FASTQ and BAM carry genotype and are never uploaded.
