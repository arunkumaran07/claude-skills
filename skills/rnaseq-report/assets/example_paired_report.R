## =============================================================================
## WORKED EXAMPLE of an RNA-seq project script (public data, paired design)
## Data: Bioconductor package airway (GEO GSE52778), 4 airway smooth muscle cell lines,
## each untreated and treated with dexamethasone. Copy the STRUCTURE; every sentence, name
## and number below belongs to this data set and must be rewritten for a client project.
## Input: Rscript make_example_data.R <folder> writes counts.tsv and samples.csv.
## Run: RNA_IN=<folder with counts.tsv and samples.csv> RNA_OUT=<output folder>
##      SKILL_ASSETS=<skill>/assets Rscript example_paired_report.R
## =============================================================================
in_dir  <- Sys.getenv("RNA_IN",  "D:/path/to/project")          # client path as default
out_dir <- file.path(Sys.getenv("RNA_OUT", in_dir), "Report_output")
assets  <- Sys.getenv("SKILL_ASSETS", in_dir)
source(file.path(assets, "rnaseq_core.R")); source(file.path(assets, "report_shell.R"))
fig_dir <- file.path(out_dir, "figures"); dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
CFG <- list(A = "Dex", B = "Untreated", group = "treatment", block = "cell_line", min_count = 10, q = 0.05, fold = 1.5)
set.seed(1)

## --- Ingest: match by name, never by position ---------------------------------------
raw  <- read.delim(file.path(in_dir, "counts.tsv"), check.names = FALSE)
meta <- read.csv(file.path(in_dir, "samples.csv"), stringsAsFactors = FALSE)
stopifnot(!anyDuplicated(meta$sample), setequal(meta$sample, setdiff(names(raw), "gene_id")))
rownames(meta) <- meta$sample
meta$treatment <- factor(meta$treatment, c(CFG$B, CFG$A)); meta$cell_line <- factor(meta$cell_line)
x <- rna_from_table(raw, "gene_id", meta$sample)
suppressPackageStartupMessages(library(org.Hs.eg.db)); x <- rna_add_symbols(x, org.Hs.eg.db)

## --- Design, feature rule, model ------------------------------------------------------
design <- ~ cell_line + treatment
rna_check_design(meta, design, CFG$group, CFG$block)
f   <- rna_filter(x$counts, meta$treatment, CFG$min_count)
qc  <- rna_sample_qc(x, meta, CFG$group)
dds <- rna_fit(x, meta, design, f$keep)
res <- rna_contrast(dds, x$genes, CFG$group, CFG$A, CFG$B, CFG$q, log2(CFG$fold))
vsd <- vst(dds, blind = FALSE)
C <- cor(assay(vsd)); mean_cor <- mean(C[upper.tri(C)])

## --- Enrichment (Reactome from reactome.db; background = tested genes with a symbol) ----------
sets <- rna_sets_reactome("human")
tested <- res[!is.na(res$P), ]; uni <- unique(na.omit(tested$symbol))
ranked  <- rna_ranked(res, sets)
ora_hi  <- rna_ora(tested$symbol[tested$status == "Higher"], uni, sets)
ora_lo  <- rna_ora(tested$symbol[tested$status == "Lower"], uni, sets)

## --- Numbers: defined once, used by the text, the workbook and the gate -----------------------
n_hi <- sum(res$status == "Higher"); n_lo <- sum(res$status == "Lower")
N <- list(n_samples = ncol(x$counts), n_cell_lines = nlevels(meta$cell_line), n_genes_detected = sum(f$detected),
          n_genes_tested = nrow(tested), n_higher_DE_Dex_vs_Untreated = n_hi, n_lower_DE_Dex_vs_Untreated = n_lo)
rna_numbers(N, names(N), file.path(out_dir, "report_numbers.json"))
G <- function(s) res[match(s, res$label), ]
hl <- c(head(res$label[res$headline & res$log2FC > 0 & !is.na(res$symbol)], 6), head(res$label[res$headline & res$log2FC < 0 & !is.na(res$symbol)], 3))
up1 <- G(hl[1]); up2 <- G(hl[2]); dn1 <- G(hl[7])
zero_all <- 100 * mean(x$counts == 0); zero_tested <- 100 * mean(x$counts[f$keep, ] == 0)

