# Manuscript results: exploratory AI pseudo-annotation

Two independent local language-model runs generated exploratory pseudo-labels for 190 records using separate prompts and models, without access to BERTopic assignments or topic terms. Annotator A labeled 189/190 records and Annotator B labeled 190/190. These are AI-generated pseudo-labels, not human annotations.

Compared with BERTopic assignments, Annotator A's available labels (n=189) yielded ARI=0.049671 and arithmetic NMI=0.269770; Annotator B's available labels (n=190) yielded ARI=0.029524 and arithmetic NMI=0.199076. Only each annotator's missing topic labels were excluded, and BERTopic noise (-1) was retained. These are exploratory comparisons against AI pseudo-label partitions, not human-grounded clustering results.

AI-to-AI relevance agreement was Cohen's kappa=0.443159 (n=189/190; raw agreement=0.783069). AI-to-AI broad-topic agreement was Cohen's kappa=0.260308 (n=189/190; raw agreement=0.555556). These quantify model-to-model agreement only. No genuine independent framework relevance predictions were found, so classification accuracy, precision, recall, and F1 are unavailable.

Previously verified coherence results remain unchanged: mean C_v=0.433423, sliding-window NPMI=-0.243980, and historical document-level NPMI=-0.2757 (a different estimator).
