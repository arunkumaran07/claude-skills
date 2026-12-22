## =============================================================================
## Bulk RNA-seq core functions (sourced by each project script)
## Raw gene counts in, one tested gene set, one DESeq2 fit per design.
##
## Rules built in, so that they cannot be forgotten:
##   * the model gets raw counts (or tximport objects), never TPM, FPKM or logged values
##   * gene labels are never merged or renamed with make.unique()
##   * one feature rule gives one tested set; DESeq2 independent filtering is switched
##     off so that the number of tested genes is the same in every sentence and table
##   * a design in which batch and group cannot be separated stops the script
##   * zero counts stay zero; nothing is imputed
## Keep this file ASCII only.
## =============================================================================

suppressPackageStartupMessages({
  library(DESeq2); library(ggplot2)
})

RNA_COL <- c(Higher = "#B2182B", Lower = "#2166AC", Other = "grey75")
RNA_PAL <- c("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9",
             "#000000", "#999999")
## More than 8 levels (paired studies with many subjects) need more colours than the palette has
rna_colours <- function(x) { n <- nlevels(factor(x)); if (n <= length(RNA_PAL)) RNA_PAL[seq_len(n)] else scales::hue_pal()(n) }
rna_theme <- function(base = 10) theme_bw(base_size = base) +
  theme(panel.grid.minor = element_blank(), legend.position = "bottom",
        plot.title = element_text(size = base, face = "bold"))

## --- Ingest -----------------------------------------------------------------------
## Label: the symbol when it is unique, otherwise "SYMBOL (gene id)"; the id when there
## is no symbol. Ensembl versions are removed from the id copy used for mapping only.
rna_labels <- function(gene_id, symbol = NULL) {
  gene_id <- as.character(gene_id)
  if (is.null(symbol)) symbol <- rep(NA_character_, length(gene_id))
  symbol <- trimws(as.character(symbol)); symbol[!is.na(symbol) & symbol == ""] <- NA
  dup <- !is.na(symbol) & symbol %in% symbol[duplicated(symbol) & !is.na(symbol)]
  label <- ifelse(is.na(symbol), gene_id,
                  ifelse(dup, paste0(symbol, " (", gene_id, ")"), symbol))
  stopifnot("labels are not unique: gene ids are duplicated" = !anyDuplicated(label))
  data.frame(gene_id = gene_id,
             ensembl = ifelse(grepl("^ENS", gene_id), sub("\\.[0-9]+(_PAR_Y)?$", "", gene_id), NA),
             symbol = symbol, label = label, stringsAsFactors = FALSE)
}

rna_id_type <- function(id) if (mean(grepl("^ENS[A-Z]*G[0-9]", id)) > 0.5) "ENSEMBL" else if (mean(grepl("^[0-9]+$", id)) > 0.5) "ENTREZID" else "SYMBOL"

## Number of comment lines at the top of a file. Later "#" signs belong to the data ("Mouse #1").
rna_skip <- function(path) { l <- readLines(path, n = 100, warn = FALSE); sum(cumprod(startsWith(l, "#"))) }

rna_check_counts <- function(m) {
  stopifnot("counts hold empty cells" = !anyNA(m), "negative counts" = all(m >= 0))
  cs <- colSums(m)
  if (all(abs(cs - 1e6) < 5e3)) stop("Every column sums to 1,000,000: this is TPM or CPM, not raw counts.")
  if (max(m) < 50) stop("Largest value is below 50: this looks log transformed, not raw counts.")
  frac <- mean(m != round(m))
  if (frac > 0) message(sprintf("%.1f%% of values are not whole numbers (expected for Salmon or RSEM estimated counts); rounded.", 100 * frac))
  invisible(TRUE)
}

## One table with genes in rows. sample_cols = the columns that hold samples, named or not.
rna_from_table <- function(df, id_col, sample_cols, symbol_col = NULL) {
  m <- as.matrix(df[, sample_cols, drop = FALSE])
  storage.mode(m) <- "double"
  rna_check_counts(m)
  id <- trimws(as.character(df[[id_col]]))
  sym <- if (!is.null(symbol_col)) df[[symbol_col]] else if (rna_id_type(id) == "SYMBOL") id
  genes <- rna_labels(id, sym)
  rownames(m) <- genes$gene_id
  list(counts = round(m), genes = genes, txi = NULL)
}

