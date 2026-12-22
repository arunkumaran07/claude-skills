## Writes the input of example_paired_report.R from the public Bioconductor package airway (GEO GSE52778).
## Run: Rscript make_example_data.R <folder>      needs internet access to bioconductor.org
out <- commandArgs(TRUE)[1]; stopifnot("give an output folder" = !is.na(out)); dir.create(out, recursive = TRUE, showWarnings = FALSE)
suppressPackageStartupMessages(library(SummarizedExperiment))
release <- paste0("3.", packageVersion("DESeq2")[[1, 2]] / 2 - 3)            # the release that matches DESeq2
repo <- sprintf("https://bioconductor.org/packages/%s/data/experiment/src/contrib", release)
idx <- read.dcf(url(file.path(repo, "PACKAGES"))); ver <- idx[idx[, "Package"] == "airway", "Version"]
tmp <- tempfile(); dir.create(tmp); gz <- file.path(tmp, "airway.tar.gz")
download.file(sprintf("%s/airway_%s.tar.gz", repo, ver), gz, mode = "wb", quiet = TRUE)
untar(gz, files = "airway/data/airway.RData", exdir = tmp); load(file.path(tmp, "airway", "data", "airway.RData"))
m <- assay(airway); d <- as.data.frame(colData(airway))
write.table(data.frame(gene_id = rownames(m), m, check.names = FALSE), file.path(out, "counts.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
write.csv(data.frame(sample = colnames(m), cell_line = d$cell, treatment = ifelse(d$dex == "trt", "Dex", "Untreated")), file.path(out, "samples.csv"), row.names = FALSE)
cat("Wrote", nrow(m), "genes and", ncol(m), "samples to", out, "\n")
