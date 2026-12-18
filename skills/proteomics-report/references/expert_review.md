# Expert review (proteomics)

An independent proteomics expert agent checks the work twice: the analysis plan before
any statistics, and the draft report before delivery. The builder then revises. The
expert judges scientific adequacy (was this data set analysed the right way, are the
comparisons and figures the right ones, what is missing). Recomputing numbers and text
mechanics is the job of the audit (and of any separate report review step), not of this
review.

## How to run it
- Spawn one fresh general purpose agent with the Agent tool for each review (never a
  fork: it must not see this conversation or the builder's reasoning). If no Agent tool
  is available, work through the checklist yourself, and say in
  ASSUMPTIONS_AND_OPEN_QUESTIONS.md that the expert review was not independent.
- Give it file paths only: this file, `analysis_decision_guide.md`,
  `interaction_proteomics.md`, `enrichment_analysis.md`, the staged sample sheet and
  method document (or the parsed M&M fields), the inspector output, and
  `analysis_plan.md` (review 1) or the draft PDF, R script, workbook and figures folder
  (review 2).
- Its prompt: "You are a senior proteomics scientist and biostatistician reviewing work
  from a mass spectrometry lab. Follow <path to this file>, section <A or B>.
  Read only; edit nothing. Return the output format exactly. Support any scientific claim
  with a PubMed verified reference or mark it as expert judgement."
- Save each review as `EXPERT_REVIEW_plan.md` and `EXPERT_REVIEW_report.md` in the output
  folder, with the builder's response to every item.

## What the builder writes first: `analysis_plan.md`
One page, before any model is run: aim (PI's words or "not stated"); species and sample
type; acquisition (DDA or DIA) and software with the evidence; experiment type (total
proteome group comparison, or interaction: IP, AP-MS, BioID, TurboID); samples, subjects,
groups and n per group; replicate type; batches and their overlap with groups; quantity
used and normalization; feature rule and empty value handling (with the lab imputation rule); every comparison and its model; covariates; enrichment plan and background;
figure list; clinical variables available and the analyses planned for them; the machine
learning decision with its reason; what cannot be answered with this design.

## A. Review 1: the analysis plan
Check and answer each point.
1. **Data type handled accordingly.**
   - DDA interaction data (BioID, TurboID, IP, AP-MS): interaction module used; every
     bait matched to its control; SAINTexpress with spectral counts and with intensities
     when replicates allow, with control subtraction and tiers; no imputation and no rule
     based filling before scoring; no global normalization of bait against control; bait
     recovery and background checks planned. Small study rules (`interaction_proteomics.md`
     section 8): search database covers the organism's genes (not reviewed entries only
     where those are few); batch against condition table; batch correction only when
     balanced and uncorrected results reported beside it; a modified SAINTexpress-int
     disclosed as under validation with the unmodified count shown; analysis depth
     proportionate for a single bait pilot.
   - DIA total proteome: group models on protein quantities; experiment wide protein FDR
     and software normalization recorded; pooled QC CVs; imputation only under the lab's
     large DIA rule and labelled.
   - DDA total proteome: intensities for group tests, counts never used as intensities,
     match between runs recorded, no imputation in small data sets, detection analysis for
     proteins seen in one group only.
2. **Unit of analysis.** Biological versus technical replicates; subject level variables
   tested at subject level; pairing and repeated measures kept.
3. **Comparisons answer the aim.** Primary comparison named; secondary ones justified;
   nothing important left out; no comparison the design cannot support. When a normal
   or control group exists, every other group is compared with it and the named group
   against normal is primary (lab standing rule).
4. **Confounding.** Batch against group table; covariates (sex, age, depth, sample
   composition markers) in the model where they track the outcome; stop inference when
   batch and group are fully confounded.
5. **Power and small n.** With n of 2 or 3 per group: descriptive or exploratory only.
6. **Enrichment.** Background is the tested or assessed set; up and down lists separate;
   ranked tests for total proteome; no enrichment on lists under about 10 proteins.
7. **Figures.** The planned set shows the design, the QC, the primary result and the
   biology, with the right figure type for each (volcano for one contrast, heatmap of
   significant proteins, subtraction and dot plots for interaction data, time course
   plots for longitudinal data). Group studies with more than 20 samples carry the
   standard set: heatmap, volcano per comparison against normal, PCA and t-SNE coloured
   by group and by batch. Name any figure to add or drop.
8. **Clinical data (section C)** and **machine learning (section D)**: decide whether each
   applies and what exactly to add.

## B. Review 2: the draft report
1. Was the approved plan followed? List deviations and whether each is justified.
2. Does each figure show what the text claims, with the right type, axes, groups and n?
   Which figure is missing for the stated aim? Which is redundant?
3. Is every interpretation supported by the result shown, labelled as observed,
   consistent with published work (cited) or hypothesis?
4. Are known partners, markers or expected biology checked where the aim calls for it?
   Interaction reports: is the headline the preys confident with both SAINT inputs; are
   preys confident only after batch correction, or with few spectra, named lower
   confidence; does the report tell the reader how to use the two scorings?
5. Are clinical and machine learning analyses done to the standard in sections C and D,
   or correctly left out with the reason stated?
6. Standing Limitations complete for this design (n, confounding, controls, depth,
   normalization, unverified labels)?
7. Style: `writing_style.md` followed, Key Points and Plain Language Summary present
   and understandable to a non specialist; Results read as findings for biologists, with
   test names, P and q values and model details kept to Methods, legends and tables.

## C. When clinical data are available
Add analyses only when the columns exist and the numbers allow.

| Data in the sheet | Analysis | Minimum and safeguards |
|---|---|---|
| Time to event with an event flag (overall or progression free survival) | Kaplan Meier curves for high versus low (split fixed in advance, median by default), log rank test; Cox regression per protein adjusted for known prognostic covariates; hazard ratio with 95% CI; BH across proteins | About 10 events per variable in a Cox model (Peduzzi et al. 1995, PMID 8543964); fewer events: curves only, descriptive. Check proportional hazards. No data driven cut point without correction. Report as REMARK asks (McShane et al. 2005, PMID 16106245) |
| Progression, response or relapse status | Group model with the status as outcome; per protein discrimination (AUC with CI) | Status defined before the analysis; confounders in the model |
| Stage, grade or another ordered scale | Trend test across ordered levels | At least 3 per level |
| Repeated samples over a clinical course | Mixed model with subject as random effect; change from baseline | Pairing kept in every test and permutation |
| Continuous clinical variable (age, score, laboratory value) | Linear model with the variable and covariates; partial correlation plot | Transformation chosen before looking at results |
| Case versus control with a biomarker aim | AUC per protein inside each batch, shortlist rule with tiers, confounders adjusted | Lesson 19 in `lessons_from_review.md` |

Figures to request: Kaplan Meier plot with numbers at risk, forest plot of hazard ratios,
ROC curves for shortlisted proteins, box or dot plots by clinical group, cohort table.

## D. When machine learning is warranted
A large study here means more than 20 samples with clearly annotated groups (the lab profile's
definition). Size alone does not justify a model.
- **Use it when** the study is large, the aim is classification (tumour or disease
  subtype classification included), a biomarker panel or prediction, and each class has at least about 10 samples (default; set it in the lab profile).
- **Do not use it** for interaction experiments, for 20 samples or fewer, when batch
  and group are confounded, or when the aim is only to list differences.
- **How.** Random forest and elastic net logistic regression side by side. Nested,
  repeated, stratified cross validation, with every data dependent step (feature filter,
  scaling, any imputation, tuning) repeated inside the training folds, because tuning and
  testing on the same folds gives a biased error estimate (Varma and Simon 2006, PMID
  16504092). Folds grouped by subject when subjects have several samples. A label
  permutation null. AUC with 95% CI from the outer folds, balanced accuracy, class sizes
  stated. Compare with the best single protein and with a clinical covariates only model.
  Report features by selection frequency across folds, not one final list. More than
  two classes: confusion matrix and per class sensitivity. A class acquired mostly in
  its own batch is reported as confounded with batch, with a model on the classes that
  share batches as the clean reference.
- **How it is reported.** Exploratory unless validated in an independent batch or cohort;
  written to the TRIPOD+AI items that apply (Collins et al. 2024, PMID 38626948).
  Figures: ROC curve with the permutation band, feature stability plot.
Verify these references again in PubMed in the session before citing them in a report.

## Lab standing rules (the expert must not recommend against them)
No imputation in small DDA, knockout or BioID data; impute only in large DIA data. The
missing value baseline inside SAINTexpress-int is a model setting, not imputation of the
data, and is disclosed in Methods.
Positives only in summaries and Conclusions; caveats in Standing Limitations. No invented
aims, labels, numbers or citations. Group codes as supplied. Reports go to the analyst, then
the lab director, before the PI.

## Output format (both reviews)
```
VERDICT: APPROVE | REVISE | STOP          (review 2: READY | REVISE | NOT READY)
Data type and experiment type: <what it is, and whether it was handled accordingly>
MUST (blocking)
| # | Issue | Evidence (file, table or number) | Required change |
SHOULD (improves the report; five at most, the most useful first)
| # | Suggestion | Reason |
New analyses or figures: <clinical, machine learning, figure types; each with the data
  it needs and why it serves the aim; or "none needed" with the reason>
References: <PMID verified only>     Expert judgement, no reference: <items>
Could not assess: <items and why>
```
STOP means the design cannot support the analysis (for example unmatched controls or
full confounding) and the user must decide.

## The builder's response
- Apply every MUST, or decline it with evidence from the data or one of the lab's standing
  rules, and record the reason. Apply SHOULD items that serve the aim. Wording, style and
  formatting are not review items: the audit and the gate cover them, and fixing each one
  starts another round.
- After a REVISE, send the revised plan or report back once, to a fresh agent given the
  first review and the changes made: it checks those items and what changed, and does
  not start a new review of everything. At most two rounds per
  review; whatever is still open goes to ASSUMPTIONS_AND_OPEN_QUESTIONS.md under "Expert
  review: open items" and into the final message.
- Unattended: a STOP at review 1 is handled like a failed sanity check (memo to the user, no
  full report). A NOT READY at review 2 after two rounds delivers the report marked
  "needs attention" with the open items listed first.
