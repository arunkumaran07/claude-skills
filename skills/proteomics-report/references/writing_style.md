# Writing style for lab reports

Reports are written in the style of a published omics research article, with a plain
language summary in front for readers outside the field. Follow the patterns below; never copy sentences
from any paper. The example sentences here are invented. Replace this file with your own
house style if you have one.

## 1. Front matter after the contents pages (two unnumbered sections)
- `\section*{Key Points}`: exactly three bullets, one line each, each a finding with its
  number ("The pulldown recovered 150 proteins found only with the bait."). Positives only.
- `\section*{Plain Language Summary}`: one paragraph of 90 to 130 words for a reader who
  is not a proteomics or metabolomics specialist. Four moves in this order: what was
  asked and why it matters; what was measured, in how many samples; the main findings in
  everyday words with at most three numbers; what the result means and the next step.
  Sentences of 20 words or fewer. No abbreviation unless spelled out, no P or q values,
  no software names, no gene symbol without its plain name. Positives only; end with
  "Limits of this study are listed in Standing Limitations."
The cover (Summary of Findings, AI disclosure, footer) does not change.

## 2. Voice and sentences (body)
- First person plural, active voice, past tense for what was done and found:
  "We quantified ...", "We identified ...". Present tense for what a figure shows and for
  established knowledge.
- State the purpose, then the action: "To identify proteins recovered with the bait above
  background, we compared ...". This is how the "Why this was done." sentence is written.
- Body sentences may run to about 35 words when they carry counts and callouts; one idea
  per sentence. The "What it shows." sentence stays plain and under 25 words.
- Connectors used sparingly, at most one per paragraph: Notably, Interestingly,
  Additionally, Furthermore, In contrast.
- Interpretation is hedged and tied to the data with "suggesting", "supporting",
  "consistent with"; no causal verbs (drives, causes, leads to) from association data.
  A statement from the literature carries a PubMed verified reference.

## 3. Results
- Write for biologists: the finding in words, fold changes as "2.3 fold higher", no
  test names, P or q values or log2 values in sentences (they go in Methods, legends and
  tables). See "Statistics in plain words" in `plain_language_guide.md`.
- Subsection headings state the finding, not the method: "Protein A is the only high
  confidence proximal protein of bait X", not "Interaction analysis".
- The first Results subsection opens with the cohort or design in numbers: samples and
  subjects per group, and for clinical cohorts sex counts, median age and median follow up
  or survival when the files give them.
- Counts come with their denominator and percentage: "We identified 1,200 differentially
  expressed proteins (20.0% of 6,000 quantified)". Give both directions: "700 higher and
  500 lower in X".
- Every statement of a result ends with its callout: (Figure 2A), (Table 3),
  (Supplementary Table 4). No result without a callout; no figure that is not called out.
- Pathway sentences name three to five terms and the direction: "Pathway enrichment
  analysis of proteins higher in X showed enrichment of translation, mRNA splicing and
  cell cycle (Figure 4B)". Describe the list; do not claim activation.
- Vocabulary: "differentially expressed proteins"; "higher in X compared to Y" or
  "lower"; "upregulated" and "downregulated" only with the stated fold change rule;
  group sizes as "n = 11".
- A finding seen only at one level is said so: "40 of these were not differentially
  expressed at the protein level".

## 4. Methods
Methods is the one place for the statistical detail, so the Results can stay plain.
Subsections with short noun headings (Sample preparation, LC-MS/MS, Data processing,
Statistical analysis, Empty (missing) values). Software and versions named in the
sentence that uses them. The statistical analysis paragraph follows this form:
the test, the multiple testing correction, then the thresholds ("Proteins with a BH
adjusted P value < 0.05 were considered significant; proteins with a log2 fold change
> 1 were considered upregulated").

## 5. Figures and legends
Legend form: "Figure N. Title that names the finding. (A) ... (B) ... (C) ...", one
clause per panel, then the definitions: abbreviations, what points, bars and error bars
are, n per group, the test, and the significance marks used. Panels are lettered and
cited by letter in the text.

## 6. Conclusions and limitations
Conclusions follow the arc of a paper's discussion in short form: one sentence on the question,
the main findings in order of importance with their numbers, what they suggest, and the
proposed next experiment. Positives only. Standing Limitations is written as plainly as the
limitations paragraph of a paper: each limit, why it matters, and what was done about it.

## 7. What stays from the house rules
Technical terms explained at first use and listed in Table 1 (`plain_language_guide.md`);
no dashes in paragraphs; one number per concept; number formats and reference format from
`report_format.md`; group codes as supplied; "significant" only at the stated FDR.
