# Report format and writing conventions

## Page 1: cover (no running header)

Centred block:
- `<Facility name> Report` (large, bold; the name comes from the facility profile)
- Report title (huge, bold), e.g. "Arginine Pathway Amino Acids in Mouse Plasma and Liver"
- PI line, bold: "Dr. <PI name>" (two PIs: "Dr. A and Dr. B")
- One or two line subtitle naming the method and matrices, e.g.
  "Enantioselective LC-MS/MS after chiral derivatization with DATAN: ..." or
  "LC-MS/MS quantification after butanolic HCl derivatization: ..."
- A thin horizontal rule

Then two unnumbered sections:

**Contributions**: the wording of `facility_profile.md`, in every report (do not reword
it): "The principal investigator of this project is Dr. X." followed by the profile's
three sentences (sample preparation, LC-MS/MS analysis and quantification; statistical
analysis and report preparation; supervision). Only the first of the three may change,
and only when the method document names other people or another site
(`method_document.md` rule 3). The analyst sentence and the supervision sentence are
always present, word for word.

**Summary of Findings**: one paragraph, positive findings only, numbers inline: what was
measured, in what samples (counts per matrix, subjects), headline concentrations, the
strongest group differences with fold changes, key ratios or cross matrix findings, and a
closing sentence naming the additional analyses.

Bottom of page, after `\vfill`, a rule and three bold centred lines:
- `Materials & Analytes: <n> <matrix> samples | <n> <subjects> | <n> analytes`
- `Dataset: <data file name without extension> | Generated: <YYYY-MM-DD HH:MM>`
- `Report: <pages> pages | <figures> figures | <tables> tables`
  (use `\pageref*{LastPage}`, `\total{figure}`, `\total{table}` from lastpage/totcount
  so counts are always correct)

## Page 2: contents
`\tableofcontents`, `\listoffigures`, `\listoftables`, wrapped in
`\begingroup\small ... \endgroup` (curly braces get escaped by pandoc). Give long figure
and table captions a short caption (fig.scap, kbl caption.short) so lists stay one line
each.

## Page 3: Key Points and Plain Language Summary
The body starts with two unnumbered sections, before Study Overview:
`\section*{Key Points}` (three one line findings with numbers) and
`\section*{Plain Language Summary}` (one paragraph, 90 to 130 words, for readers outside
the field). Rules in `writing_style.md` section 1. Positives only.

## Body section order
1. Study Overview (samples and groups table; analytes table with role in the pathway,
   cited, and the molecular weights implied by the source file conversion)
2. Materials and Methods (chemicals, sample preparation, LC-MS/MS conditions,
   quantification, all from the method document with typos fixed and tense made past;
   then Data analysis written by you: software and version, transforms, tests,
   multiple testing, derived ratios with citations)
3. Results (one subsection per analysis, each with figure and table, numbers inline)
4. Conclusions (positives only)
5. Standing Limitations (all negatives and caveats live here and only here)
6. References
Appendix A: sample level concentrations (longtable for long tables)

## Writing conventions (house rules)
- Write in the publication style: `writing_style.md` (first person
  plural, active voice, purpose first sentences, finding style Results headings, counts
  with denominators and percentages, a callout after every result, panel lettered legends).
- Summary of Findings, Highlights and Conclusions contain only positive findings.
  Negatives, non significant results that read as caveats, and weaknesses go exclusively
  to Standing Limitations.
- No dashes in report paragraphs. Avoid en and em dashes; write ranges as "x to y".
  Turn off LaTeX hyphenation (`\hyphenpenalty=10000`, `\exhyphenpenalty=10000`,
  `\sloppy`) so no line end hyphens appear. Chemical names (D-2-hydroxyglutarate,
  L-arginine) and LC-MS/MS keep their hyphens.
- Report group codes exactly as the client supplied unless told what they mean.
- Comparisons between different groups are "higher in X than in Y", not "rose" or
  "increased", unless the design is longitudinal.
- A pairwise contrast whose omnibus test fails BH adjustment is not a headline: keep it
  out of Summary and Conclusions, show its q in Results, note it as provisional in
  Standing Limitations.
- Do not claim values were "quantified" or above LLOQ unless LLOQ data were provided;
  say "a concentration was reported".
- Consistent spelling ("-ize": analyzed, normalized, homogenization).
- No Methods document as a separate deliverable; the R script is the method record.
- No change logs or version history in script comments.
- Times font (mathptmx), 11 pt, 2.2 cm margins, fancyhdr header "<Facility name>"
  left and short title right, "Page x of N" footer.
- Numbers: three significant figures for concentrations, two decimals for fold changes
  and correlations, p and q as "< 0.001" or three decimals.

## References
Only references verified in PubMed during the session, each supporting the exact claim it
is attached to. Format: Authors. Title. Journal. Year;Vol(Issue):pages. PMID. doi.
Heading "References".