## featureCounts output (skips the comment line, drops Chr Start End Strand Length)
rna_from_featurecounts <- function(path) {
  df <- read.delim(path, skip = rna_skip(path), check.names = FALSE)
  extra <- c("Geneid", "Chr", "Start", "End", "Strand", "Length", "gene_name", "gene_type", "gene_biotype")
  out <- rna_from_table(df, "Geneid", setdiff(names(df), extra),
                        if ("gene_name" %in% names(df)) "gene_name")
  full <- colnames(out$counts)
  nm <- sub("([._](sorted|markdup|dedup|umi_dedup|Aligned.*)|Aligned.*)*\\.bam$", "", basename(full))
  if (any(nm == "") || anyDuplicated(nm)) nm <- basename(dirname(full))      # one folder per sample
  if (any(nm %in% c("", ".")) || anyDuplicated(nm)) stop("Sample names cannot be read from the BAM paths: rename the columns.")
  colnames(out$counts) <- nm
  out$length <- setNames(df$Length, df$Geneid)
  out
}

## STAR ReadsPerGene.out.tab files. strand: 2 unstranded, 3 forward, 4 reverse.
## The column with the highest assigned total is NOT chosen silently: pass the library type.
rna_from_star <- function(files, strand) {
  stopifnot(strand %in% 2:4, !is.null(names(files)))
  l <- lapply(files, read.delim, header = FALSE)
  ids <- l[[1]][[1]]; stopifnot(all(vapply(l, function(x) identical(x[[1]], ids), TRUE)))
  tot <- vapply(l, function(x) colSums(x[!grepl("^N_", ids), 2:4]), numeric(3))
  message("Assigned reads by strand column (rows 2, 3, 4):"); print(tot)
  keep <- !grepl("^N_", ids)
  m <- vapply(l, function(x) as.numeric(x[[strand]]), numeric(length(ids)))[keep, , drop = FALSE]
  rownames(m) <- ids[keep]; rna_check_counts(m)
  list(counts = m, genes = rna_labels(ids[keep]), txi = NULL)
}

## HTSeq files, one per sample, no header; the summary rows that start with __ are dropped
rna_from_htseq <- function(files) {
  stopifnot(!is.null(names(files)))
  l <- lapply(files, read.delim, header = FALSE); ids <- l[[1]][[1]]
  stopifnot("the files list different genes" = all(vapply(l, function(x) identical(x[[1]], ids), TRUE)))
  keep <- !startsWith(ids, "__")
  m <- vapply(l, function(x) as.numeric(x[[ncol(x)]]), numeric(length(ids)))[keep, , drop = FALSE]
  rownames(m) <- ids[keep]; rna_check_counts(m)
  list(counts = m, genes = rna_labels(ids[keep], if (rna_id_type(ids[keep]) == "SYMBOL") ids[keep]), txi = NULL)
}

## Salmon quant.sf or RSEM genes.results through tximport (keeps the gene length offset)
rna_from_tximport <- function(files, type, tx2gene = NULL, symbols = NULL) {
  if (type != "rsem") {
    tx <- read.delim(files[1])[[1]]
    ok <- mean(tx %in% tx2gene[[1]])
    if (ok < 0.9) stop(sprintf("tx2gene covers only %.0f%% of the transcripts: use the tx2gene file made with the same annotation (check version suffixes).", 100 * ok))
  }
  txi <- if (type == "rsem") tximport::tximport(files, type = "rsem", txIn = FALSE, txOut = FALSE)
         else tximport::tximport(files, type = type, tx2gene = tx2gene)
  txi$length[txi$length == 0] <- 1
  id <- rownames(txi$counts)
  list(counts = round(txi$counts), genes = rna_labels(id, if (is.null(symbols)) NULL else symbols[id]), txi = txi)
}

