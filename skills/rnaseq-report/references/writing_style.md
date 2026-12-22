# Writing style for lab reports

Reports are written in the style of a published omics research article, with a plain
language summary in front for readers outside the field. Follow the patterns below; never copy sentences
from any paper. The example sentences here are invented. Replace this file with your own
house style if you have one.

## 1. Front matter after the contents pages (two unnumbered sections)
- `\section*{Key Points}`: exactly three bullets, one line each, each a finding with its
  number ("312 genes were higher and 198 lower in knockout than in wild type cells."). Positives only.
- `\section*{Plain Language Summary}`: one paragraph of 90 to 130 words for a reader who
  is not a genomics specialist. Four moves in this order: what was
  asked and why it matters; what was measured, in how many samples; the main findings in
  everyday words with at most three numbers; what the result means and the next step.
  Sentences of 20 words or fewer. No abbreviation unless spelled out, no P or q values,
  no software names, no gene symbol without its plain name. Positives only; end with
  "Limits of this study are listed in Standing Limitations."
The cover (Summary of Findings, AI disclosure, footer) does not change.

## 2. Voice and sentences (body)
- First person plural, active voice, past tense for what was done and found:
  "We sequenced ...", "We identified ...". Present tense for what a figure shows and for
  established knowledge.
- State the purpose, then the action: "To find genes that respond to
  the treatment, we compared ...". This is how the "Why this was done." sentence is written.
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
- Subsection headings state the finding, not the method: "Interferon response
  genes are higher in knockout cells", not "Differential expression analysis".
- The first Results subsection opens with the cohort or design in numbers: samples and
  subjects per group, and for clinical cohorts sex counts, median age and median follow up
  or survival when the files give them.
- Counts come with their denominator and percentage: "We identified 1,204 differentially
  expressed genes (7.6% of 15,842 tested)". Give both directions: "102 higher and
  116 lower in X".
- Every statement of a result ends with its callout: (Figure 2A), (Table 3),
  (Supplementary Table 4). No result without a callout; no figure that is not called out.
- Pathway sentences name three to five terms and the direction: "Pathway enrichment
  analysis of genes higher in X showed enrichment of translation, mRNA splicing and
  cell cycle (Figure 4B)". Describe the list; do not claim activation.
- Vocabulary: "differentially expressed genes"; gene symbols in italics in text
  (`*DUSP1*`), proteins upright; "transcript level" or "expression", never "protein level";
  "higher in X compared to Y" or
  "lower"; "upregulated" and "downregulated" only with the stated fold change rule;
  group sizes as "n = 11".
- When matched proteomics exist, say at which level a finding holds: "80 of these genes did
  not differ at the protein level".

## 4. Methods
Methods is the one place for the statistical detail, so the Results can stay plain.
Subsections with short noun headings (RNA extraction and library preparation, Sequencing,
Read processing and quantification, Statistical analysis, Zero and low counts). Software and versions named in the
sentence that uses them. The statistical analysis paragraph follows the paper's form:
the test, the multiple testing correction, then the thresholds ("Genes with a BH
adjusted P value < 0.05 and a change of at least 1.5 fold were considered significant").

## 5. Figures and legends
Legend form: "Figure N. Title that names the finding. (A) ... (B) ... (C) ...", one
clause per panel, then the definitions: abbreviations, what points, bars and error bars
are, n per group, the test, and the significance marks used. Panels are lettered and
cited by letter in the text.

## 6. Conclusions and limitations
Conclusions follow the paper's discussion arc in short form: one sentence on the question,
the main findings in order of importance with their numbers, what they suggest, and the
proposed next experiment. Positives only. Standing Limitations is written as plainly as the
paper's own limitations paragraph: each limit, why it matters, and what was done about it.

## 7. What stays from the house rules
Technical terms explained at first use and listed in Table 1 (`plain_language_guide.md`);
no dashes in paragraphs; one number per concept; number formats and reference format from
`report_format.md`; group codes as supplied; "significant" only at the stated FDR.
