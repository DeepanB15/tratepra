import csv
from pathlib import Path
from openpyxl import load_workbook

root = Path.cwd()
dataset_dir = root / "research" / "evaluation" / "dataset"
screening_file = root / "research" / "evaluation" / "screening" / "Tratepra_Candidate_Screening_Event_Deduplicated.xlsx"

corpus_file = dataset_dir / "candidate_corpus.csv"
article_file = dataset_dir / "candidate_article_content.csv"
output_file = dataset_dir / "evaluation_candidates.csv"

def read_csv(path):
    for encoding in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unsupported CSV encoding: {path}")

def clean(value):
    return str(value).strip() if value is not None else ""

# Load original candidate corpus
corpus = read_csv(corpus_file)

# Load screening inventory
wb = load_workbook(screening_file, read_only=True, data_only=True)
ws = wb["Screening Inventory"]
rows = ws.iter_rows(values_only=True)
headers = [clean(x) for x in next(rows)]
screening = {}

for values in rows:
    record = dict(zip(headers, values))
    doc_id = clean(record.get("id"))
    if doc_id:
        screening[doc_id] = record

# Load article extraction outcomes, if available
article_records = read_csv(article_file) if article_file.exists() else []
article_by_id = {}

for record in article_records:
    doc_id = clean(record.get("id") or record.get("document_id"))
    if doc_id:
        article_by_id[doc_id] = record

output = []

for doc in corpus:
    doc_id = clean(doc.get("id") or doc.get("document_id"))
    review = screening.get(doc_id, {})
    article = article_by_id.get(doc_id, {})

    article_text = clean(
        article.get("article_text")
        or article.get("extracted_text")
        or article.get("text")
    )

    output.append({
        "document_id": doc_id,
        "title": clean(doc.get("title")),
        "description": clean(doc.get("description")),
        "publisher": clean(doc.get("publisher")),
        "published_at": clean(doc.get("published_at")),
        "url": clean(doc.get("url")),
        "candidate_topic": clean(review.get("Candidate topic")),
        "review_priority": clean(review.get("Title-based review priority")),
        "preliminary_decision": clean(review.get("Screening decision")) or "Pending",
        "screening_reason": clean(review.get("Screening reason")),
        "event_group": clean(review.get("Event / duplicate group")),
        "full_text_review_needed": clean(review.get("Full-text review needed")),
        "article_text_available": "yes" if article_text else "no",
        "ground_truth_status": "pending_manual_validation",
        "final_relevance_label": "",
    })

fields = list(output[0].keys()) if output else []

with output_file.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output)

decisions = {}
for row in output:
    decision = row["preliminary_decision"] or "Pending"
    decisions[decision] = decisions.get(decision, 0) + 1

print(f"Created: {output_file}")
print(f"Candidate records: {len(output)}")
print(f"Matched screening records: {sum(1 for r in output if r['preliminary_decision'] != 'Pending')}")
print(f"Article text available: {sum(1 for r in output if r['article_text_available'] == 'yes')}")
print("Preliminary screening decisions:")
for decision, count in sorted(decisions.items()):
    print(f"  {decision}: {count}")
print("Final relevance labels: left blank for manual validation")
