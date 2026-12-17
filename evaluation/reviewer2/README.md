# Reviewer 2 evaluation

This package evaluates the identified 190-record experiment in `backend/evaluation_data/`. It never treats BERTopic IDs as relevance predictions or automated phrase rules as human annotations.

Run from the repository root on Windows:

```powershell
python -m pip install -r evaluation/reviewer2/requirements-evaluation.txt
.\evaluation\reviewer2\RUN_EVALUATION.ps1
```

The current environment may lack optional metric/plotting packages. The runner records unavailable methods rather than inventing values. Complete `templates/human_annotation_template.csv` with first-reviewer labels and `templates/second_reviewer_template.csv` independently for at least 30 shared documents, then rerun. Generated templates are recreated from source workbooks on each run; preserve completed annotations in a separately managed copy and merge them to the human annotation input before rerunning.

Outputs are under `outputs/`; figures are written only when their required plotting dependency and valid data exist. See `EVALUATION_PROTOCOL.md` and `ANNOTATION_GUIDELINES.md` before annotation.
