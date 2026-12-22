# Lab profile (fill this in once before the first report)

The skill reads this file first. Every rule in the skill that says "lab profile"
takes its value from here. Leave a field empty and the skill asks for it (or, in an
unattended run, lists it as an open item); it never invents a value.

## Who and where
- Lab name (cover heading "<Lab name> Report" and running header):
- Institution:
- Analyst (data analysis and report preparation), with title:
- Supervisor or scientific director who reviews reports before they go out:
- Review chain (default): analyst, then lab director, then the PI. Reports are never
  sent to a client or PI by the agent.

## Contributions paragraph (printed on the cover of every report)
Write the exact text here. The skill prints it word for word after the PI sentence
"The principal investigator of this project is Dr. <PI>." and changes only the sentence
on RNA preparation and sequencing, which follows the project's own documents.
- Default sentence on RNA preparation and sequencing (used when the project files do not say; keep the
  words "RNA preparation and sequencing were performed", which the gate looks for):
- Sentence on data analysis and report preparation (who):
- Sentence on supervision (who, program, institution):

## Folders
- Input folders (say whether they are read only):
- Output folder pattern (default: `<project folder>/Report_<YYYYMMDD>/`, script at the top
  level, everything else under `Report_output/`):
- Where method documents live when they are not in the project folder (optional), and how
  files are named there:
- Earlier pipelines or scripts worth reusing (optional):

## House rules (defaults shown; edit to your practice)
- Imputation: none. Zero counts are measurements.
- Normal or control group: when one exists, every other group is compared with it, and
  the named group against normal is the primary comparison.
- Large study for machine learning: more than 20 samples with clearly annotated groups;
  about 10 samples per class at least.
- Significance: BH adjusted P (q) < 0.05 with at least 1.5 fold (|log2FC| >= 0.585); say here if you use 2 fold.
- Feature rule: at least 10 reads in at least as many samples as the smallest group.
- Staff or wording from other report types that must not appear in an RNA-seq report (separate with ;):
- AI disclosure printed on the cover (default text): "AI was used in preparation of this
  document. AI may make mistakes."
- Writing style reference: `writing_style.md` (replace it with your own house style if
  you have one).

## Project instructions (optional, one block per project)
Decisions made for a named project (runs to exclude, group meanings, the primary
comparison, required figures). The skill applies them and records each as the user's
decision, not as an assumption.
