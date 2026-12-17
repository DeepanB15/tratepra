"""Shared paths and helpers for the reviewer 2 evaluation."""
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "backend" / "evaluation_data"
RESULTS = BASE / "bertopic_results"
HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
FIGURES = HERE / "figures"
TEMPLATES = HERE / "templates"
INPUTS = HERE / "inputs"
for _p in (OUT, FIGURES, TEMPLATES, INPUTS):
    _p.mkdir(parents=True, exist_ok=True)

def read_json(path):
    with path.open(encoding="utf-8") as f: return json.load(f)

def write_json(path, value):
    with path.open("w", encoding="utf-8") as f: json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)

def read_csv(path):
    import pandas as pd
    return pd.read_csv(path, encoding="utf-8-sig", keep_default_na=True)

def write_csv(path, rows, columns=None):
    if hasattr(rows, "to_csv"):
        rows.to_csv(path, index=False, encoding="utf-8-sig")
    else:
        rows = list(rows)
        if columns is None: columns = list(rows[0]) if rows else []
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=columns); w.writeheader(); w.writerows(rows)

def write_text(path, value): path.write_text(value.rstrip()+"\n", encoding="utf-8")

def markdown_table(headers, rows):
    def esc(x): return str(x).replace("|", "\\|").replace("\n", " ")
    return "| " + " | ".join(headers) + " |\n|" + "|".join(["---"]*len(headers))+"|\n" + "\n".join("| "+" | ".join(esc(x) for x in row)+" |" for row in rows)
