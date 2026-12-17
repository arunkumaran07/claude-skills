# Method documents and facility method forms

## Where they come from
The method document is a .docx (or text file) in the project folder or, if the facility
profile names one, a file from the facility's method library. A method library is read
only: copy the one file needed, never edit or move anything there. When the project
folder has no method document, look in the library by investigator name and the latest
date on or before the data date, and report which file was used and how well it matched.
If no method document can be found, ask (unattended: the project waits for it).

## Layout of a method form
Many facilities collect methods on a form: a Word table of two columns, field | value,
sometimes followed by a list of every instrument, LC system and column the facility owns.
Run `scripts/parse_mm_form.py <form.docx>` and read all of it. Typical fields: sample
names, date, investigator name, PI or company name, acknowledgment, the preparation steps
(lysis, reduction, alkylation, digestion, elution, desalting, drying, resuspension), mass
spectrometer, liquid chromatography system, column, buffers, MS method, software,
database searched, search parameters, and for DIA forms fractionation and enrichment
with a second block for the library runs.

## Rules
1. **Never paste the table.** Convert every used row into past tense paragraphs in
   Materials and Methods. Use the field contents only; do not add reagents, amounts or
   steps that are not in the form, the method text file or the search engine export.
2. **PI** comes from the PI or company row. Write it as "Dr. <First Last>" with the
   institution as written when the row gives one. It is the PI line on the cover and the
   PI sentence in Contributions. If the row is empty, ask (or, unattended, list it as an
   open item and use the PI part of the project folder name).
3. **Contributions** use the wording in `facility_profile.md`, word for word, in this
   order:
   - "The principal investigator of this project is Dr. <PI>." (from the PI row)
   - "Samples were provided by <Investigator Name>." (when the investigator is not the PI)
   - The three profile sentences: sample preparation and measurement; data analysis and
     report preparation; supervision.
   Only the sentence on sample preparation and measurement may change, and only on
   evidence: when the acknowledgment row or the method document names other people or
   another site (for example samples digested in the client's laboratory), write that for
   the part it covers and keep the facility staff for the rest. The analyst sentence and
   the supervision sentence are always present, word for word. If the profile is empty,
   ask; never invent names.
4. **Sample names** in the form are the client's names: cross check them with the sample
   sheet and the data file names, use them for group labels only where they agree, and
   list any mismatch.
5. **An options list below the table is not evidence.** A list of the facility's
   instruments, LC systems and columns says what the facility owns, not what was used.
   Never take an instrument or column from it.
6. **Empty rows and placeholders** (instrument, LC system, software, database left blank;
   "XX Da") are filled only from evidence in the data: the search engine export (Proteome
   Discoverer `*_Methods.txt`, `*_SearchParameters.txt` and `*_InputFiles.txt`; Spectronaut
   setup and parameter files; DIA-NN log; MaxQuant parameters.txt), or the method text
   file the form points to. Name the source in Methods. Anything still unknown goes to
   the open items, never guessed.
7. **Template defaults that contradict the data.** Forms often carry a default
   chromatography row. If the data show another LC system (file names, instrument method),
   do not copy the row: describe the LC system from the evidence and list the column as
   an open item.
8. **Conflicts inside the form** (free text against the step rows, for example two
   different reagent concentrations) are listed as open items; do not choose silently.
9. **DIA forms with two blocks.** The sample runs block describes the quantified data; the
   library block (fractionation, enrichment, DDA runs, library software) describes only
   how the spectral library was built. Write them as two paragraphs.
10. **Search parameters** in a form are a template. When the search engine export gives
    the settings, use the export and note any difference from the form.
11. **Fix only obvious typos** ("Enyme" to "enzyme", bead size "2 uM" to "2 um", "ug" to
    the micro sign), spell out reagent abbreviations at first use (DTT, TCEP, TEAB, ACN,
    SDS, TFA) and add them to Table 1. Ranges as "1:50 to 1:100", never with dashes. Keep
    the script ASCII (`\textmu{}`, `\textdegree{}`).
12. **Date** on a form is the submission date; the data acquisition date comes from the
    data files. Report both in the Study Overview.

## Example (preparation rows to a paragraph)
Form rows: Reduction 10 mM DTT, 60 C, 1 hr | Alkylation 20 mM iodoacetamide, RT, 45 min in
dark | Digestion trypsin, 2 ug per sample, 1:50-1:100, 37 C overnight | Dry | Desalting C18
tips | Dry | Resuspend 2% ACN, 0.1% formic acid.

Paragraph: "Proteins were reduced with 10 mM dithiothreitol (DTT) at 60 C for 1 h and
alkylated with 20 mM iodoacetamide at room temperature for 45 min in the dark. Proteins
were digested overnight at 37 C with trypsin (2 ug per sample, enzyme to protein ratio
1:50 to 1:100). Peptides were dried, desalted with C18 tips, dried again and resuspended
in 2% acetonitrile (ACN) with 0.1% formic acid." (In the report write the degree and
micro signs with `\textdegree{}` and `\textmu{}`.)
The LC-MS/MS paragraph then comes from the data evidence (rules 6 and 7), not from the
form's default chromatography row.
