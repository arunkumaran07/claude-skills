# Audit before handover (RNA-seq)

## Input and samples
- [ ] Every WARNING of `inspect_counts_matrix.py` is resolved or explained in Methods.
- [ ] The model received raw or estimated counts; source file named in Methods.
- [ ] Counts and sample sheet matched by name; numbers per group equal the accounting table, the
      cover footer and every sentence. Subjects counted after harmonization.
- [ ] Sex markers, manipulated gene and pairing checked; every exclusion has its rule and is listed.
- [ ] Label integrity: `pdftotext -layout report.pdf - | grep -oE '\b[A-Z][A-Z0-9]+\.[0-9]+\b' | sort | uniq -c`
      shows only names that exist in the annotation (clone names such as RP11-46A10.4 do).

## Numbers (independent Python, from the raw counts)
- [ ] `verify_rnaseq_stats.py` run for every reported comparison with `--pydeseq2`; no FAIL left
      unexplained. Known reasons: gene length offsets change group means; limma voom models are not
      refitted by this script (write your own check).
- [ ] Direction of each contrast confirmed on the raw counts of three genes, by eye.
- [ ] Each headline gene looked at in every sample: not carried by one sample.
- [ ] Enrichment: three top ORA terms recomputed with `scipy.stats.hypergeom` (same list, background,
      set); background = tested genes with an identifier, size stated.
- [ ] P value histogram of each comparison inspected. No P or q printed as 0.
- [ ] Batch: table of batch against group shown or described; corrected values used for pictures only.
- [ ] Interaction claims rest on an interaction test.

## Classifiers and embeddings (when used)
- [ ] Nested cross validation grouped by subject, everything learned inside the folds, permutation
      null, class sizes, confusion matrix; accuracy recomputed from the saved fold predictions.
- [ ] t-SNE: input, perplexity and seed stated; legend says distances between clusters are not measurements.

## Text (pdftotext -layout, sentence by sentence)
- [ ] Every number equals its recomputed value or the workbook.
- [ ] Transcripts are never described as protein or as pathway activity.
- [ ] No contradiction between sections (feature rule, tested number, thresholds, n).
- [ ] Methods match the method document and pipeline files; unknown items are open items, not guesses.
- [ ] "Zero and low counts" subsection answers: what a zero means, share of zeros in all and in tested genes,
      nothing imputed, the feature rule, how many genes it removed, genes without a P value.
- [ ] Contributions: "RNA preparation and sequencing were performed ..." names the outside facility from a source, or
      uses the general sentence with the name as an open item; no wording carried over from another report type;
      analysis and supervision sentences word for word from the lab profile.
- [ ] AI disclosure on page 1, directly after the Summary, exact wording; "AI" in Table 1.
- [ ] Key Points (three bullets), Plain Language Summary (90 to 130 words); every Results section has
      "Why this was done" and "What it shows".
- [ ] Every abbreviation spelled out at first use, listed in Table 1, with one meaning.
- [ ] Each reference opened in PubMed in this session, supports its sentence, and has no retraction or
      correction that changes the point.
- [ ] Both review files hold a transcriptomics and a statistics review, and every MUST item has a response.

## Figures, layout, script
- [ ] Every page rendered to PNG and looked at; labels readable; cover on one page.
- [ ] Volcano colours only genes that pass both thresholds; counts in the legend equal the text.
- [ ] Heatmap legend says if a subject or batch effect was removed for display.
- [ ] Workbook: README defines every column, all tested genes listed, no gene turned into a date.
- [ ] Script runs from a clean output folder, ASCII only, the user's path as default, seed set, `sessionInfo()` saved.
- [ ] No FASTQ, BAM or patient identifier in the output folder.

## Gate
- [ ] `audit_numbers.json` written from the Python values, same keys as `report_numbers.json`;
      `scripts/report_gate.py` exits 0.