rna_add_symbols <- function(x, orgdb) {
  key <- ifelse(is.na(x$genes$ensembl), x$genes$gene_id, x$genes$ensembl)
  type <- rna_id_type(key)
  if (type == "SYMBOL") { x$genes <- rna_labels(x$genes$gene_id, x$genes$gene_id); return(x) }
  s <- suppressMessages(AnnotationDbi::mapIds(orgdb, key, "SYMBOL", type, multiVals = "first"))
  x$genes <- rna_labels(x$genes$gene_id, unname(s)); x
}

## --- Design checks ----------------------------------------------------------------
## Subjects or batches written as numbers would be fitted as a slope, which silently loses the
## pairing. Whole number columns in the design must be factor(); name true measurements in `continuous`.
rna_check_design <- function(meta, design, group, batch = NULL, continuous = NULL) {
  meta <- droplevels(as.data.frame(meta))
  for (v in all.vars(design)) if (is.numeric(meta[[v]]) && !v %in% continuous &&
      (v %in% c(group, batch) || all(meta[[v]] == round(meta[[v]]), na.rm = TRUE)))
    stop(sprintf("%s holds numbers: use factor(%s) for subjects, batches or groups, or continuous = \"%s\" for a measurement such as age.", v, v, v))
  mm <- model.matrix(design, meta)
  if (nrow(mm) < nrow(meta)) stop("Empty cells in a design variable.")
  if (qr(mm)$rank < ncol(mm))
    stop("The design is not full rank: group cannot be separated from another variable (confounded). Stop and ask.")
  if (nrow(mm) - ncol(mm) < 1) stop("No residual degrees of freedom: there is no replication to test with.")
  if (!is.null(batch)) print(table(group = meta[[group]], batch = meta[[batch]]))
  invisible(nrow(mm) - ncol(mm))
}

## Feature rule: at least min_count reads in at least k samples, k = size of the smallest
## design cell (70% of the part above 10 when that cell is large).
rna_filter <- function(counts, cell, min_count = 10) {
  n <- min(table(droplevels(factor(cell))))
  k <- if (n > 10) ceiling(10 + 0.7 * (n - 10)) else n
  list(keep = rowSums(counts >= min_count) >= k, k = as.integer(k), min_count = min_count,
       detected = rowSums(counts >= min_count) >= 1)
}

rna_sample_qc <- function(x, meta, group, min_count = 10) {
  m <- x$counts; s <- toupper(ifelse(is.na(x$genes$symbol), "", x$genes$symbol))
  pct <- function(i) if (any(i)) round(100 * colSums(m[i, , drop = FALSE]) / colSums(m), 2) else NA_real_
  data.frame(sample = colnames(m), group = factor(meta[[group]]),
             reads_assigned_million = round(colSums(m) / 1e6, 2),
             genes_detected = colSums(m >= min_count),
             pct_mitochondrial = pct(grepl("^MT-", s)),
             pct_haemoglobin = pct(s %in% c("HBA1", "HBA2", "HBB", "HBD", "HBG1", "HBG2", "HBM", "HBA-A1", "HBA-A2", "HBB-BS", "HBB-BT")),
             pct_top_gene = round(100 * apply(m, 2, max) / colSums(m), 2),
             row.names = NULL)
}

## --- Model ------------------------------------------------------------------------
rna_fit <- function(x, meta, design, keep, continuous = NULL) {
  stopifnot(identical(rownames(meta), colnames(x$counts)))
  meta <- droplevels(as.data.frame(meta)); v <- all.vars(design)
  rna_check_design(meta, design, v[length(v)], continuous = continuous)
  dds <- if (is.null(x$txi)) DESeqDataSetFromMatrix(x$counts, meta, design)
         else DESeqDataSetFromTximport(x$txi, meta, design)
  DESeq(dds[keep, ], quiet = TRUE)
}