## --- Figures ----------------------------------------------------------------------------
library(patchwork)
rna_save(rna_plot_depth(qc), "Fig1_depth", fig_dir, 6.5, 3.2)
pc <- rna_pca(vsd)
rna_save(rna_plot_pca(pc, "treatment", label = FALSE) + rna_plot_pca(pc, "cell_line", label = FALSE) + plot_annotation(tag_levels = "A"), "Fig2_similarity", fig_dir, 6.8, 3.6)
rna_save(rna_plot_volcano(res), "Fig3_volcano", fig_dir, 6, 4.8)
rna_save(rna_plot_heatmap(vsd, res, CFG$group, 40, CFG$block), "Fig4_heatmap", fig_dir, 6, 6.2)
rna_save(rna_plot_genes(dds, res, hl, CFG$group, CFG$block), "Fig5_headline_genes", fig_dir, 6.5, 5)
rna_save(rna_plot_terms(ranked[ranked$direction == "Higher" & ranked$q < 0.05, ], "mean_statistic", "Mean test statistic", "genes_in_set", 12), "Fig6_pathways", fig_dir, 6.8, 4.4)
rna_save(rna_plot_phist(res), "FigS1_p_values", fig_dir, 4.5, 3)

## --- Workbook ---------------------------------------------------------------------------
cols <- c("gene_id", "symbol", "label", "mean_A", "mean_B", "baseMean", "log2FC", "lfcSE", "stat", "P", "q", "log2FC_shrunk", "fold", "status", "headline")
readme <- data.frame(Item = c("DE_Dex_vs_Untreated", cols, "Ranked_Reactome", "ORA_higher, ORA_lower", "Sample_QC"),
  Meaning = c("All tested genes, Dex against Untreated, paired by cell line", "Ensembl gene id", "Gene symbol", "Name used in the report", "Mean normalized count, Dex", "Mean normalized count, Untreated",
    "Mean normalized count, all samples", "log2 fold change; above 0 means higher in Dex", "Standard error of log2FC", "Test statistic", "P value (empty: not tested because of one extreme count)", "P value adjusted for the number of genes (Benjamini Hochberg)",
    "log2 fold change pulled towards 0 when evidence is weak (ashr)", "Size of the change without its direction", "Higher or Lower: q < 0.05 and at least 1.5 fold", "TRUE when log2FC_shrunk also reaches 1.5 fold",
    "Reactome pathways, every tested gene ranked (limma cameraPR)", sprintf("Over-representation, background %s tested genes found in Reactome", if (nrow(ora_hi)) big(ora_hi$background[1]) else "of"), "Reads, genes detected and quality measures per sample"))
rna_workbook(list(DE_Dex_vs_Untreated = res[cols], Ranked_Reactome = ranked, ORA_higher = ora_hi, ORA_lower = ora_lo, Sample_QC = qc), readme, file.path(out_dir, "Example_Results.xlsx"))
writeLines(capture.output(sessionInfo()), file.path(out_dir, "sessionInfo.txt"))

## --- Report -------------------------------------------------------------------------------
v <- function(p) as.character(packageVersion(p))
gt <- function(s) sprintf("*%s*", s)
## Contributions wording and lab name: from references/lab_profile.md, or RNA_PROFILE
pf <- readLines(Sys.getenv("RNA_PROFILE", file.path(assets, "..", "references", "lab_profile.md")), warn = FALSE)
pf_get <- function(k) { l <- grep(paste0("^- ", k), pf, value = TRUE); if (length(l)) trimws(sub("^[^:]*:", "", l[1])) else "" }
profile <- c(lab = pf_get("Lab name"), analysis = pf_get("Sentence on data analysis"), supervision = pf_get("Sentence on supervision"))
if (any(profile == "")) message("Lab profile is not filled in: the cover shows blanks and the gate will fail until it is.")
cover <- list(
  lab = if (nzchar(profile[["lab"]])) profile[["lab"]] else "Example Lab",
  title = "Transcriptional Response of Airway Smooth Muscle Cells to Dexamethasone", pi = "Public example data (GSE52778)",
  subtitle = "Bulk ribonucleic acid sequencing (RNA-seq) of four human airway smooth muscle cell lines, untreated and treated with dexamethasone (Dex)",
  contributions = paste("This example reanalyses public data from GEO accession GSE52778. RNA preparation and sequencing were performed by the authors of the original study.",
    profile[["analysis"]], profile[["supervision"]]),
  summary = paste0(sprintf("We compared %d samples from %d cell lines, each measured untreated and after Dex. Of %s genes detected, %s had enough reads to be compared. Treatment changed %s genes: %s were higher and %s were lower in treated cells. ",
      N$n_samples, N$n_cell_lines, big(N$n_genes_detected), big(N$n_genes_tested), big(n_hi + n_lo), big(n_hi), big(n_lo)),
    sprintf("%s was %s and %s was %s, while %s was %s, and all four cell lines responded in the same direction.", gt(up1$label), fold_txt(up1$log2FC), gt(up2$label), fold_txt(up2$log2FC), gt(dn1$label), fold_txt(dn1$log2FC))),
  materials = sprintf("%d RNA samples | %d cell lines | %s genes detected (%s tested)", N$n_samples, N$n_cell_lines, big(N$n_genes_detected), big(N$n_genes_tested)),
  dataset = "airway counts", header_right = "Dexamethasone response, airway smooth muscle")
