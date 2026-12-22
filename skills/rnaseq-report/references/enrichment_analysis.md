# Over-representation analysis (ORA) and ranked enrichment for RNA-seq

- **Ranked enrichment** uses every tested gene ordered by its test statistic, no cut off.
  It is the first choice for a group comparison, and the only sensible one when few genes pass.
- **ORA** asks whether the significant genes hold more members of a gene set than expected. Run it
  on the higher and the lower list separately, never pooled.

## 1. Background
The background is the tested set (genes that passed the feature rule and have an identifier),
never the genome. Most published over-representation analyses used an unsuitable background or did not
describe it (Wijesooriya et al. 2022, PMID 35263338), and a wrong one favours genes that are easily
detected in that tissue (Timmons et al. 2015, PMID 26346307). State its size in Methods and in each legend.
For ORA, `rna_ora()` and clusterProfiler both count only tested genes that are annotated in the database,
in the list and in the background alike. Leave clusterProfiler's option `enrichment_force_universe` off:
in version 4.18.4 it enlarged the background to all tested genes but kept the list at its annotated
genes, which made P values far too small (seen in a test on public data).

## 2. Gene length
Long and highly expressed genes are more often called significant, which biases ORA of RNA-seq lists (Young et
al. 2010, PMID 20132535). When gene lengths are available and the library is not 3' tag, rerun the
top GO result with goseq as a sensitivity check and report terms that fall out.

## 3. Identifiers
Map from Ensembl ids (version removed in a copy) or Entrez ids, not from symbols, when the matrix
has them. Report how many list and background genes mapped. Several ids for one symbol: keep the one
with the largest absolute statistic for ranked tests, and count the symbol once in ORA.

## 4. Gene sets (record package and database version)
- MSigDB Hallmark (50 broad processes): the main ranked figure. `rna_sets_hallmark(organism)` reads the file
  that `setup_r.sh` builds offline: version 7.5.1, human symbols, or mouse and rat through the best
  supported orthologue. State the version, and the orthologue mapping when it was used.
- Reactome: `rna_sets_reactome(organism)` (package reactome.db), or ReactomePA (Yu and He 2016, PMID 26661513).
- Gene Ontology: `rna_sets_go(organism, "BP")` (also "CC", "MF"), or clusterProfiler (Wu et al. 2021, PMID
  34557778), which can also collapse similar terms with `simplify` (0.7) for the figure. The full table
  goes in the workbook.
- KEGG only if reachable and the user agrees. Never put two databases in one multiple testing family.
A newer MSigDB release needs msigdbr and access to zenodo.org, which a cloud workspace may block unless the
user allows it. Never write a gene set from memory.

## 5. Settings
- Ranked: `rna_ranked()` (limma cameraPR on the DESeq2 Wald statistic). camera allows for
  genes of a set being correlated, which gene permutation tests do not (Wu and Smyth 2012, PMID
  22638577). fgsea may be added for an enrichment plot of a named set; it is labelled as the
  second method, and the counts in the text come from cameraPR.
- ORA: `rna_ora()` or clusterProfiler, one sided hypergeometric test.
- Set size 10 to 500 tested genes; ORA terms need at least 3 list genes; BH within each
  database and list; significant at q < 0.05.
- Fewer than about 10 genes in a list: show the genes, no ORA.
- Table columns: set, genes in list, list size, set size, background size, fold enrichment, P, q, gene
  symbols; for ranked tests set size, direction, mean statistic, P, q.

## 6. Interpretation
- An enriched set describes the list. Write "genes of the interferon response were higher in X", not
  "interferon signalling was activated".
- Name the genes behind the term. Several terms driven by the same genes are one finding: say so.
- Unexpected terms (muscle, blood, ribosomal, sex linked) can point to contamination, cell mix or a sample
  problem. Check before interpreting.
- Never report a term in the Summary unless q < 0.05.

## 7. Figures
Dot plot per database and direction: top 15 after collapsing, x = fold enrichment (ORA) or mean
statistic (ranked), size = genes, colour = q. Background size in the legend.