## A versus B for factor `group`. Thresholds act on the unshrunken estimate (the one that is
## tested); the shrunken estimate is reported beside it and guards the headline genes.
## Designs with an interaction: give `effect` instead of A and B, either one name from
## resultsNames(dds) (the interaction term itself) or list(c("name1", "name2")) (their sum, the effect
## in the other genotype), and a `label` that says what a positive value means.
rna_contrast <- function(dds, genes, group = NULL, A = NULL, B = NULL, q = 0.05, lfc = log2(1.5), effect = NULL, label = NULL) {
  inter <- any(grepl(":", attr(terms(design(dds)), "term.labels")))
  if (is.null(effect)) {
    if (inter) stop("This design has an interaction: A versus B would be the effect in the reference level only. Give `effect` and `label`. Terms: ", paste(resultsNames(dds), collapse = ", "))
    stopifnot(c(A, B) %in% levels(factor(colData(dds)[[group]])))
    k <- c(group, A, B)
  } else {
    stopifnot("label is needed with effect" = !is.null(label), unlist(effect) %in% resultsNames(dds))
    k <- if (is.list(effect)) effect else list(effect)
  }
  r <- results(dds, contrast = k, independentFiltering = FALSE, pAdjustMethod = "BH", alpha = q)
  sh <- lfcShrink(dds, contrast = k, res = r, type = "ashr", quiet = TRUE)
  nc <- counts(dds, normalized = TRUE); g <- if (is.null(effect)) colData(dds)[[group]]
  i <- match(rownames(dds), genes$gene_id)
  out <- data.frame(genes[i, c("gene_id", "symbol", "label")],
    mean_A = if (is.null(effect)) rowMeans(nc[, g == A, drop = FALSE]) else NA_real_,
    mean_B = if (is.null(effect)) rowMeans(nc[, g == B, drop = FALSE]) else NA_real_,
    baseMean = r$baseMean, log2FC = r$log2FoldChange, lfcSE = r$lfcSE, stat = r$stat,
    P = r$pvalue, q = p.adjust(r$pvalue, "BH"), log2FC_shrunk = sh$log2FoldChange, row.names = NULL)
  out$fold <- 2^abs(out$log2FC)
  out$status <- ifelse(is.na(out$P), "Not tested (outlier count)",
    ifelse(out$q < q & out$log2FC >= lfc, "Higher", ifelse(out$q < q & out$log2FC <= -lfc, "Lower", "Not significant")))
  out$headline <- out$status %in% c("Higher", "Lower") & abs(out$log2FC_shrunk) >= lfc
  out <- out[order(out$P, -abs(out$stat)), ]
  attr(out, "contrast") <- c(A = A, B = B); attr(out, "label") <- label; attr(out, "q") <- q; attr(out, "lfc") <- lfc
  out
}

## Label shuffling: how many genes pass when the labels carry no information. `block` keeps the shuffle
## inside each subject or batch. The real labels, and their mirror image, are left out, and no
## shuffle is used twice, so small studies return fewer than n values (4 pairs have only 7).
rna_permutation <- function(x, meta, design, keep, group, A, B, block = NULL, n = 20, seed = 1,
                            q = 0.05, lfc = log2(1.5), continuous = NULL) {
  set.seed(seed); lv <- levels(factor(meta[[group]])); g <- as.integer(factor(meta[[group]]))
  key <- function(z) paste(match(z, unique(z)), collapse = "")          # same split of samples, same key
  seen <- key(g); out <- numeric(0)
  for (try in seq_len(50 * n)) {
    if (length(out) >= n) break
    z <- if (is.null(block)) g[sample.int(length(g))] else ave(g, meta[[block]], FUN = function(w) w[sample.int(length(w))])
    if (key(z) %in% seen) next
    seen <- c(seen, key(z)); m <- meta; m[[group]] <- factor(lv[z], levels = lv)
    mm <- model.matrix(design, m); if (qr(mm)$rank < ncol(mm)) next
    r <- results(rna_fit(x, m, design, keep, continuous), contrast = c(group, A, B), independentFiltering = FALSE)
    out <- c(out, sum(p.adjust(r$pvalue, "BH") < q & abs(r$log2FoldChange) >= lfc, na.rm = TRUE))
  }
  if (length(out) < n) message("Only ", length(out), " different shuffles exist for this design.")
  out
}