nc <- counts(dds, normalized = TRUE)
same_dir <- vapply(c(up1$gene_id, up2$gene_id, dn1$gene_id), function(g) { d <- tapply(seq_len(ncol(nc)), meta$cell_line, function(i) diff(log2(nc[g, i][order(meta$treatment[i])] + 1))); length(unique(sign(d))) == 1 }, TRUE)
stopifnot(same_dir)                                              # the cover sentence is checked, not assumed
top_tab <- function(d) data.frame(Gene = d$label, `Mean, Dex` = big(round(d$mean_A)), `Mean, Untreated` = big(round(d$mean_B)), `log2 fold change` = sprintf("%.2f", d$log2FC), Fold = sprintf("%.1f %s", d$fold, ifelse(d$log2FC > 0, "higher", "lower")), q = p_txt(d$q), check.names = FALSE)
abbr <- data.frame(Term = c("AI", "Dex", "RNA-seq", "Count", "Genes detected", "Genes tested", "Normalized count", "log2 fold change", "q", "Significant", "PC", "Reactome"),
  Meaning = c("Artificial intelligence", "Dexamethasone, the treatment", "Sequencing of RNA to measure how much transcript each gene makes", "Number of reads assigned to a gene in a sample",
   "At least 10 reads in at least one sample", sprintf("At least 10 reads in at least %d samples", f$k), "Count adjusted for the number of reads per sample", "Difference on a log2 scale; 1 means 2 fold higher", "P value adjusted for the number of genes tested",
   "q below 0.05 and at least 1.5 fold", "Principal component, an axis of the similarity map", "Curated database of human biological pathways"))
body <- r"---[
\section*{Key Points}

- Dex changed the expression of `r big(n_hi + n_lo)` of `r big(N$n_genes_tested)` genes compared.
- `r gt(up1$label)` was `r fold_txt(up1$log2FC)` in treated cells.
- `r gt(dn1$label)` was `r fold_txt(dn1$log2FC)` in treated cells.

\section*{Plain Language Summary}

Dexamethasone is a medicine that calms inflammation in the airways. We asked which genes it switches up or down in the muscle cells around the airways. We read the active genes in cells from `r N$n_cell_lines` cell lines, each with and without the medicine. The medicine changed the activity of `r big(n_hi + n_lo)` genes. Some rose and others fell, and the strongest changes were seen in every cell line. This gives a list of genes that may explain how the medicine acts in the airway. A useful next step is to test the leading genes one at a time in the laboratory. Limits of this study are listed in Standing Limitations.

# Study Overview

This example asks how airway smooth muscle cells respond to dexamethasone (Dex). Each cell line was measured with and without treatment, so every comparison is made within a cell line (Table \ref{tab:samples}). Terms are explained in Table \ref{tab:abbr}.

`r report_table(abbr, "Abbreviations and technical terms", label = "abbr")`

`r report_table(data.frame(Treatment = levels(meta$treatment), Received = as.vector(table(meta$treatment)), Excluded = 0, Analysed = as.vector(table(meta$treatment))), "Sample accounting", label = "samples")`

# Materials and Methods

## Read processing and quantification

Gene counts were taken from the Bioconductor package airway (GEO accession GSE52778).

## Statistical analysis

To find genes that respond to treatment, we compared treated with untreated cells using DESeq2 `r v("DESeq2")`, with cell line and treatment in the model. P values were adjusted for the number of genes tested (Benjamini Hochberg). Genes with an adjusted P value (q) below `r CFG$q` and a change of at least `r CFG$fold` fold were considered significant. To find pathways, all tested genes were ranked by their test statistic and Reactome pathways were tested with limma `r v("limma")` (cameraPR). Analyses used `r R.version.string`.

