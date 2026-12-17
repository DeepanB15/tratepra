# Human review required

**Human screening pending - no final human ground truth established.**

The workbook contains 96 unique priority records. Existing decisions remain preliminary: 48 Include, 40 Needs full-text review, and 8 Exclude. None was converted into a final decision. No AI-assisted recommendation was available for this 257-record candidate corpus, so that field is explicitly marked not available.

All 96 rows currently lack retrieved article text. The Google News RSS article paths are disallowed by `news.google.com/robots.txt`; no link redirects or publisher pages were requested. The RSS title/description are kept separate from article text. Reviewers must not treat either snippet as a full article.

## Your decisions

For each row in `Review_Queue`, fill final human decision (`include`, `exclude`, `uncertain`, `duplicate_event`, or `insufficient_evidence`), human reviewer ID, date, comments, and a specific exclusion reason when applicable. Preserve the original preliminary fields. For event duplicates, keep article records but assign one event group only when the shared underlying occurrence is supported. Review the Axios candidate separately; its headline does not identify Conductor.

For `Needs full-text review` or any row with `robots_blocked`, manually open a permitted publisher canonical URL you can access. Respect publisher terms and access controls. Record the canonical URL and retrieval status in a new evidence copy; do not paste an RSS snippet into article text. If no article body can be accessed, choose `insufficient_evidence` or `uncertain` as appropriate and document why.

Use `Decision_Guide` for criteria/examples. The workbook's final human decision fields are blank by design.