## --- Gene sets (named lists of symbols; nothing is downloaded) ---------------------------
RNA_ORG <- list(human = c(db = "org.Hs.eg.db", key = "org.Hs.eg", reactome = "R-HSA", name = "Homo sapiens"),
                mouse = c(db = "org.Mm.eg.db", key = "org.Mm.eg", reactome = "R-MMU", name = "Mus musculus"),
                rat   = c(db = "org.Rn.eg.db", key = "org.Rn.eg", reactome = "R-RNO", name = "Rattus norvegicus"))
rna_entrez2symbol <- function(organism) {
  o <- RNA_ORG[[organism]]
  unlist(as.list(getExportedValue(o["db"], paste0(o["key"], "SYMBOL"))))
}
rna_sets_reactome <- function(organism) {
  o <- RNA_ORG[[organism]]; e <- rna_entrez2symbol(organism)
  s <- as.list(reactome.db::reactomePATHID2EXTID); s <- s[startsWith(names(s), o[["reactome"]])]
  nm <- vapply(as.list(reactome.db::reactomePATHID2NAME)[names(s)], function(z) if (length(z)) z[1] else NA_character_, "")
  nm <- sub(paste0("^", o[["name"]], ": *"), "", nm); nm[is.na(nm)] <- names(s)[is.na(nm)]
  dup <- nm %in% nm[duplicated(nm)]; nm[dup] <- paste0(nm[dup], " (", names(s)[dup], ")")
  s <- lapply(s, function(i) unique(unname(e[i[i %in% names(e)]]))); names(s) <- nm; s[lengths(s) > 0]
}
rna_sets_go <- function(organism, ontology = "BP") {
  o <- RNA_ORG[[organism]]; e <- rna_entrez2symbol(organism)
  s <- as.list(getExportedValue(o["db"], paste0(o["key"], "GO2ALLEGS")))
  t <- suppressMessages(AnnotationDbi::select(GO.db::GO.db, names(s), c("TERM", "ONTOLOGY"), "GOID"))
  t <- t[!is.na(t$ONTOLOGY) & t$ONTOLOGY == ontology, ]; s <- s[t$GOID]
  s <- lapply(s, function(i) unique(unname(e[i[i %in% names(e)]]))); names(s) <- paste0(t$TERM, " (", t$GOID, ")"); s[lengths(s) > 0]
}
## File written by scripts/setup_r.sh: MSigDB Hallmark 7.5.1 (human; mouse and rat through orthologues)
rna_sets_hallmark <- function(organism, prefix = Sys.getenv("RNA_PREFIX", "/opt/rnaseq"))
  readRDS(file.path(prefix, "share", "rnaseq_sets", paste0("hallmark_", organism, ".rds")))

## --- Enrichment -------------------------------------------------------------------
## sets: named list of gene symbols (or ids). Background = tested genes that belong to at least
## one set of the database (the same convention, and the same P values, as clusterProfiler).
rna_ora <- function(hits, universe, sets, min_size = 10, max_size = 500, min_hits = 3) {
  universe <- intersect(unique(universe[!is.na(universe)]), unlist(sets, use.names = FALSE)); hits <- intersect(unique(hits), universe)
  sets <- lapply(sets, intersect, universe); L <- lengths(sets); sets <- sets[L >= min_size & L <= max_size]
  if (!length(sets) || !length(hits)) return(data.frame())
  k <- vapply(sets, function(s) length(intersect(s, hits)), 1L); K <- lengths(sets)
  P <- phyper(k - 1, K, length(universe) - K, length(hits), lower.tail = FALSE)
  o <- data.frame(term = names(sets), hits = k, list_size = length(hits), term_size = K,
    background = length(universe), fold_enrichment = (k / length(hits)) / (K / length(universe)),
    P = P, q = p.adjust(P, "BH"),
    genes = vapply(sets, function(s) paste(sort(intersect(s, hits)), collapse = ", "), ""), row.names = NULL)
  o$significant <- o$q < 0.05 & o$hits >= min_hits
  o[order(o$P), ]
}

