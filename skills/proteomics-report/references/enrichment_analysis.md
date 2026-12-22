# Over-representation analysis (ORA) and pathway enrichment

Two questions, two methods. Report both when the design allows.
- **ORA** asks whether a list of proteins (high confidence interactors, or proteins
  significantly higher in one group) contains members of a pathway or Gene Ontology term
  more often than chance, given every protein that could have made the list. Use for
  interaction experiments and for any short list.
- **Ranked pathway enrichment** (limma camera/cameraPR or fgsea on the moderated t) uses
  every tested protein ranked by its statistic, without a cut off. Use for whole proteome
  group comparisons in addition to ORA of the up and down lists.

## 1. Background (universe): the most common error
The background is the set of proteins that could have been detected in this experiment,
never the whole genome. Most published over-representation analyses used an
inappropriate background or did not describe it (Wijesooriya et al. 2022, PMID
35263338), and a wrong background biases results towards abundant, easily detected
proteins (Timmons et al. 2015, PMID 26346307).
- Whole proteome comparison: background = the tested set (the proteins that passed the
  feature rule).
- Interaction experiment: background = every protein assessed for that bait (baits and
  matched controls together, after the feature rule), not only the bait samples.

clusterProfiler counts only proteins that are annotated in the database, in the list and in the
background alike; state that background size. Leave its option `enrichment_force_universe`
off: in version 4.18.4 it enlarged the background but kept the list at its annotated
proteins, which made P values far too small (seen in a test on public data).
State the background size in Methods and in each figure legend.

## 2. Identifiers
Map UniProt accessions (leading protein of each group, isoform suffix removed from the
accession only) to Entrez IDs with the organism package (org.Hs.eg.db, org.Mm.eg.db,
org.Rn.eg.db) through clusterProfiler `bitr`. Report how many list and background
proteins mapped; unmapped proteins are listed in the supplementary workbook. Never map
through make.unique labels (lessons_from_review lesson 1).

## 3. Databases (record the package and database version or date in Methods)
- Gene Ontology: biological process (BP), cellular component (CC), molecular function
  (MF), with clusterProfiler `enrichGO` (Wu et al. 2021, PMID 34557778).
- Reactome pathways with ReactomePA `enrichPathway` (Yu and He 2016, PMID 26661513).
- MSigDB Hallmark gene sets through msigdbr, for ranked enrichment of whole proteome
  comparisons.
- KEGG only if it can be reached from the workspace and the user agrees; it is fetched online
  and its use terms differ. Never mix databases in one multiple testing family.

## 4. Settings (state once)
- Test: hypergeometric (one sided Fisher) for ORA.
- Multiple testing: BH within each database and each list; significant at q < 0.05.
- Term size 10 to 500 background proteins; a term needs at least 3 list proteins.
- Report per term: list proteins in term / list size (gene ratio), term size / background
  size (background ratio), fold enrichment (their quotient), P, q, and the protein symbols.
- Redundant GO terms: collapse with clusterProfiler `simplify` (semantic similarity cut
  off 0.7) for the figure; keep the full table in the workbook.
- Up and down lists are analysed separately, never pooled.
- Fewer than about 10 list proteins: ORA has little power; show the list with its
  annotations and call any enrichment exploratory.

## 5. Interpretation rules
- An enriched term describes the list, not a mechanism. Write "proteins annotated to X
  were over represented among ...", not "X was activated".
- For proximity labeling, CC terms that match the bait's known location support the
  experiment; say so only with a PubMed verified reference for that location.
- Report enrichment in Summary only when q < 0.05.

## 6. Figures and tables
Dot plot per database (x = fold enrichment or gene ratio, y = term, colour = q, size =
list proteins in term), top 15 terms after simplification. Supplementary sheets: one per
database and list, with the full columns above and the background size in the README.

## 7. Packages
`BiocManager::install(c("clusterProfiler", "ReactomePA", "org.Hs.eg.db"))` (swap the
organism package as needed), `install.packages("msigdbr")`. Check each loads before
writing the analysis; if one cannot be installed, say which database was dropped.
