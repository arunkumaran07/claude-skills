# Bulk RNA-seq analysis decision guide

## 1. Ingest: find the raw counts
| Source | File | How to read it |
|---|---|---|
| nf-core/rnaseq (Salmon) | `star_salmon/salmon.merged.gene_counts.tsv` with `salmon.merged.gene_lengths.tsv`, or the per sample `quant.sf` files | best: `rna_from_tximport()` on `quant.sf` with the pipeline's `tx2gene`, which carries the gene length offset; next best: `salmon.merged.gene_counts_length_scaled.tsv` as a plain count table. The plain `gene_counts` table without lengths only for 3' tag libraries |
| nf-core/rnaseq (RSEM), RSEM | `*.genes.results` | `rna_from_tximport(type = "rsem")` (uses `expected_count` and effective length) |
| featureCounts | table with Geneid, Chr, Start, End, Strand, Length | `rna_from_featurecounts()` |
| STAR | `*ReadsPerGene.out.tab`, one per sample | `rna_from_star(strand = 2, 3 or 4)`: 2 unstranded, 3 forward, 4 reverse. Compare the column totals with the library kit in the method document |
| HTSeq | one file per sample | `rna_from_htseq()`; the rows that start with `__` are dropped |
| Client Excel or csv | one row per gene | `rna_from_table()`; when the gene symbol is the id column it is used as the symbol too; ask for the original text file if gene names were turned into dates |

- **Only counts are tested.** TPM, FPKM, RPKM, CPM and "normalized counts" never enter the
  model; TPM and RPKM are relative within a sample and are not a safe basis for comparing
  samples (Zhao et al. 2020, PMID 32284352). If only such values exist, ask for the counts. If they cannot
  be had, stop: a limma analysis of log2(TPM + 1) is a fallback that the user must approve, and
  the report says so in Standing Limitations.
- **FASTQ or BAM only**: section 1a.
- Two or more lanes or sequencing runs of the same library are technical replicates: add
  their counts (`collapseReplicates`) after checking that they agree; they are never n.
- Genome build and annotation (for example GRCh38, GENCODE v44) go in Methods. Matrices
  built with different annotations are not merged.

## 1a. When only FASTQ files exist
Reads are not aligned in the chat workspace. Human FASTQ and BAM files hold the donor's
genotype, so they stay on institutional storage and are never staged or uploaded.
1. Write `samplesheet.csv` (sample, fastq_1, fastq_2, strandedness = auto) and the command
   for nf-core/rnaseq with a pinned release (`-r`), the genome, the annotation and
   `--aligner star_salmon`, for the user to run on a compute cluster or a workstation. The
   `nextflow-development` skill (bio-research plugin) helps when it is installed.
2. Ask for these outputs back: the `quant.sf` files or the merged gene tables with
   lengths, `tx2gene`, and the MultiQC report with its data folder.
3. Continue from section 1. References: nf-core (Ewels et al. 2020, PMID 32055031), STAR
   (Dobin et al. 2013, PMID 23104886), Salmon (Patro et al. 2017, PMID 28263959),
   tximport (Soneson et al. 2015, PMID 26925227), featureCounts (Liao et al. 2014, PMID
   24227677), RSEM (Li and Dewey 2011, PMID 21816040), MultiQC (Ewels et al. 2016, PMID
   27312411). Cite only the tools this project used.

## 1b. Library type decides what the counts mean
Take it from the method document; ask when it is missing.
| Library | Consequence |
|---|---|
| poly(A) selected | mature mRNA; many non coding and histone genes are not captured; sensitive to degraded RNA |
| rRNA depleted (total RNA) | more intronic reads and non coding RNA; report the rRNA share left |
| 3' tag (QuantSeq, BRB-seq and similar) | reads do not scale with gene length: no length offset; 2 to 10 million reads can be enough |
| UMI based | counts must be the deduplicated ones |
| Blood | haemoglobin share per sample; say whether globin was depleted |
| FFPE or low RIN | degradation can track the group: report RIN or DV200 by group |
Never pool two library types in one comparison.
Single cell, small RNA, long read isoform and splicing data are outside this skill: say so.