## Ranked test on the Wald statistic of every tested gene (limma cameraPR; allows for
## correlation between genes of a set, unlike gene permutation tests)
rna_ranked <- function(res, sets, min_size = 10, max_size = 500) {
  r <- res[!is.na(res$stat) & !is.na(res$symbol), ]; r <- r[order(-abs(r$stat)), ]; r <- r[!duplicated(r$symbol), ]
  st <- setNames(r$stat, r$symbol)
  empty <- data.frame(term = character(), genes_in_set = integer(), direction = character(), mean_statistic = numeric(), P = numeric(), q = numeric())
  sets <- sets[lengths(lapply(sets, intersect, names(st))) >= min_size]
  if (!length(sets)) { message("No gene set has ", min_size, " tested genes."); return(empty) }
  idx <- limma::ids2indices(sets, names(st)); idx <- idx[lengths(idx) >= min_size & lengths(idx) <= max_size]
  if (!length(idx)) { message("No gene set is within the size limits."); return(empty) }
  o <- limma::cameraPR(st, idx); o$FDR <- p.adjust(o$PValue, "BH"); z <- vapply(rownames(o), function(s) mean(st[idx[[s]]]), 1)
  data.frame(term = rownames(o), genes_in_set = o$NGenes, direction = ifelse(o$Direction == "Up", "Higher", "Lower"),
             mean_statistic = z, P = o$PValue, q = o$FDR, row.names = NULL)
}

## --- Figures ----------------------------------------------------------------------
## A plot helper returns NULL when there is nothing to draw; leave that figure out of the report body.
rna_save <- function(p, name, dir, w = 6.5, h = 4.2) {
  if (is.null(p)) { message(name, ": nothing to draw, no file written"); return(invisible(NULL)) }
  dir.create(dir, recursive = TRUE, showWarnings = FALSE)
  ggsave(file.path(dir, paste0(name, ".png")), p, width = w, height = h, dpi = 300)
  ggsave(file.path(dir, paste0(name, ".pdf")), p, width = w, height = h, device = cairo_pdf)
  invisible(p)
}

rna_plot_depth <- function(qc) {
  d <- rbind(data.frame(qc[c("sample", "group")], what = "Reads assigned to genes (million)", v = qc$reads_assigned_million),
             data.frame(qc[c("sample", "group")], what = "Genes detected", v = qc$genes_detected))
  d$sample <- factor(d$sample, qc$sample[order(qc$group, -qc$reads_assigned_million)])
  ggplot(d, aes(v, sample, fill = group)) + geom_col(width = 0.7) + facet_wrap(~what, scales = "free_x") +
    scale_fill_manual(values = rna_colours(qc$group)) + scale_x_continuous(expand = expansion(c(0, 0.05))) +
    labs(x = NULL, y = NULL, fill = NULL) + rna_theme()
}

rna_pca <- function(vsd, ntop = 500) {
  m <- assay(vsd); v <- matrixStats::rowVars(m); p <- prcomp(t(m[order(-v)[seq_len(min(ntop, nrow(m)))], ]))
  list(xy = data.frame(sample = colnames(m), p$x[, 1:2], as.data.frame(colData(vsd))),
       pct = round(100 * p$sdev^2 / sum(p$sdev^2), 1))
}
rna_plot_pca <- function(pc, colour, shape = NULL, label = nrow(pc$xy) <= 20) {
  pc$xy[[colour]] <- factor(pc$xy[[colour]]); if (!is.null(shape)) pc$xy[[shape]] <- factor(pc$xy[[shape]])
  g <- ggplot(pc$xy, aes(PC1, PC2, colour = .data[[colour]])) +
    (if (is.null(shape)) geom_point(size = 2.8) else geom_point(aes(shape = .data[[shape]]), size = 2.8)) +
    scale_colour_manual(values = rna_colours(pc$xy[[colour]])) + guides(colour = guide_legend(nrow = 2, byrow = TRUE)) +
    labs(colour = gsub("_", " ", colour), x = sprintf("PC1 (%.1f%% of variance)", pc$pct[1]), y = sprintf("PC2 (%.1f%% of variance)", pc$pct[2])) + rna_theme()
  if (label) g <- g + ggrepel::geom_text_repel(aes(label = sample), size = 2.4, show.legend = FALSE, max.overlaps = Inf)
  g
}

