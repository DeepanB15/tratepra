import pandas as pd
import os

base = "evaluation_data"
result_dir = os.path.join(base, "bertopic_results")

corpus = pd.read_csv(
    os.path.join(base, "corpus.csv"),
    encoding="utf-8-sig"
)

assignments = pd.read_csv(
    os.path.join(result_dir, "topic_assignments.csv"),
    encoding="utf-8-sig"
)

terms = pd.read_json(
    os.path.join(result_dir, "topic_terms.json"),
    typ="series"
)

review = corpus.merge(
    assignments[["document_id", "topic_id", "topic_probability"]],
    on="document_id",
    how="inner",
    validate="one_to_one"
)

review["model_keywords"] = review["topic_id"].apply(
    lambda t: ", ".join(terms.get(str(int(t)), []))
    if int(t) != -1 else "NOISE"
)

review["human_topic_label"] = ""
review["human_relevant"] = ""
review["human_notes"] = ""

review = review.sort_values(
    ["topic_id", "published_at"]
)

output = os.path.join(
    result_dir,
    "human_topic_validation.csv"
)

review.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("Review sheet created:", os.path.abspath(output))
print("Documents:", len(review))
print("Topics including noise:", review["topic_id"].nunique())
print("\nDocuments per topic:")
print(review.groupby("topic_id").size().to_string())
