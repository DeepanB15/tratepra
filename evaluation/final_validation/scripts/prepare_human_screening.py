"""Prepare a 96-record human review workbook without creating decisions."""
from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[3]
DOWNLOADS = Path.home() / "Downloads"
HIGH = DOWNLOADS / "Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx"
if not HIGH.exists(): HIGH = ROOT / "research/evaluation/master/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx"
CORPUS_PATH = ROOT / "research/evaluation/dataset/candidate_corpus.csv"
EVAL_PATH = ROOT / "research/evaluation/dataset/evaluation_candidates.csv"
CONTENT_PATH = ROOT / "research/evaluation/dataset/candidate_article_content.csv"
EVENT_WB = ROOT / "evaluation/final_validation/event_deduplication/Tratepra_Event_Deduplication_Corrected.xlsx"
ARTICLE_PATH = ROOT / "evaluation/final_validation/article_retrieval/article_content_96.csv"
OUT = ROOT / "evaluation/final_validation/human_screening"
XLSX = OUT / "Tratepra_Human_Screening_96.xlsx"
EVENT_ID = "EVT-001-META-CONDUCTOR-2026-11-04"


def read_csv(path):
    enc = "utf-16" if path.read_bytes().startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return pd.read_csv(path, encoding=enc, keep_default_na=False)


def read_high(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["Consolidated High Priority"]
    rows = list(ws.iter_rows(values_only=True)); i = next(i for i,r in enumerate(rows) if r and str(r[0]).strip()=="Document ID")
    hdr = [str(x or "").strip() for x in rows[i]]
    result = [dict(zip(hdr,r)) for r in rows[i+1:] if r and r[0]]
    wb.close(); return result


def write_sheet(ws, headers, rows):
    ws.append(headers)
    for row in rows: ws.append(row)
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for cell in ws[1]:
        cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="1F4E78")
        cell.alignment=Alignment(wrap_text=True,vertical="top")
    for col in ws.columns:
        idx=col[0].column
        width=min(55,max(13,max((len(str(c.value or "")) for c in col[:100]),default=12)+2))
        ws.column_dimensions[get_column_letter(idx)].width=width
    for row in ws.iter_rows(min_row=2):
        for cell in row: cell.alignment=Alignment(wrap_text=True,vertical="top")