rna_plot_volcano <- function(res, n_label = 10, extra = NULL) {
  k <- attr(res, "contrast"); lb <- attr(res, "label"); q <- attr(res, "q"); lfc <- attr(res, "lfc")
  d <- res[!is.na(res$P), ]; d$y <- -log10(pmax(d$P, .Machine$double.xmin))
  d$col <- ifelse(d$status %in% c("Higher", "Lower"), d$status, "Other")
  sig <- d[d$headline, ]; lab <- unique(c(head(sig$label[sig$log2FC > 0], n_label), head(sig$label[sig$log2FC < 0], n_label), extra))
  n <- table(factor(d$col, names(RNA_COL)))
  ggplot(d, aes(log2FC, y, colour = col)) + geom_point(size = 0.8, alpha = 0.7) +
    geom_vline(xintercept = c(-lfc, lfc), linetype = 2, linewidth = 0.3) +
    ggrepel::geom_text_repel(data = d[d$label %in% lab, ], aes(label = label), size = 2.5, max.overlaps = Inf, show.legend = FALSE, fontface = "italic") +
    scale_colour_manual(values = RNA_COL, breaks = names(RNA_COL), drop = FALSE,
      labels = c(paste0(if (is.null(lb)) paste("Higher in", k["A"]) else "Above 0", " (", format(n["Higher"], big.mark = ","), ")"),
        paste0(if (is.null(lb)) paste("Lower in", k["A"]) else "Below 0", " (", format(n["Lower"], big.mark = ","), ")"), "Not significant")) +
    guides(colour = guide_legend(override.aes = list(size = 2.5, alpha = 1))) +
    labs(x = if (is.null(lb)) sprintf("log2 fold change, %s versus %s", k["A"], k["B"]) else lb, y = "-log10 P", colour = NULL) + rna_theme()
}

rna_plot_phist <- function(res) ggplot(res[!is.na(res$P), ], aes(P)) +
  geom_histogram(breaks = seq(0, 1, 0.025), fill = "grey55", colour = "white", linewidth = 0.2) +
  labs(x = "P value", y = "Genes") + rna_theme()

rna_plot_heatmap <- function(vsd, res, group, n = 40, block = NULL) {
  top <- head(res[res$headline, ], n); if (!nrow(top)) { message("Heatmap: no headline genes."); return(NULL) }
  m <- assay(vsd)[top$gene_id, , drop = FALSE]
  if (!is.null(block)) m <- limma::removeBatchEffect(m, batch = colData(vsd)[[block]], design = model.matrix(~colData(vsd)[[group]]))
  z <- t(scale(t(m))); ro <- if (nrow(z) > 2) hclust(dist(z))$order else seq_len(nrow(z))
  g <- colData(vsd)[[group]]; co <- order(g)
  d <- data.frame(gene = factor(rep(top$label, ncol(z)), top$label[ro]), sample = factor(rep(colnames(z), each = nrow(z)), colnames(z)[co]),
                  group = rep(as.character(g), each = nrow(z)), z = as.vector(z))
  ggplot(d, aes(sample, gene, fill = z)) + geom_tile() + facet_grid(~group, scales = "free_x", space = "free_x") +
    scale_fill_gradient2(low = "#2166AC", mid = "white", high = "#B2182B", limits = c(-2.5, 2.5), oob = scales::squish) +
    labs(x = NULL, y = NULL, fill = "Row z score") + rna_theme(9) +
    theme(axis.text.x = element_text(angle = 90, vjust = 0.5, hjust = 1), axis.text.y = element_text(size = 6, face = "italic"), panel.grid = element_blank())
}