## Zero and low counts

A zero means that no read was assigned to a gene in a sample. Zeros made up `r sprintf("%.1f", zero_all)`% of all values and `r sprintf("%.1f", zero_tested)`% of values in the tested genes. They were analysed as measured and nothing was filled in. A gene was tested when it had at least `r f$min_count` reads in at least `r f$k` samples. `r if (sum(f$keep) == N$n_genes_tested) "All genes that passed this rule could be tested." else paste(big(sum(f$keep) - N$n_genes_tested), "genes that passed this rule had no P value because of one extreme count.")`

# Results

## All samples were sequenced to a similar depth

**Why this was done.** Samples with few reads can look different for technical reasons. We obtained `r min(qc$reads_assigned_million)` to `r max(qc$reads_assigned_million)` million assigned reads per sample and detected `r big(min(qc$genes_detected))` to `r big(max(qc$genes_detected))` genes (Figure \ref{fig:depth}). **What it shows.** Every sample could be used.

![\label{fig:depth}Reads and genes per sample. Bars show reads assigned to genes and genes with at least 10 reads.](Fig1_depth.pdf)

## Treatment and cell line both shape expression

**Why this was done.** To see the main differences between samples, we placed them on a map of overall similarity. Samples separated by treatment and by cell line (Figure \ref{fig:pca}A and B). **What it shows.** Comparing within each cell line is the right approach.

![\label{fig:pca}Similarity of samples. (A) Coloured by treatment. (B) Coloured by cell line. Principal component (PC) analysis of the 500 most variable genes; n = 4 per treatment.](Fig2_similarity.pdf)

## Dex changed `r big(n_hi + n_lo)` genes

**Why this was done.** To find genes that respond to Dex, we compared treated with untreated cells. We identified `r big(n_hi + n_lo)` differentially expressed genes (`r sprintf("%.1f", 100 * (n_hi + n_lo) / N$n_genes_tested)`% of `r big(N$n_genes_tested)` tested): `r big(n_hi)` higher and `r big(n_lo)` lower in treated cells (Figure \ref{fig:volcano}, Table \ref{tab:top}). The same direction was seen in all cell lines for the leading genes (Figures \ref{fig:heat} and \ref{fig:genes}). **What it shows.** Treatment has a broad effect that repeats across cell lines.

![\label{fig:volcano}Genes that differ between Dex and Untreated. Coloured points have q < 0.05 and at least 1.5 fold change; labels mark the leading genes. n = 4 per group, paired by cell line.](Fig3_volcano.pdf)

`r report_table(top_tab(G(hl)), "Leading genes, Dex compared with Untreated (mean normalized counts)", "Leading genes", label = "top")`

![\label{fig:heat}Forty leading genes. Colour shows expression relative to the gene's mean; differences between cell lines were removed for display only.](Fig4_heatmap.pdf)

![\label{fig:genes}Expression of leading genes in every sample. Lines join samples of one cell line.](Fig5_headline_genes.pdf)

## Pathways higher in treated cells

**Why this was done.** To see which processes the genes share, we tested Reactome pathways using all genes. We found `r big(sum(ranked$q < 0.05 & ranked$direction == "Higher"))` pathways whose genes were, as a group, higher in treated cells (Figure \ref{fig:path}). **What it shows.** The response is spread over related groups of genes.

![\label{fig:path}Reactome pathways higher in treated cells. Background: `r big(length(uni))` tested genes with a symbol.](Fig6_pathways.pdf)

# Conclusions

Dex changed the expression of `r big(n_hi + n_lo)` genes, led by `r gt(up1$label)` and `r gt(up2$label)`, in all four cell lines. These genes are candidates for follow up experiments.

# Standing Limitations

Four cell lines give limited power for small changes. Transcripts were measured, not proteins. Library preparation details are not part of the example files.

# References

1. Love MI, Huber W, Anders S. Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2. Genome Biol. 2014;15(12):550. PMID 25516281. doi:10.1186/s13059-014-0550-8
]---"
writeLines(body, file.path(out_dir, "report_body.Rmd"))
render_report(cover, body, figures = list.files(fig_dir, "\\.pdf$", full.names = TRUE), out_dir = out_dir, out_file = "Example_Report.pdf")
