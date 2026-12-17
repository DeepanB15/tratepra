# AI-assisted exploratory evaluation

**Exploratory AI-generated pseudo-labels only. These are not human annotations, human validation, or validated Tratepra classifier predictions.**

## Source alignment and isolation

The original corpus contains 190 documents and 190 unique document IDs. The BERTopic assignment file contains 190 records with an exact ID match to the corpus. The saved topic-term file contains 16 non-noise topic representations. Both local models received only document ID, title, description, and normalized text; the prompts and payload excluded BERTopic assignments, topic IDs, and topic terms. Noise assignment (-1) was retained as a machine cluster in ARI/NMI.

## Models, labels, and failures

- Annotator A: `qwen2.5:3b` (digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`), 189/190 labels.
- Annotator B: `llama3.2:latest` (digest `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`), 190/190 labels.
- Ollama `0.40.22`; temperature 0, seed 42, top_p 0.9, batches of 8. Independent prompts, full text, schema, parameters, and model metadata are in `outputs/run_metadata.json`.
- Annotator A missing labels: 1; Annotator B missing labels: 0. Missing responses were not filled or fabricated.

Class distributions across each annotator's nonmissing labels are saved in `outputs/ai_assisted_metrics.json`. Explicit `Uncertain` labels were retained.

## AI-to-AI agreement

These are comparisons between two model outputs, not human inter-annotator reliability. Pairwise records missing either label are excluded. Relevance: n=189/190, missing pairs=1, Cohen's kappa=0.443159, raw agreement=0.783069. Paired class distributions A/B: {'Relevant': 141, 'Not relevant': 43, 'Uncertain': 5} / {'Relevant': 145, 'Not relevant': 30, 'Uncertain': 14}.

Broad topic category uses the same fixed categorical taxonomy for both models: n=189/190, missing pairs=1, Cohen's kappa=0.260308, raw agreement=0.555556. Paired class distributions A/B: {'AI models and capabilities': 28, 'AI agents and developer tools': 1, 'AI applications by domain': 99, 'AI infrastructure and hardware': 8, 'AI research and science': 2, 'AI business and workplace': 0, 'AI governance and policy': 2, 'AI safety, ethics, and society': 0, 'Technology careers and guides': 1, 'Other': 44, 'Uncertain': 4} / {'AI models and capabilities': 0, 'AI agents and developer tools': 1, 'AI applications by domain': 132, 'AI infrastructure and hardware': 3, 'AI research and science': 5, 'AI business and workplace': 2, 'AI governance and policy': 0, 'AI safety, ethics, and society': 5, 'Technology careers and guides': 3, 'Other': 25, 'Uncertain': 13}. Full confusion matrices are in `outputs/confusion_matrix.csv`.

## Exploratory clustering comparison

Assignments and each pseudo-topic set were joined by document ID. For each comparison, only that annotator's missing topic labels were excluded; no other records were dropped. ARI is adjusted Rand index; NMI is normalized mutual information with arithmetic averaging. Noise (-1) is included as a machine cluster.

- Annotator A: n=189/190; missing=1; machine clusters=17; pseudo-topic classes=9; ARI=0.049671; arithmetic NMI=0.269770.
- Annotator B: n=190/190; missing=0; machine clusters=17; pseudo-topic classes=9; ARI=0.029524; arithmetic NMI=0.199076.

These exploratory scores compare machine clusters with AI-generated pseudo-label partitions, not human-grounded clustering performance.

## Classification

**Not computable.** No independent binary relevance prediction from the Tratepra framework was found. BERTopic assignments are not relevance predictions. Accuracy, precision, recall, and F1 are unavailable; no heuristic proxy was used.

## Preserved coherence results

Previously verified results were preserved and not recalculated: mean C_v **0.433423**, mean sliding-window NPMI **-0.243980**, and historical document-level NPMI **-0.2757**. The two NPMI values use different estimators.

## Limitations

LLM labels may be inconsistent or incorrect. AI-to-AI agreement and pseudo-label clustering comparisons are exploratory and do not establish human reliability, ground truth, or classifier accuracy. Human review remains necessary for human-validation claims. No original corpus, assignment, topic-term, coherence, or human annotation files were modified.