rna_plot_genes <- function(dds, res, labels, group, line = NULL) {
  labels <- labels[!is.na(labels)]; if (!length(labels)) { message("No genes to plot."); return(NULL) }
  if (length(z <- setdiff(labels, res$label))) stop("Not among the tested genes: ", paste(z, collapse = ", "))
  nc <- counts(dds, normalized = TRUE); id <- res$gene_id[match(labels, res$label)]
  d <- do.call(rbind, lapply(seq_along(id), function(i) data.frame(gene = labels[i], count = nc[id[i], ], as.data.frame(colData(dds)))))
  d$gene <- factor(d$gene, labels)
  g <- ggplot(d, aes(.data[[group]], count + 1, colour = .data[[group]]))
  if (!is.null(line)) g <- g + geom_line(aes(group = .data[[line]]), colour = "grey70", linewidth = 0.3)
  g + geom_point(size = 1.8, position = if (is.null(line)) position_jitter(0.1, 0, seed = 1) else "identity") + scale_y_log10() +
    scale_colour_manual(values = rna_colours(d[[group]])) + facet_wrap(~gene, scales = "free_y") +
    labs(x = NULL, y = "Normalized count + 1 (log scale)") + rna_theme() + theme(legend.position = "none", strip.text = element_text(face = "italic"))
}

rna_plot_terms <- function(tab, x = "fold_enrichment", xlab = "Fold enrichment", size = "hits", n = 15, wrap = 45) {
  if (!NROW(tab)) { message("No terms to plot."); return(NULL) }
  d <- head(tab[order(tab$P), ], n); d$lab <- vapply(d$term, function(s) paste(strwrap(s, wrap), collapse = "\n"), "")
  d$lab <- factor(d$lab, unique(d$lab[order(d[[x]])]))
  ggplot(d, aes(.data[[x]], lab, size = .data[[size]], colour = -log10(pmax(q, 1e-300)))) + geom_point() +
    scale_colour_viridis_c(end = 0.9) + scale_size_area(max_size = 6) +
    labs(x = xlab, y = NULL, colour = "-log10 q", size = "Genes") + rna_theme(9) + theme(legend.position = "right")
}

## --- Outputs ----------------------------------------------------------------------
## Symbols are written as text cells, so Excel cannot turn SEPTIN2 or MARCHF1 style names into dates.
rna_workbook <- function(sheets, readme, path) {
  wb <- openxlsx::createWorkbook(); hs <- openxlsx::createStyle(textDecoration = "bold", border = "bottom")
  all <- c(list(README = readme), sheets)
  if (any(nchar(names(all)) > 31)) stop("Excel allows 31 characters in a sheet name: ", paste(names(all)[nchar(names(all)) > 31], collapse = ", "))
  if (anyDuplicated(tolower(names(all)))) stop("Two sheets have the same name.")
  for (n in names(all)) {
    d <- as.data.frame(all[[n]]); for (j in which(vapply(d, is.factor, TRUE))) d[[j]] <- as.character(d[[j]])
    openxlsx::addWorksheet(wb, n); openxlsx::writeData(wb, n, d, headerStyle = hs)
    openxlsx::freezePane(wb, n, firstRow = TRUE)
    openxlsx::setColWidths(wb, n, seq_along(d), if (n == "README") c(26, 100)[seq_along(d)] else 15)
  }
  openxlsx::saveWorkbook(wb, path, overwrite = TRUE)
}

rna_numbers <- function(numbers, in_text, path) {
  stopifnot(all(in_text %in% names(numbers)))
  writeLines(jsonlite::toJSON(list(numbers = numbers, in_text = I(in_text)), auto_unbox = TRUE, digits = 8, pretty = TRUE), path)
}

big <- function(x) format(x, big.mark = ",", trim = TRUE, scientific = FALSE)
fold_txt <- function(lfc) sprintf("%.1f fold %s", 2^abs(lfc), ifelse(lfc > 0, "higher", "lower"))
p_txt <- function(p) ifelse(is.na(p), "not tested", ifelse(p < 0.001, "< 0.001", sprintf("%.3f", p)))
