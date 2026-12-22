# Expert review (RNA-seq)

Two independent reviewers check the work twice: the analysis plan before any statistics, and the
draft report before delivery. The builder then revises.
- **Transcriptomics reviewer**: is the biology right? Input, library type, sample identity, figures,
  interpretation, wording for biologists.
- **Statistics reviewer**: is the inference right? Unit of analysis, design formula, confounding, thresholds,
  enrichment background, power, classifiers.
A third, final check comes after the gate: a fresh agent recomputes the finished report from the
raw counts (`final_review.md`, SKILL.md step 7a). Recomputing numbers is its job and the audit's, not the job of these two.

## How to run it
- For each review spawn two fresh general purpose agents with the Agent tool, at the same time. Never a fork:
  they must not see this conversation, the builder's reasoning or each other's review. Each agent writes only
  its own part. If no Agent tool is available, work through both parts yourself, and say in
  ASSUMPTIONS_AND_OPEN_QUESTIONS.md that the reviews were not independent.
- Give file paths only: this file, `analysis_decision_guide.md`, `common_errors.md`, `enrichment_analysis.md`, the
  sample sheet and method document, the inspector output, and `analysis_plan.md` (review 1) or
  the draft PDF, R script, workbook and figures folder (review 2).
- Prompt for the transcriptomics reviewer: "You are a senior transcriptomics scientist reviewing work from a core
  facility. Follow <path to this file>, section <A or B>, the points marked [T]. Read only; edit nothing.
  Return the output format exactly. Support any scientific claim with a PubMed verified reference or mark it as
  expert judgement."
- Prompt for the statistics reviewer: the same with "You are a senior biostatistician working on count data" and "the
  points marked [S]".
- Save both in one file, `EXPERT_REVIEW_plan.md` (review 1) or `EXPERT_REVIEW_report.md` (review 2), under the
  headings `## Transcriptomics reviewer` and `## Statistics reviewer`, each with its own VERDICT line and the
  builder's response to every item. The stricter verdict counts. When the two disagree, show both to the user
  as an open item; do not pick the convenient one.