## 2. QC (always)
- Per sample: reads assigned, genes detected, share of mitochondrial, haemoglobin and rRNA
  reads, share of the largest gene, and from MultiQC the mapping rate, duplication,
  strandedness and gene body coverage when supplied (RSeQC, Wang et al. 2012, PMID 22743226).
- Test each against the group: a QC measure that differs between groups is a confounder.
- PCA and sample to sample correlation on variance stabilized values (`vst`), coloured by
  group and by batch. Technical variables that follow PC1 or PC2 are named.
- Identity: XIST and Y chromosome genes against the recorded sex; the knocked out,
  silenced or overexpressed gene in its own samples (a knockout can still make transcript:
  report it, do not call the model failed); paired samples should sit near each other.
- Outliers: flagged by depth, genes detected and correlation; excluded only by a stated
  rule, listed in the accounting table, and the main result is shown with and without them.

## 3. Feature rule (one tested set, one number)
Default: at least 10 reads in at least k samples, k = the number of samples in the smallest
design cell (above 10 samples: 10 plus 70% of the rest). It uses no group label, so it does
not favour a direction. "Detected" = at least 10 reads in at least one sample.
DESeq2's own filter is switched off (`independentFiltering = FALSE`): it would leave some
genes with a P value and no q, and give each comparison its own number of tested genes. Genes without a P value (one extreme count, Cook's
distance) are counted and listed as "not tested".

## 4. Zero counts
A zero means that no read was assigned to that gene in that sample. It is a measurement,
unlike an empty cell in proteomics: nothing is imputed, and zeros go into the model as
zeros. A gene seen in one group only is tested like any other; its fold change has no
finite true value, so report the shrunken estimate and the counts per sample, and write
"detected only in X" instead of a fold.

## 5. Normalization
DESeq2 median of ratios size factors, or edgeR TMM for limma voom. Both assume that most
genes do not change. Look for a break of that assumption (global shut down of
transcription, MYC amplification, very different cell types, an M versus A cloud that is off
centre) and say so; only spike-ins or cell counts can then recover absolute change.

## 6. Models
| Design | Primary model | Notes |
|---|---|---|
| Independent groups | DESeq2 (Love et al. 2014, PMID 25516281), `~ batch + group` | covariates only when they vary inside groups |
| Paired or matched (before and after, tumour and normal of one person, one cell line treated and untreated) | DESeq2, `~ subject + condition` | subject as a fixed effect; never drop the pairing |
| Subject level variable with several samples per subject | one value per subject (sum technical, or one tissue per model), or limma voom (Law et al. 2014, PMID 24485249) with a random subject effect: `duplicateCorrelation` or dream (Hoffman and Roussos 2021, PMID 32730587) | the subject is the unit; samples are not n |
| Two factors (genotype and treatment) | `~ genotype + treatment + genotype:treatment` | "the effect differs" needs the interaction term, never a comparison of two gene lists: `rna_contrast(effect = "genotypeKO.treatmentDrug", label = "...")`. Effect inside the second genotype: `effect = list(c("treatment_Drug_vs_Vehicle", "genotypeKO.treatmentDrug"))`. A versus B is refused for this design |
| Time course | likelihood ratio test for any change over time, then stated contrasts; interaction for group by time | a line plot per headline gene |
| Continuous exposure (dose, age, score) | DESeq2 with the scaled variable, or limma voom | fix the transform before looking at the results |
| Several tissues of the same animals | one model per tissue; compare fold changes across tissues | tissue never pooled as replicates |
| Large human cohort (more than about 50 samples) | DESeq2 or limma voom with known covariates | section 6a |

Default thresholds, as in the proteomics reports: BH q < 0.05 and at least 1.5 fold
(|log2FC| >= 0.585), unless the project asks for 2 fold. Both act on the unshrunken estimate,
which is the one that is tested. The shrunken fold change (ashr, or apeglm, Zhu et al. 2019,
PMID 30395178) stands beside it: a headline gene must pass 1.5 fold on both, because genes with
few reads give large, unreliable fold changes.
Always plot the P value histogram: flat with a peak near 0 is healthy; a peak near 1 or a hill
in the middle means a missing covariate, a batch effect or a wrong model.

