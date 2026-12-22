# Claude skills for omics labs

Three skills that teach Claude to turn a project folder of proteomics, metabolomics or RNA-seq results into a
comprehensive report that can be adopted for a manuscript draft: an R script that regenerates everything, figures, a PDF report and a
results workbook, with an expert style review and a numeric audit before handover.

| Skill | Use it for |
|---|---|
| [`proteomics-report`](skills/proteomics-report) | DIA or DDA proteomics (Spectronaut, DIA-NN, FragPipe, MaxQuant, Proteome Discoverer), including IP, AP-MS, BioID and TurboID, and pathway enrichment |
| [`metabolomics-report`](skills/metabolomics-report) | Targeted metabolomics and small molecule LC-MS/MS results in Excel |
| [`rnaseq-report`](skills/rnaseq-report) | Bulk RNA-seq gene counts (featureCounts, STAR, HTSeq, Salmon, RSEM, nf-core/rnaseq or Excel), human, mouse or rat: quality checks, differential expression and pathway enrichment |

## Install

### Claude apps

**1. Download the ready-to-upload ZIP** for the skill you want:

- [proteomics-report.zip](https://github.com/arunkumaran07/claude-skills/raw/main/packages/proteomics-report.zip)
- [metabolomics-report.zip](https://github.com/arunkumaran07/claude-skills/raw/main/packages/metabolomics-report.zip)
- [rnaseq-report.zip](https://github.com/arunkumaran07/claude-skills/raw/main/packages/rnaseq-report.zip)

> **Do not use GitHub's green Code > Download ZIP button for this.** That file wraps the
> whole repository in one folder, and Claude rejects an upload when the folder name does
> not match the skill name.

**2. Upload it without unzipping it.** In Claude, click Plugins in the sidebar, then Add >
Upload plugin, and choose the ZIP. If your sidebar shows Customize instead, go to
Customize > Skills, click "+", then Create skill > Upload a skill
([official instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude)).
Upload each skill separately. Code execution and file creation must be turned on.

### Claude Code

Copy a skill folder into your personal skills folder
([documentation](https://code.claude.com/docs/en/skills)):

```bash
cp -r skills/proteomics-report skills/metabolomics-report skills/rnaseq-report ~/.claude/skills/
```

## Set up once

Fill in `references/lab_profile.md` in each skill before the first report: lab
name, analyst, supervisor, contributions wording, folders and house rules. Anything left
empty, Claude asks for; it is told never to invent it.

## Use

Point Claude at a project folder that holds the results file, the sample sheet and the
method document, and ask, for example:

> Analyse the proteomics project in this folder and prepare the report.

For RNA-seq, start from the raw gene counts. The skill does not align reads, and it never uploads FASTQ or BAM
files, because human ones carry the donor's genotype.

## Try the worked examples

The metabolomics skill includes an example on synthetic data (not from any real study). It
needs R, LaTeX and Python with `numpy` and `openpyxl`; the R packages are listed in step 3
of its `SKILL.md`.

```bash
cd skills/metabolomics-report/assets
python3 make_example_data.py example_project
PROJECT_DIR=example_project Rscript example_two_matrix_group_report.R
```

The RNA-seq skill includes an example on public data (Bioconductor package airway, GEO GSE52778). On Debian or
Ubuntu, as root, the first line installs R and the packages:

```bash
cd skills/rnaseq-report
bash scripts/setup_r.sh human
/opt/rnaseq/bin/Rscript assets/make_example_data.R example_project
RNA_IN=example_project RNA_OUT=example_project SKILL_ASSETS=assets /opt/rnaseq/bin/Rscript assets/example_paired_report.R
```

## Before you rely on a report

AI can make mistakes. The skills build in checks, but a qualified person must review every
analysis, number, reference and sentence before a report is sent out. The default
thresholds and rules reflect one way of working; edit them to match your own practice. Do
not upload patient identifiable or confidential data unless your institution allows it.

## License

[MIT](LICENSE)
