# Expert review (targeted metabolomics)

An independent targeted metabolomics expert agent checks the work twice: the analysis plan before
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
- Give it file paths only: this file, `analysis_decision_guide.md`, the staged result
  files, sample sheet and method document, the `inspect_folder.py` output, and
  `analysis_plan.md` (review 1) or the draft PDF, R script, workbook and figures folder
  (review 2).
- Its prompt: "You are a senior targeted metabolomics and clinical mass spectrometry scientist reviewing work
  from a mass spectrometry lab. Follow <path to this file>, section <A or B>.
  Read only; edit nothing. Return the output format exactly. Support any scientific claim
  with a PubMed verified reference or mark it as expert judgement."
- Save each review as `EXPERT_REVIEW_plan.md` and `EXPERT_REVIEW_report.md` in the output
  folder, with the builder's response to every item.

## What the builder writes first: `analysis_plan.md`
One page, before any test is run: aim (PI's words or "not stated"); species, matrix and
units; analytes and panel; platform and quantification (calibration, internal standards)
as the method document states them; samples, subjects, groups and n per group; the
experimental unit (animal, litter, patient); batches and how they relate to groups; QC
material and its results; values below LLOQ or above ULOQ and their handling; every
comparison and its test; ratios with their citation; multiple testing families; figure
list; clinical variables available and the analyses planned for them; the machine
learning decision with its reason; what cannot be answered with this design.

## A. Review 1: the analysis plan
Check and answer each point.
1. **Data type handled accordingly.** Targeted, quantitative data: units and molecular
   weights checked; concentrations inside the calibrated range; values below LLOQ counted
   and handled as censored when frequent, never silently replaced; QC and blank results
   read before any statistics; internal standard signal checked when the files hold it.
2. **Batches.** The same QC material agrees between batches; when it does not, the
   analyte is provisional and batches are shown side by side, not pooled behind a batch
   term. Groups balanced across batches or the limit stated.
3. **Unit of analysis.** Animals within litters, repeated samples per patient and paired
   matrices handled at the right level.
4. **Comparisons answer the aim.** Primary analytes and comparison named before testing;
   the rest exploratory; ratios only with a cited rationale and computed per sample.
5. **Tests.** Log scale, the right test for the design in `analysis_decision_guide.md`,
   multiple testing within families, effect sizes with confidence intervals; small n
   called exploratory.
6. **Pathway context.** No over representation analysis on a small targeted panel;
   pathway meaning comes from cited literature on the measured analytes.
7. **Figures.** Individual values shown (dot plots, not bars alone), fold change forest
   plot, heatmap and PCA when the panel is large enough, QC plots, paired or time course
   plots when the design has them. Name any figure to add or drop.
8. **Clinical data (section C)** and **machine learning (section D)**: decide whether each
   applies and what exactly to add.

## B. Review 2: the draft report
1. Was the approved plan followed? List deviations and whether each is justified.
2. Does each figure show what the text claims, with the right type, axes, units, groups
   and n? Which figure is missing for the stated aim? Which is redundant?
3. Is every interpretation supported by the result shown, labelled as observed,
   consistent with published work (cited) or hypothesis? Are reference values matched
   for species, age and matrix, or stated as unavailable?
4. Are QC, batch and LLOQ findings carried into the conclusions they limit?
5. Are clinical and machine learning analyses done to the standard in sections C and D,
   or correctly left out with the reason stated?
6. Standing Limitations complete for this design?
7. Style: `writing_style.md` followed, Key Points and Plain Language Summary present
   and understandable to a non specialist; Results read as findings for biologists, with
   test names, P and q values and model details kept to Methods, legends and tables.

## C. When clinical data are available
Add analyses only when the columns exist and the numbers allow.

| Data in the sheet | Analysis | Minimum and safeguards |
|---|---|---|
| Time to event with an event flag (overall or progression free survival) | Kaplan Meier curves for high versus low (split fixed in advance, median by default), log rank test; Cox regression per analyte adjusted for known prognostic covariates; hazard ratio with 95% CI; BH across analytes | About 10 events per variable in a Cox model (Peduzzi et al. 1995, PMID 8543964); fewer events: curves only, descriptive. Check proportional hazards. No data driven cut point without correction. Report as REMARK asks (McShane et al. 2005, PMID 16106245) |
| Progression, response or relapse status | Group test with the status as outcome; per analyte discrimination (AUC with CI) | Status defined before the analysis; confounders in the model |
| Stage, grade or another ordered scale | Trend test across ordered levels | At least 3 per level |
| Repeated samples over a clinical course | Mixed model with subject as random effect; change from baseline | Pairing kept in every test and permutation |
| Continuous clinical variable (age, score, laboratory value) | Linear model with the variable and covariates; partial correlation plot | Transformation chosen before looking at results |
| Case versus control with a biomarker aim | AUC per analyte inside each batch, confounders adjusted, shortlist rule stated | Reference ranges matched for species and age |

Figures to request: Kaplan Meier plot with numbers at risk, forest plot of hazard ratios,
ROC curves for shortlisted analytes, box or dot plots by clinical group, cohort table.

## D. When machine learning is warranted
A large study here means more than 20 samples with clearly annotated groups (the lab profile's
definition). Size alone does not justify a model.
- **Use it when** the study is large, the aim is classification, a biomarker panel or
  prediction, and each class has at least about 10 samples (default; set it in the lab profile).
- **Do not use it** for 20 samples or fewer, for panels of fewer than about 10 analytes
  (a single analyte or ratio with its AUC is clearer), when batch and group are
  confounded, or when the aim is only to list differences.
- **How.** Random forest and elastic net logistic regression side by side. Nested,
  repeated, stratified cross validation, with every data dependent step (feature filter,
  scaling, any imputation, tuning) repeated inside the training folds, because tuning and
  testing on the same folds gives a biased error estimate (Varma and Simon 2006, PMID
  16504092). Folds grouped by subject when subjects have several samples. A label
  permutation null. AUC with 95% CI from the outer folds, balanced accuracy, class sizes
  stated. Compare with the best single analyte and with a clinical covariates only model.
  Report features by selection frequency across folds, not one final list.
- **How it is reported.** Exploratory unless validated in an independent batch or cohort;
  written to the TRIPOD+AI items that apply (Collins et al. 2024, PMID 38626948).
  Figures: ROC curve with the permutation band, feature stability plot.
Verify these references again in PubMed in the session before citing them in a report.

## Lab standing rules (the expert must not recommend against them)
Values below LLOQ are replaced by LLOQ/2 only with the user's agreement.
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
STOP means the data cannot support the analysis (for example a failed batch, unknown
units or full confounding) and the user must decide.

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
