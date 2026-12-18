# Audit before handover

Run every item. Report the outcome to the user in the final message.

## Numbers
- [ ] Re parse the raw Excel in Python with openpyxl (do not reuse the R parsing) and check
      sample counts per group and matrix, paired subjects, no missing values, unit
      conversions, implied MWs.
- [ ] Run `scripts/verify_group_stats.py` against the tidy data and the R results
      workbook. Summaries, ANOVA, Kruskal Wallis, BH q, Tukey differences and p, ratio
      tests, Spearman rho and p, PCA variance must agree to rounding (statsmodels prints
      Tukey to 4 decimals; use an absolute tolerance of about 6e-5 for those).
- [ ] No p value of exactly 0 anywhere (use asymptotic Spearman p, format "< 0.001").

## Text, sentence by sentence (pdftotext -layout)
- [ ] Every number in the text equals the table or workbook value.
- [ ] Descriptive claims hold for every group ("hundreds of µM" when one group is at
      tens is wrong; "occupied the positive end" when one sample is not is wrong).
- [ ] Headline claims rest on contrasts whose omnibus test passed BH.
- [ ] No causal or temporal wording for between group differences.
- [ ] Methods match the method document (volumes, instrument, column, gradient, software
      versions); only typos fixed.
- [ ] Contributions: PI sentence, then the lab profile wording; the analyst sentence
      and the supervision sentence are present word for word.
- [ ] Key Points (three bullets) and Plain Language Summary (90 to 130 words, no P
      values, no undefined abbreviation) open the body; text follows `writing_style.md`
      (finding style Results headings, a callout after every result).
- [ ] `EXPERT_REVIEW_plan.md` and `EXPERT_REVIEW_report.md` are in the output folder, every
      MUST item is applied or declined with a reason, and open items are listed in
      ASSUMPTIONS_AND_OPEN_QUESTIONS.md.
- [ ] Each citation supports its sentence (check the abstract in PubMed).
- [ ] Conventions: positives only in Summary and Conclusions, caveats only in Standing
      Limitations, no dashes, no line end hyphens, consistent spelling, codes as supplied.
- [ ] Cover footer counts (pages, figures, tables, samples, subjects, analytes) correct.

## Figures and layout
- [ ] Render every page to PNG and look: no `<U+00B5>` or missing glyphs, no stray braces
      on the contents page, no duplicated contents entries, no row names in tables,
      brackets match the contrast table, legends readable, labels not hidden.
- [ ] Figure numbering in files matches the order in the report.

## Gate
- [ ] `report_numbers.json` (R script) and `audit_numbers.json` (independent Python) hold
      the same keys; `scripts/report_gate.py` exits 0 and `gate_result.json` is in
      Report_output.

## Script
- [ ] Runs end to end from a clean output folder.
- [ ] ASCII only (`grep -nP '[^\x00-\x7F]' script.R` returns nothing).
- [ ] Default input path is the client's folder; nothing hard coded to the workspace.

## Plain language (see plain_language_guide.md)
- [ ] No sentence explains basic biology or chemistry (metabolite, amino acid, protein,
      enzyme, cell).
- [ ] Every mass spectrometry, metabolomics and statistics term is explained at first use
      in the body and listed in Table 1 with the meaning from the guide.
- [ ] Every fold change in the text is given in words ("1.6 fold lower") at first mention.
