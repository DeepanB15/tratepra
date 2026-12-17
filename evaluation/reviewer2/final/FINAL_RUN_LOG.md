# Final run log

## Commands executed

- `python evaluation/reviewer2/final/one_run.py`
- The consolidated runner invoked `python evaluation/reviewer2/run_all.py --reuse-coherence`.
- `run_all.py --reuse-coherence` reran validation, classification, clustering and agreement stages, then checked the existing coherence JSON/CSV consistency without recalculating coherence, as requested.
- A prior targeted search inspected Desktop, Downloads, Documents, project evaluation and backup-like directories for relevant workbook/export names. The candidate 60-row workbook and all sheets were read and ID/label-validated.
- Alternate validation workbook copies were inspected; their human fields were blank. Tratepra ZIP backups in Downloads were inspected by archive listing and contained no spreadsheet/CSV annotation artifacts.

## Scripts changed or added for this run

- `evaluation/reviewer2/run_all.py`: added `--reuse-coherence` validation so the completed coherence method need not be rerun.
- `evaluation/reviewer2/final/one_run.py`: added consolidated orchestration, annotation recovery/reconciliation, blinded stratified reviewer workbook, metrics JSON/CSV and final reports.

## Package versions

{
  "pandas": "3.1.2",
  "numpy": "2.5.5",
  "scikit-learn": "1.5.2",
  "gensim": "4.4.0",
  "scipy": "1.18.1",
  "openpyxl": "3.1.5"
}

## Pipeline output

See `full_pipeline_execution.log`. Exit code was 0. Coherence consistency checks passed: 190 corpus records, 16 topic scores, topic means match the summary, representation checks true, historical NPMI recomputation matches -0.2757.

## Warnings and errors

The successful consolidated run had no pipeline errors. During runner construction, a sample/assignment merge-column collision and report variable-scope error were encountered and fixed before the successful run. Human evidence gaps are recorded as NOT COMPUTABLE or PENDING HUMAN INPUT in the final status files. Original corpora, model outputs and workbooks were read-only inputs and were not edited.

## Generated final files

- `FINAL_QUANTITATIVE_EVALUATION_REPORT.md`
- `final_metrics.json`
- `annotation_reconciliation.csv`
- `second_reviewer_30_documents.xlsx`
- `second_reviewer_sample_mapping.csv`
- `evaluation_results.csv`
- `FINAL_RUN_LOG.md`
- `FINAL_STATUS.md`
- `full_pipeline_execution.log`
- `second_reviewer_sample_mapping.csv`
- `one_run.py`