## What the builder writes first: `analysis_plan.md`
One page, before any model is run: aim (PI's words or "not stated"); species and sample
type; library type, strandedness, read length and depth; who made the counts and how
(aligner, quantifier, genome, annotation) with the evidence; samples, subjects,
groups and n per group; replicate type; batches and their overlap with groups; feature
rule and resulting number of tested genes; every comparison and its design formula; covariates; enrichment plan and background;
figure list; clinical variables available and the analyses planned for them; the machine
learning decision with its reason; what cannot be answered with this design.

## A. Review 1: the analysis plan
Check and answer each point.
1. [T] **Input is right.** Raw or estimated counts with their source, never TPM, FPKM or normalized
   values in the model; library type and strandedness known; length offset used for Salmon or RSEM
   counts unless the library is 3' tag; genome build and annotation recorded; gene labels kept
   apart, no make.unique; bulk data (single cell, small RNA and splicing are out of scope).
2. [T] **Samples are who they say they are.** Sample sheet matched by name; sex marker genes,
   manipulated gene, pairing and outliers checked, with a stated exclusion rule.
3. [S] **Unit of analysis.** Biological replicates against wells, lanes and pieces of one tissue; the
   subject or animal as unit for subject level variables; pairing in the design formula.
4. [T] [S] **Comparisons answer the aim.** Primary comparison named; every group against the normal or
   control group (house rule); a difference between effects tested with an interaction
   term; no comparison the design cannot support.
5. [S] **Confounding.** Batch against group table (extraction, library, flow cell); RIN, depth, sex,
   age or cell mix in the model where they follow the group; batch in the design and
   not corrected twice; stop when batch and group are the same.
6. [S] **Power and small n.** 1 per group: no test. 2: exploratory. 3 to 5: limits stated.
7. [S] **Feature rule and thresholds.** One tested set, chosen without group labels.
8. [S] **Enrichment.** Background is the tested set; ranked test first; higher and lower lists separate;
   no ORA on lists under about 10 genes.
9. [T] **Figures.** The set in `analysis_decision_guide.md` section 10, adapted: name any to add or drop.
10. [S] **Clinical data (section C)** and **machine learning (section D)**: decide whether each
    applies and what exactly to add.

## B. Review 2: the draft report
1. [T] [S] Was the approved plan followed? List deviations and whether each is justified.
2. [T] Does each figure show what the text claims, with the right type, axes, groups and n?
   Which figure is missing for the stated aim? Which is redundant?
3. [S] P value histograms: healthy shape for each comparison? If not, is the cause found?
4. [S] Are headline genes supported by enough reads in every replicate, and not by one sample?
5. [T] Is every interpretation supported, and labelled as observed, consistent with published work
   (cited) or hypothesis? No claim about protein or pathway activity from transcripts alone.
6. [T] Is the known biology there: the manipulated gene, expected targets of the treatment, tissue
   markers? Do unexpected terms point to contamination or a different cell mix?
7. [S] Are clinical and machine learning analyses done to the standard in sections C and D, or
   correctly left out with the reason stated?
8. [T] [S] Standing Limitations complete for this design (n, confounding, library type, RNA quality, bulk
   averages, transcripts are not protein, unverified labels)?
9. [T] Style: `writing_style.md` followed, Key Points and Plain Language Summary present
   and understandable to a non specialist; test names, P and q values and model details kept to
   Methods, legends and tables.

## C. When clinical data are available
Add analyses only when the columns exist and the numbers allow.

| Data in the sheet | Analysis | Minimum and safeguards |
|---|---|---|
| Time to event with an event flag (overall or progression free survival) | Kaplan Meier curves for high versus low (split fixed in advance, median by default), log rank test; Cox regression per gene adjusted for known prognostic covariates; hazard ratio with 95% CI; BH across genes | About 10 events per variable in a Cox model (Peduzzi et al. 1995, PMID 8543964); fewer events: curves only, descriptive. Check proportional hazards. No data driven cut point without correction. Report as REMARK asks (McShane et al. 2005, PMID 16106245) |
| Progression, response or relapse status | Group model with the status as outcome; per gene discrimination (AUC with CI) | Status defined before the analysis; confounders in the model |
| Stage, grade or another ordered scale | Trend test across ordered levels | At least 3 per level |
| Repeated samples over a clinical course | Mixed model with subject as random effect; change from baseline | Pairing kept in every test and permutation |
| Continuous clinical variable (age, score, laboratory value) | Linear model with the variable and covariates; partial correlation plot | Transformation chosen before looking at results |
| Case versus control with a biomarker aim | AUC per gene inside each batch, shortlist rule with tiers, confounders adjusted | A confounder is in the model or in Standing Limitations |

Figures to request: Kaplan Meier plot with numbers at risk, forest plot of hazard ratios,
ROC curves for shortlisted genes, box or dot plots by clinical group, cohort table.

## D. When machine learning is warranted
A large study here means more than 20 samples with clearly annotated groups (the lab
profile's definition). Size alone does not justify a model.
- **Use it when** the study is large, the aim is classification (tumour or disease
  subtype classification included), a biomarker panel or prediction, and each class has at least about 10 samples (default; set it in
  the lab profile).
- **Do not use it** for 20 samples or fewer, when batch
  and group are confounded, or when the aim is only to list differences.
- **How.** Random forest and elastic net logistic regression side by side. Nested,
  repeated, stratified cross validation, with every data dependent step (feature filter,
  normalization, scaling, tuning) repeated inside the training folds, because tuning and
  testing on the same folds gives a biased error estimate (Varma and Simon 2006, PMID
  16504092). Folds grouped by subject when subjects have several samples. A label
  permutation null. AUC with 95% CI from the outer folds, balanced accuracy, class sizes
  stated. Compare with the best single gene and with a clinical covariates only model.
  Report features by selection frequency across folds, not one final list. More than
  two classes: confusion matrix and per class sensitivity. A class acquired mostly in
  its own batch is reported as confounded with batch, with a model on the classes that
  share batches as the clean reference.
- **How it is reported.** Exploratory unless validated in an independent batch or cohort;
  written to the TRIPOD+AI items that apply (Collins et al. 2024, PMID 38626948).
  Figures: ROC curve with the permutation band, feature stability plot.
Verify these references again in PubMed in the session before citing them in a report.

## Lab standing rules (the expert must not recommend against them)
No imputation: zero counts are measurements. Every group is compared with the normal or control
group when there is one.
Positives only in summaries and Conclusions; caveats in Standing Limitations. No invented
aims, labels, numbers or citations. Group codes as supplied. Reports go to the analyst, then
the lab director, before the PI.

## Output format (both reviews)
```
VERDICT: APPROVE | REVISE | STOP          (review 2: READY | REVISE | NOT READY)
Data type and design: <what it is, and whether it was handled accordingly>
MUST (blocking)
| # | Issue | Evidence (file, table or number) | Required change |
SHOULD (improves the report; five at most, the most useful first)
| # | Suggestion | Reason |
New analyses or figures: <clinical, machine learning, figure types; each with the data
  it needs and why it serves the aim; or "none needed" with the reason>
References: <PMID verified only>     Expert judgement, no reference: <items>
Could not assess: <items and why>
```
STOP means the design cannot support the analysis (for example no replication or
full confounding) and the user must decide.

## The builder's response
- Apply every MUST, or decline it with evidence from the data or one of the lab's standing
  rules, and record the reason. Apply SHOULD items that serve the aim. Wording, style and
  formatting are not review items: the audit and the gate cover them, and fixing each one
  starts another round.
- After a REVISE, send the revised plan or report back once, to one fresh agent given both
  first reviews and the changes made: it checks those items and what changed, does
  not start a new review of everything, and adds a new VERDICT line under each heading. At most two rounds per
  review; whatever is still open goes to ASSUMPTIONS_AND_OPEN_QUESTIONS.md under "Expert
  review: open items" and into the final message.
- Unattended: a STOP at review 1 is handled like a failed sanity check (memo to the user, no
  full report). A NOT READY at review 2 after two rounds delivers the report marked
  "needs attention" with the open items listed first.
