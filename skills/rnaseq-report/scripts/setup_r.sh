#!/usr/bin/env bash
# Install R with everything rnaseq_core.R and the report shell need, in the cloud workspace.
# Usage: bash setup_r.sh [human|mouse|rat] [prefix]      then run scripts with <prefix>/bin/Rscript
# Uses conda-forge and bioconda through micromamba because CRAN is usually blocked here. The
# annotation packages are installed straight from Bioconductor: conda would rebuild them, which
# took more than 20 minutes in testing against about 2 minutes this way.
# Do not put <prefix>/bin on PATH: its python3 would hide the one the audit scripts need.
set -euo pipefail
ORG=${1:-human}; P=${2:-/opt/rnaseq}
case $ORG in human) DB=org.Hs.eg.db;; mouse) DB=org.Mm.eg.db;; rat) DB=org.Rn.eg.db;; *) echo "organism: human, mouse or rat"; exit 2;; esac
if ! command -v micromamba >/dev/null; then
  T=$(mktemp -d)
  F=$(python3 - <<'PY'
import json, urllib.request
d = json.load(urllib.request.urlopen("https://conda.anaconda.org/conda-forge/linux-64/current_repodata.json", timeout=180))
c = sorted((v["timestamp"], k) for k, v in d["packages"].items() if v["name"] == "micromamba" and k.endswith(".tar.bz2"))
print(c[-1][1])
PY
)
  curl -sSfL "https://conda.anaconda.org/conda-forge/linux-64/$F" | tar xj -C "$T" bin/micromamba
  install -m 755 "$T/bin/micromamba" /usr/local/bin/micromamba
fi
micromamba create -y -q -p "$P" -c conda-forge -c bioconda --channel-priority strict \
  "r-base=4.5" bioconductor-deseq2 bioconductor-edger bioconductor-limma bioconductor-tximport \
  bioconductor-annotationdbi bioconductor-fgsea r-ashr r-ggplot2 r-ggrepel r-patchwork r-readxl \
  r-openxlsx r-rmarkdown r-kableextra r-scales r-matrixstats r-rtsne r-ranger r-glmnet r-proc r-jsonlite
# Bioconductor release that matches the installed DESeq2 (1.42 = 3.18, 1.50 = 3.22: two per release)
V=$("$P/bin/Rscript" -e 'cat("3.", packageVersion("DESeq2")[[1, 2]] / 2 - 3, sep = "")')
A=https://bioconductor.org/packages/$V/data/annotation/src/contrib; D=$(mktemp -d); cd "$D"
curl -sSf "$A/PACKAGES" | awk '/^Package:/{p=$2} /^Version:/{print p"_"$2".tar.gz"}' > index
for q in $DB GO.db reactome.db; do
  f=$(grep "^${q}_" index); curl -sSfO "$A/$f"
  "$P/bin/R" CMD INSTALL --no-docs --no-test-load "$f" > "$q.log" 2>&1 || { cat "$q.log"; exit 1; }
done
# MSigDB Hallmark without a download from zenodo.org (blocked here): msigdbr 7.5.1 still carried its data
M=$(mktemp -d); micromamba create -y -q -p "$M/ms" --no-deps -c conda-forge "r-msigdbr=7.5.1=r44hc72bb7e_3" r-babelgene
mkdir -p "$P/share/rnaseq_sets"
"$P/bin/Rscript" - "$M/ms/lib/R/library" "$ORG" "$P/share/rnaseq_sets" <<'RS'
a <- commandArgs(TRUE); e <- new.env()
lazyLoad(file.path(a[1], "msigdbr", "R", "sysdata"), e); lazyLoad(file.path(a[1], "babelgene", "R", "sysdata"), e)
g <- as.data.frame(e$msigdbr_genesets); g <- g[g$gs_cat == "H", c("gs_id", "gs_name")]
m <- merge(as.data.frame(e$msigdbr_geneset_genes), g, by = "gs_id")
m <- merge(m, unique(as.data.frame(e$msigdbr_genes)[c("gene_id", "human_gene_symbol", "human_entrez_gene")]), by = "gene_id")
if (a[2] == "human") { m$symbol <- m$human_gene_symbol } else {
  o <- as.data.frame(e$orthologs_df); o <- o[o$taxon_id == c(mouse = 10090, rat = 10116)[[a[2]]] & !is.na(o$symbol), ]
  o <- o[order(-o$support_n), ]; o <- o[!duplicated(o$human_entrez), ]        # best supported orthologue
  m$symbol <- o$symbol[match(m$human_entrez_gene, o$human_entrez)]
}
m <- m[!is.na(m$symbol), ]; s <- lapply(split(m$symbol, m$gs_name), function(z) sort(unique(z)))
stopifnot(length(s) == 50); saveRDS(s, file.path(a[3], paste0("hallmark_", a[2], ".rds")))
cat("Hallmark 7.5.1:", length(s), "sets,", length(unique(unlist(s))), a[2], "genes\n")
RS
if ! command -v pdflatex >/dev/null || ! command -v pdftotext >/dev/null || ! command -v pandoc >/dev/null; then
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq texlive-latex-extra texlive-plain-generic poppler-utils pandoc > apt.log 2>&1 || { tail apt.log; exit 1; }
fi
pip install -q --break-system-packages pandas numpy scipy openpyxl python-docx pydeseq2 2>/dev/null || pip install -q pandas numpy scipy openpyxl python-docx pydeseq2
"$P/bin/Rscript" -e 'for (p in c("DESeq2","ashr","limma","tximport","openxlsx","kableExtra","rmarkdown","ggrepel","patchwork","reactome.db","GO.db","'$DB'")) suppressPackageStartupMessages(library(p, character.only = TRUE)); cat("R packages load:", R.version.string, "\n")'
echo "Ready. Use $P/bin/Rscript"
