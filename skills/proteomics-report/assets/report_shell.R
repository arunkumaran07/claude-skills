## =============================================================================
## Report shell: cover page, contents page and PDF rendering
## Shared by the metabolomics and proteomics reports so that every report opens
## with the same first page ("<Lab name> Report" heading, title,
## PI line, method subtitle, Contributions, Summary of Findings, AI disclosure,
## footer lines).
##
## Usage inside a project script (after the analysis has created its objects):
##   source("report_shell.R")
##   cover <- list(lab = "Your Lab", title = "...", pi = "Dr. A and Dr. B", subtitle = "...",
##                 contributions = "...", summary = "...",
##                 materials = "48 plasma samples | 24 subjects | 1,850 protein groups (1,200 tested)",
##                 dataset = "<data file name without extension>",
##                 header_right = "Short running title")
##   body <- r"---[ # Study Overview ... ]---"      # R Markdown body, numbers inline
##   render_report(cover, body, figures = list.files(fig_dir, "\\.pdf$", full.names = TRUE),
##                       out_dir = out_dir, out_file = "Project_Report.pdf")
## Keep this file ASCII only. Write micro as `r mu` (mu <- "\\textmu{}").
## =============================================================================

if (!exists("%||%")) `%||%` <- function(a, b) if (is.null(a) || length(a) == 0) b else a
ai_disclosure_default <-
  "AI was used in preparation of this document. AI may make mistakes."
latex_escape <- function(x) gsub("([&%$#_{}])", "\\\\\\1", x)

header_tex <- function(header_right, lab = "Lab") {
  gsub("@@LAB@@", latex_escape(lab), fixed = TRUE, x = paste0(r"---[
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\usepackage{textcomp}
\DeclareUnicodeCharacter{00B5}{\textmu}
\DeclareUnicodeCharacter{2265}{\ensuremath{\geq}}
\DeclareUnicodeCharacter{2264}{\ensuremath{\leq}}
\DeclareUnicodeCharacter{2212}{-}
\usepackage{float}
\usepackage{caption}
\captionsetup{font=small,labelfont=bf,skip=4pt}
\usepackage{lastpage}
\usepackage{totcount}
\regtotcounter{figure}
\regtotcounter{table}
\usepackage{fancyhdr}
\usepackage{titlesec}
\titleformat{\section}{\large\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{12pt}{4pt}
\titlespacing*{\subsection}{0pt}{8pt}{3pt}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.3pt}
\lhead{\small @@LAB@@}
\cfoot{\small Page \thepage\ of \pageref*{LastPage}}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\usepackage{ragged2e}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\centering}
]---", "\\rhead{\\small ", latex_escape(header_right), "}\n"))
}

cover_rmd <- function(cover) {
  generated <- format(Sys.time(), "%Y-%m-%d %H:%M")
  gsub("@@LAB@@", latex_escape(cover$lab %||% "Lab"), fixed = TRUE, x = paste0(r"---[
\thispagestyle{empty}
\begin{center}
{\Large\bfseries @@LAB@@ Report\par}\vspace{6pt}
{\huge\bfseries ]---", latex_escape(cover$title), r"---[\par}\vspace{6pt}
{\Large\bfseries ]---", latex_escape(cover$pi), r"---[\par}\vspace{16pt}
\begin{minipage}{0.9\textwidth}\centering\large
]---", cover$subtitle, r"---[
\end{minipage}\\[10pt]
\rule{0.75\textwidth}{0.4pt}
\end{center}

\section*{Contributions}
\justifying
]---", cover$contributions, r"---[

\section*{Summary of Findings}
]---", cover$summary, r"---[

\section*{Artificial Intelligence (AI) Disclosure}
]---", cover$ai_disclosure %||% ai_disclosure_default, r"---[

\vfill
\begin{center}
\rule{0.75\textwidth}{0.4pt}\\[6pt]
{\bfseries Materials \& Analytes: ]---", latex_escape(cover$materials), r"---[}\\[4pt]
{\bfseries Dataset: ]---", latex_escape(cover$dataset), " | Generated: ", generated, r"---[}\\[4pt]
{\bfseries Report: \pageref*{LastPage} pages | \total{figure} figures | \total{table} tables}
\end{center}

\newpage
\setcounter{tocdepth}{2}
\begingroup\small
\tableofcontents
\listoffigures
\listoftables
\endgroup
\newpage
]---"))
}

render_report <- function(cover, body, figures = character(0), out_dir, out_file,
                                envir = parent.frame(), keep_tex = FALSE) {
  stopifnot(requireNamespace("rmarkdown", quietly = TRUE))
  build_dir <- file.path(tempdir(), paste0("report_build_", as.integer(Sys.time())))
  dir.create(build_dir, recursive = TRUE, showWarnings = FALSE)
  dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)
  # copy figures next to the Rmd: LaTeX cannot include paths with spaces
  if (length(figures)) invisible(file.copy(figures, build_dir, overwrite = TRUE))
  writeLines(header_tex(cover$header_right %||% cover$title, cover$lab %||% "Lab"),
             file.path(build_dir, "header.tex"))
  yaml <- paste0(
"---
output:
  pdf_document:
    latex_engine: pdflatex
    number_sections: true
    fig_caption: true
    keep_tex: ", tolower(keep_tex), "
    includes:
      in_header: header.tex
geometry: margin=2.2cm
fontsize: 11pt
linkcolor: black
urlcolor: blue
---

```{r setup, include = FALSE}
knitr::opts_chunk$set(echo = FALSE, message = FALSE, warning = FALSE,
                      fig.pos = 'H', out.width = '100%')
```
")
  rmd_path <- file.path(build_dir, "report.Rmd")
  writeLines(c(yaml, cover_rmd(cover), body), rmd_path, useBytes = TRUE)
  # build beside the copied figures, then copy the PDF: recent rmarkdown versions run
  # LaTeX in output_dir, where the figures would not be found
  rmarkdown::render(rmd_path, output_file = out_file, output_dir = build_dir,
                    knit_root_dir = build_dir, envir = envir, quiet = TRUE, encoding = "UTF-8")
  stopifnot(file.copy(file.path(build_dir, out_file), file.path(out_dir, out_file), overwrite = TRUE))
  tex <- file.path(build_dir, sub("\\.pdf$", ".tex", out_file))
  if (keep_tex && file.exists(tex)) file.copy(tex, out_dir, overwrite = TRUE)
  invisible(file.path(out_dir, out_file))
}


## Table helper with the report defaults (booktabs, no row names, short caption)
report_table <- function(df, caption, short = NULL, align = NULL, longtable = FALSE,
                        size = 9, ...) {
  rownames(df) <- NULL
  # special characters: kableExtra never escapes the short caption (list of tables), and
  # versions before 1.4.1 (the Ubuntu package) do not escape the caption either
  esc <- function(z) if (is.null(z)) z else gsub("(?<!\\\\)([%&#_$])", "\\\\\\1", z, perl = TRUE)
  short <- esc(short)
  if (packageVersion("kableExtra") < "1.4.1") caption <- esc(caption)
  kableExtra::kbl(df, format = "latex", booktabs = TRUE, caption = caption,
                  caption.short = if (is.null(short)) "" else short, align = align,
                  longtable = longtable, linesep = "", escape = TRUE, row.names = FALSE, ...) |>
    kableExtra::kable_styling(latex_options = c("hold_position", if (longtable) "repeat_header"),
                              font_size = size, position = "center")
}