def main():
    corpus=read_csv(CORPUS_PATH).set_index("id",drop=False)
    evals=read_csv(EVAL_PATH).set_index("document_id",drop=False)
    content=read_csv(CONTENT_PATH).set_index("id",drop=False)
    retrieval=read_csv(ARTICLE_PATH).set_index("document_id",drop=False)
    existing=read_high(HIGH)
    if len(existing)!=96 or len({str(x["Document ID"]) for x in existing})!=96: raise ValueError("Expected exactly 96 unique high-priority IDs.")
    if not set(str(x["Document ID"]) for x in existing).issubset(corpus.index): raise ValueError("High-priority IDs fail to match corpus.")

    # Corrected event identity source includes six confirmed records and one Axios candidate.
    evwb=load_workbook(EVENT_WB,read_only=True,data_only=True)
    evws=evwb["Article_Records"]
    evrows=list(evws.iter_rows(values_only=True)); evmap={}
    for row in evrows[1:]:
        if row and row[0]: evmap[str(row[0])] = {"group":row[6],"status":row[7],"notes":row[10]}
    evwb.close()
    queue=[]; previously=[]; evidence=[]; exclusions=[]
    decision_counts={"Include":0,"Needs full-text review":0,"Exclude":0,"Pending":0}
    for item in existing:
        did=str(item["Document ID"]); rec=corpus.loc[did]; e=evals.loc[did]; c=content.loc[did]; r=retrieval.loc[did]
        pre=str(item["Decision"] or "Pending"); decision_counts[pre]=decision_counts.get(pre,0)+1
        ev=evmap.get(did,{"group":"","status":"not_grouped","notes":"No event group identified in current source evidence."})
        # If a record is listed in the candidate set but the body was not retrieved,
        # keep the RSS snippet separate and require a content sufficiency decision.
        text=str(r.article_text or "")
        title_desc="Title: "+str(rec.title)+"\nRSS description: "+str(rec.description)
        shared={
            "document_id":did,"title":str(rec.title),"publisher":str(rec.publisher),"URL":str(rec.url),
            "publication_date":str(rec.published_at),"retrieved_article_text":text,
            "retrieval_status":str(r.retrieval_status),"RSS_description_separate":str(rec.description),
            "preliminary_screening_decision":pre,"preliminary_reason":str(item.get("Screening reason") or ""),
            "AI_assisted_recommendation":"not available","recommendation_evidence":title_desc,
            "final_human_decision":"","human_reviewer_ID":"","human_decision_date":"",
            "final_exclusion_reason":"","event_group_ID":ev["group"],
            "duplicate_event_decision":ev["status"],"comments":"",
        }
        queue.append([shared[k] for k in ["document_id","title","publisher","URL","publication_date","retrieved_article_text","retrieval_status","RSS_description_separate","preliminary_screening_decision","preliminary_reason","AI_assisted_recommendation","recommendation_evidence","final_human_decision","human_reviewer_ID","human_decision_date","final_exclusion_reason","event_group_ID","duplicate_event_decision","comments"]])
        previously.append([did,pre,str(item.get("Screening reason") or ""),str(item.get("Full-text review") or ""),"provisional title/RSS screening only; not final human ground truth","","",str(item.get("Potential event / duplicate group") or "")])
        evidence.append([did,str(rec.title),str(rec.publisher),str(rec.url),str(rec.published_at),str(rec.description),str(c.article_status),str(c.article_method),bool(str(c.article_text).strip()),str(r.retrieval_status),text,int(r.word_count),str(r.error_reason)])
        if pre=="Exclude":
            exclusions.append([did,str(rec.title),str(rec.publisher),str(item.get("Screening reason") or ""),"preliminary only", "", "No final exclusion has been made; human decision required."])

    group_rows=[]
    for did,ev in evmap.items():
        if did in set(str(x["Document ID"]) for x in existing):
            group_rows.append([did,ev["group"],str(corpus.loc[did].title),str(corpus.loc[did].publisher),ev["status"],ev["notes"],"Human confirmation required for event coding."])
    guide=[
        ["include","Use when the article body supports substantive relevance to AI/ML research scope, describes an identifiable development or change, provides adequate evidence, is sufficiently complete, and is not merely a duplicate occurrence. Record what text supports the decision."],
        ["exclude","Use when full available evidence shows it is outside scope, AI is incidental, no meaningful AI development exists, or it is purely unrelated promotional/list content under the study protocol. Every final exclude needs a specific reason; do not exclude solely because full text could not be retrieved."],
        ["uncertain","Use when scope or event identity is genuinely ambiguous after reviewing available evidence. Example: the Axios headline says Meta bought an AI startup but does not name Conductor; membership in the Conductor event group requires review."],
        ["duplicate_event","Use only when the same underlying event is confirmed. Keep each article record and URL, but count the event once. Six explicit Meta-Conductor acquisition headlines are grouped provisionally; the Axios candidate is separate pending confirmation."],
        ["insufficient_evidence","Use when accessible content is too incomplete to judge relevance or development. RSS-only snippets are not full-text evidence. The 96 URLs are robots-blocked through the Google News RSS route in this run; do not infer their article contents."],
        ["example from corpus","Meta acquisition of Conductor: six source headlines explicitly identify the same acquisition; candidate corpus IDs and titles match the event sheet. This supports one provisional event-frequency count, while full-text nuance remains unavailable."],
        ["example requiring review","Axios: 'Meta buys AI startup and joins race to own coding...' is present as a 2026-11-04 corpus record, but the snippet does not name Conductor. Do not mark it duplicate without confirming the underlying event."],
        ["example requiring full text","'Frameworks That Will Define Agentic AI Development in 2027' (KDnuggets) is marked Needs full-text review in the source workbook. Its title/RSS snippet alone is not enough for a final inclusion decision."],
        ["human ground truth rule","Only a human reviewer completes final_human_decision, reviewer ID, date, final exclusion reason, duplicate-event decision and comments. Keep the preliminary fields unchanged."],
    ]
    OUT.mkdir(parents=True,exist_ok=True)
    wb=Workbook(); wb.remove(wb.active)
    write_sheet(wb.create_sheet("Screening_Summary"),["Measure","Value"],[["Priority records",96],["Preliminary Include",decision_counts.get("Include",0)],["Preliminary Needs full-text review",decision_counts.get("Needs full-text review",0)],["Preliminary Exclude",decision_counts.get("Exclude",0)],["Final human decisions completed",0],["Final human decisions pending",96],["AI recommendations available",0],["Human screening status","Human screening pending - no final human ground truth established."]])
    write_sheet(wb.create_sheet("Review_Queue"),["document_id","title","publisher","URL","publication_date","retrieved_article_text","retrieval_status","RSS_description_separate","preliminary_screening_decision","preliminary_reason","AI_assisted_recommendation","recommendation_evidence","final_human_decision","human_reviewer_ID","human_decision_date","final_exclusion_reason","event_group_ID","duplicate_event_decision","comments"],queue)
    write_sheet(wb.create_sheet("Previously_Screened"),["document_id","prior_preliminary_decision","prior_reason","full_text_review_flag","decision_status_note","final_human_decision","reviewer_ID","potential_event_group"],previously)
    write_sheet(wb.create_sheet("Article_Evidence"),["document_id","title","publisher","URL","publication_date","RSS_description_only","preexisting_article_status","preexisting_extraction_method","preexisting_body_present","new_retrieval_status","article_text","word_count","retrieval_error_reason"],evidence)
    write_sheet(wb.create_sheet("Event_Identity"),["document_id","event_group_ID","title","publisher","event_identity_status","evidence_notes","human_review_status"],group_rows)
    write_sheet(wb.create_sheet("Exclusion_Reasons"),["document_id","title","publisher","prior_preliminary_exclusion_reason","status","final_human_exclusion_reason","instruction"],exclusions)
    write_sheet(wb.create_sheet("Decision_Guide"),["label_or_example","rule"],guide)
    wb.save(XLSX)
    (OUT/"HUMAN_REVIEW_REQUIRED.md").write_text(f'''# Human review required

**Human screening pending - no final human ground truth established.**

The workbook contains 96 unique priority records. Existing decisions remain preliminary: {decision_counts.get('Include',0)} Include, {decision_counts.get('Needs full-text review',0)} Needs full-text review, and {decision_counts.get('Exclude',0)} Exclude. None was converted into a final decision. No AI-assisted recommendation was available for this 257-record candidate corpus, so that field is explicitly marked not available.

All 96 rows currently lack retrieved article text. The Google News RSS article paths are disallowed by `news.google.com/robots.txt`; no link redirects or publisher pages were requested. The RSS title/description are kept separate from article text. Reviewers must not treat either snippet as a full article.

## Your decisions

For each row in `Review_Queue`, fill final human decision (`include`, `exclude`, `uncertain`, `duplicate_event`, or `insufficient_evidence`), human reviewer ID, date, comments, and a specific exclusion reason when applicable. Preserve the original preliminary fields. For event duplicates, keep article records but assign one event group only when the shared underlying occurrence is supported. Review the Axios candidate separately; its headline does not identify Conductor.

For `Needs full-text review` or any row with `robots_blocked`, manually open a permitted publisher canonical URL you can access. Respect publisher terms and access controls. Record the canonical URL and retrieval status in a new evidence copy; do not paste an RSS snippet into article text. If no article body can be accessed, choose `insufficient_evidence` or `uncertain` as appropriate and document why.

Use `Decision_Guide` for criteria/examples. The workbook's final human decision fields are blank by design.
''',encoding="utf-8")
    print({"output":str(XLSX),"records":len(queue),"human_decisions":0,"pending":len(queue),"preliminary":decision_counts})


if __name__=="__main__": main()
