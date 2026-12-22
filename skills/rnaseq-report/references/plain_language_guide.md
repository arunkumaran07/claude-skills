# Plain language guide for lab reports

## Who reads the report
Mostly biologists: principal investigators, clinicians, postdocs and students in biology
and medicine, and the lab director. They know what a protein, peptide, gene, enzyme,
antibody, cell, tissue, plasma, serum, metabolite and amino acid are, and what a mean,
standard deviation and P value are. They are not specialists in sequencing,
genomics, statistics or bioinformatics, and they will not know every term
those fields use.

## Rules
1. Do not explain basic biology. Never write "proteins, the building blocks of cells" or
   "peptides (short chains of amino acids)". It reads as condescending.
2. Explain every field specific term the first time it appears in the body, in a short
   phrase in brackets or a clause, then list it in Table 1 (Abbreviations and technical
   terms). Use the meanings below so every report uses the same words.
3. Spell out every abbreviation at first use on the cover and again at first use in the
   body. One abbreviation, one meaning per report.
4. Prefer the plain word: "reads" before "fragments"; "not detected" before "zero count";
   "adjusted for the number of genes tested" before "multiplicity corrected"; "fold
   higher" beside every log2 fold change.
5. Say what each analysis is for before saying how it was done ("To find genes that
   respond to the treatment, ...").
6. Software names are named, not explained (DESeq2, limma, clusterProfiler); say
   in a clause what the software did.
7. Keep sentences short (about 25 words or fewer) and one idea per sentence.
8. The rules on dashes, positives only in Summary and Conclusions, and caveats in Standing
   Limitations still apply.

## Statistics in plain words
Most readers are biologists and do not want statistics jargon. The text says what was
found; how it was tested goes in Methods, figure legends, tables and the workbook. The
Summary of Findings, Key Points, Plain Language Summary and Conclusions carry no
statistics terms at all (the report gate checks this). In Results, at most one statistic
per finding, in brackets after it.

| Instead of this in the text | Write | The technical form goes in |
|---|---|---|
| log2FC = 1.2; logFC | "2.3 fold higher" | Volcano axis, tables, workbook |
| q < 0.05, FDR, BH adjusted P | "significant" (the threshold is stated once in Methods) | Methods, legends, workbook |
| P = 0.003 | Leave it out of the sentence | Tables, legends, workbook |
| DESeq2, limma voom, negative binomial, dispersion, mixed model | "We compared X with Y" | Methods |
| Shrunken fold change | Leave it out; "supported by enough reads" if needed | Methods, workbook |
| Interaction term | "the response to the treatment differed between genotypes" | Methods, tables |
| Nominal (P < 0.05 before adjustment) | "a weaker trend that did not pass the threshold" (Results only) | Tables, workbook |
| TPM, CPM, normalized count | "expression" | Figure axis, legend, workbook |
| PCA, t-SNE | "a map of overall similarity between samples" | Figure legend names the method |
| AUC = 0.85 | "ranked a case above a control 85% of the time" | Table, legend |
| Random forest, elastic net, nested cross validation, balanced accuracy, permutation | "a computer classifier assigned 41 of 48 samples to the right group when tested on samples it had not seen, well above chance" | Methods, legend, workbook |
| SD, CI | Leave out of sentences; give a range in words if needed ("between 0.7 and 0.9") | Tables, legends |
| ORA, fold enrichment, hypergeometric P | "over-represented: seen 3 times more often than expected" | Methods, enrichment table |
| Ranked enrichment, camera, GSEA | "genes of this pathway were, as a group, higher in X" | Methods, legend, table |

A statistics term that is used in Methods or a legend still goes in Table 1 with its
plain meaning below.

## Approved short meanings (copy, adapt to context, keep the meaning)

### RNA sequencing
- RNA-seq (RNA sequencing): RNA is converted to DNA copies, which are read by a sequencer;
  the number of reads from a gene reflects how much of its transcript was present.
- Bulk RNA-seq: one measurement per sample, averaged over all its cells.
- Library: the set of DNA fragments prepared from one RNA sample for sequencing.
- Read: one sequenced fragment. Paired end: both ends of each fragment are read.
- poly(A) selection / rRNA depletion: two ways to avoid sequencing ribosomal RNA, by
  capturing messenger RNA or by removing ribosomal RNA.
- Strandedness: whether the library keeps the information on which DNA strand was transcribed.
- RIN (RNA integrity number): a score from 1 (degraded) to 10 (intact) for RNA quality.
- UMI (unique molecular identifier): a random tag that allows copies of one original
  molecule to be counted once.
- Alignment or mapping: finding where in the genome each read came from.
- Annotation: the catalogue of gene positions used to assign reads to genes (for example GENCODE).
- Count: the number of reads assigned to a gene in a sample.
- Zero count: no read was assigned to the gene in that sample. It is a measurement; nothing is filled in.
- Library size or depth: the number of reads assigned to genes in a sample.
- Genes detected / genes tested: genes with at least 10 reads in at least one sample / genes with
  enough reads in enough samples to be compared (the rule is in Methods).
- Normalization: adjusting for the different number of reads per sample so that samples can be compared.
- Size factor: the number each sample's counts are divided by in that adjustment.
- Normalized count: a count after that adjustment.
- TPM (transcripts per million): each gene's share of a sample's transcripts, adjusted for gene
  length; used to describe a sample, not for testing.
- VST (variance stabilizing transformation): a log like scale used for maps and heatmaps.
- Batch: samples prepared or sequenced together. Batch effect: a difference caused by that, not by biology.

### Statistics
- t-SNE (t-distributed stochastic neighbour embedding): a two dimensional map that
  places samples with similar expression profiles next to each other. It shows which
  samples are neighbours; the distance between separate clusters has no meaning.
- Random forest: a classifier built from many decision trees, each trained on a random
  part of the samples and genes; its accuracy is always measured on samples it was
  not trained on (cross validation).
- Confusion matrix: a table of the true group of each sample against the group the
  classifier assigned.
- log2FC (log2 fold change): the difference between groups on a log2 scale; 1 means 2
  fold higher, -1 means 2 fold lower, 0.585 means 1.5 fold. Always give the fold beside it.
- DESeq2 test: a comparison made for count data that borrows information about variability
  across all genes, which makes it more reliable with few samples.
- Shrunken fold change: a fold change pulled towards zero when a gene has few reads or
  varies a lot, so that unreliable large values do not lead the list.
- Interaction (statistics): a test of whether the effect of one factor depends on another.
- q value / adjusted P (Benjamini Hochberg, BH): the P value adjusted for the number of
  genes or terms tested; q < 0.05 keeps the expected false discoveries under 5%.
- Significant: passes the stated q and fold change thresholds. Nominal: P < 0.05 before
  adjustment only; reported but not called significant.
- CV (coefficient of variation): standard deviation divided by the mean, as a
  percentage; a measure of spread relative to size.
- PCA (principal component analysis): a summary that places samples on axes that capture
  the largest differences in the whole data set; samples close together have similar
  profiles.
- Permutation: repeating an analysis after shuffling group labels to see how often
  results as strong arise by chance.
- AUC (area under the ROC curve): the chance that a randomly chosen case has a higher
  value than a randomly chosen control; 0.5 is no separation, 1 is perfect.

### Bioinformatics
- ORA (over-representation analysis): tests whether genes of a pathway or term appear
  in a list more often than expected by chance, given all genes that were
  tested (the background).
- Background (universe): the set of genes that could have made the list in this
  experiment.
- GSEA / ranked enrichment: tests whether genes of a set sit towards the top or bottom
  of the full ranking of all tested genes, without a cut off.
- Gene set / term: a named group of genes sharing a function, location or
  pathway.
- GO (Gene Ontology): a curated vocabulary of terms in three branches: biological process
  (BP, what the protein takes part in), cellular component (CC, where it is), molecular
  function (MF, what it does).
- Reactome: a curated database of human biological pathways and reactions. KEGG: a
  pathway database of metabolism and signalling. Hallmark: 50 MSigDB gene sets each
  summarizing a well defined biological state or process.
- Fold enrichment: the fraction of the list in a term divided by the fraction of the
  background in that term; 3 means three times more often than expected.
- Gene symbol / Ensembl id: the official short gene name (for example ALB) / the
  database identifier of the gene (ENSG followed by numbers).