**Normal or control group (house rule).** Whenever the study holds a normal or
control group (healthy or non-neoplastic tissue, wild type, untreated, vehicle, non-targeting
guide), every other group is compared with it, and the group the project is named for against
that control is the primary comparison unless the user or the PI names another. Never guess which
group is the control from its code.

### 6a. Large human cohorts
One paper reported that DESeq2 and edgeR let through too many false positives in population
sized data and recommended the Wilcoxon rank sum test (Li et al. 2022, PMID 35292087). The
claim is disputed in the same journal (correspondence and reply, Genome Biology, October 2024,
doi 10.1186/s13059-024-03231-9 and 10.1186/s13059-024-03232-8), and an author correction
appeared in December 2026 (PMID 43127622). Read those before citing it. So: keep the model with covariates as primary, run
`rna_permutation()` to see how many genes pass when the labels are shuffled (the real split and its mirror
image are left out), and give the
Wilcoxon test on normalized values as a sensitivity result. If shuffled labels give more
than a handful of genes, look for an outlier or missing covariate before reporting any.

## 7. Batch
- Subjects and batches written as numbers (donor 1, 2, 3) must be `factor()`: as numbers they are fitted as a
  slope and the pairing is lost without an error. `rna_check_design()` stops on them; name real measurements
  such as age in `continuous`.
- Build the batch by group table first (RNA extraction day, library preparation, flow cell).
- Every batch holds every group: put batch in the design formula.
- Partly unbalanced: batch in the design, stated in Standing Limitations. Correcting the
  matrix first and testing it afterwards gives false confidence (Nygaard et al. 2016, PMID 26272994).
- Batch equals group: no model can separate them. Stop, write the memo.
- Corrected values (`limma::removeBatchEffect` on vst values) are for PCA and heatmaps only, and the
  legend says so. ComBat-seq (Zhang et al. 2020, PMID 33015620) only when a downstream tool cannot take a
  covariate.
- Unknown variation: RUVSeq (Risso et al. 2014, PMID 25150836) or sva factors are a sensitivity analysis; check that
  the factors do not follow the group.

## 8. Replicates
- 1 per group: no test. Describe normalized values only, and say why.
- 2 per group: exploratory.
- 3 to 5: standard, and it misses many smaller changes. In a yeast experiment with 48
  replicates, three replicates found 20% to 40% of the genes found with the full set, and the authors
  advise at least six (Schurch et al. 2016, PMID 27022035). Put this in Standing Limitations; never write
  that a gene "does not change" because it was not significant.
- Wells of one culture, or pieces of one tissue, are not biological replicates. For cell lines
  state what n is (independent experiments, clones or wells).

## 9. Machine learning (large studies only, exploratory)
Only with more than 20 samples in clearly annotated groups and an aim of classification,
a biomarker panel or prediction. Rules: `expert_review.md` section D. Filtering, normalization,
gene selection and tuning are all learned inside the training folds.

## 10. Standard figure set
All studies: sample accounting, depth and genes detected, PCA by group (and batch), sample
correlation, P value histograms (supplement), volcano per primary comparison, heatmap of the
headline genes, normalized counts of 6 to 12 headline or client named genes with every sample
shown, enrichment dot plots. More than 20 samples: add t-SNE coloured by group and by batch
(perplexity below (n - 1) / 3, seed and input stated; Kobak and Berens 2019, PMID 31780648).
Three or more comparisons: an UpSet plot of the overlap, never a Venn of more than three sets.

## 11. Extras, only when the aim asks for them
- **Matched proteomics (when the folder has them).** Compare log2 fold changes gene by gene for the genes
  measured in both, give the number shared and the correlation, and show the genes that change
  in one layer only. RNA and protein levels are different measurements: disagreement is
  not an error. Match by gene symbol and accession, never by position. Full integration is a separate project.
- **Cell composition.** In tissue, a change can come from a different mix of cells. Check
  marker genes of the main cell types; deconvolution only with a suitable reference, labelled
  an estimate.
- **Transcription factor or pathway activity scores**: exploratory, method and database stated.
- **Clinical data**: table in `expert_review.md` section C.
