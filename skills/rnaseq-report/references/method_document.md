# Method information for RNA-seq projects

Sources, in this order:
1. A method document or sequencing report (.docx, .pdf) in the project folder.
2. The sequencing centre's delivery files: MultiQC report, `pipeline_info/` or
   `software_versions.yml` of nf-core, the featureCounts header line, STAR `Log.final.out`.
3. The user (one round of questions).

## What the report needs
| Item | If it is missing |
|---|---|
| PI, client, institution | ask; unattended: PI part of the folder name, listed as an open item |
| Species, tissue or cell line, treatment, dose, time | ask; never infer a treatment from a code |
| RNA extraction kit, DNase step, RIN or DV200 | leave out; open item |
| Library kit, poly(A) or rRNA depletion, strandedness, UMI, 3' tag | ask: it decides the analysis (`analysis_decision_guide.md` section 1b) |
| Instrument, read length, single or paired end, target depth | leave out; open item |
| Facility that prepared and sequenced the RNA | ask once; if unknown use the default sentence of rule 3 and list it as an open item |
| Trimming, aligner, quantifier, versions, genome build, annotation release | from the pipeline files; open item if absent |
| Batches: extraction day, library day, flow cell or lane | ask |

## Rules
1. Convert to past tense paragraphs. Use only what the source says; add no reagent, amount or step.
2. "PI" on the cover and in Contributions: "Dr. <First Last>", institution as written.
3. **Contributions**, in this order:
   - "The principal investigator of this project is Dr. <PI>."
   - "Samples were provided by <name>." when that person is not the PI and is named.
   - The wet laboratory sentence. When a source names the site: "RNA preparation and sequencing were
     performed by <people> at <facility>." When no source names it: the default sentence of the lab profile, with
     the facility's name as an open item; when that field is empty, ask. The words "RNA preparation and sequencing
     were performed" stay as they are; the gate looks for them.
   - The analysis sentence and the supervision sentence of `lab_profile.md`, word for word, in every report.
   Never copy staff names or wording from another report type.
4. A sequencing centre may ask for its own acknowledgement text: copy it as given.
5. When the document and the data disagree (a "stranded" kit with counts taken as unstranded, 150 bp
   in the text and 100 bp in MultiQC), report the mismatch and ask. Do not choose silently.
6. Public data: give the accession (GEO, SRA), cite the original paper, and say who
   did the reanalysis; the sentence of rule 3 then ends "by the authors of the original study".
7. Fix obvious typos, spell out abbreviations at first use and add them to Table 1. Keep the script ASCII.
