# Human annotation guidelines

Annotate the document from its title and description (open the linked source when available and needed). Do not use the model topic ID, keywords, or probabilities to decide the human labels. Use `Uncertain` when evidence is insufficient; do not guess.

## AI trend relevance

- **Relevant:** AI/ML is a substantive subject, capability, application, research result, policy issue, or societal impact.
- **Not relevant:** AI is absent or incidental and is not the subject of the reported event.
- **Uncertain:** title/description do not establish the subject or contain conflicting evidence.

Examples: a report on a new language model is Relevant; an unrelated company story with AI only in a passing comparison is Not relevant; a headline mentioning “AI” without enough context is Uncertain.

## Human topic category taxonomy

Choose the best-supported single category; use Other only for a substantive topic outside these categories, and Uncertain when the evidence cannot distinguish a category.

- AI models, capabilities, and agents
- AI applications by domain (health, education, finance, security, science, public services, etc.)
- AI infrastructure and hardware
- AI business adoption and labor
- AI governance, policy, and regulation
- AI ethics, safety, and societal impact
- AI research and methods
- Other
- Uncertain

Use a specific domain only when the story's main contribution is that domain's AI application. Do not create document-specific categories.

## Cluster match

Use **Match** if the article's main subject is consistent with the semantic topic represented by the assigned cluster; **Mismatch** if clearly inconsistent; **Uncertain** when the topic is mixed or evidence is insufficient; **Not applicable** for noise topic -1. This is a separate judgment from AI relevance.

Record reviewer ID, notes, and date as appropriate. Two reviewers must annotate shared documents independently before agreement is computed. The provided second-reviewer template is intentionally blank for those judgments.
