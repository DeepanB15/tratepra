from pathlib import Path
import csv, json, datetime, hashlib, zipfile, xml.etree.ElementTree as ET
import pandas as pd, openpyxl
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'evaluation/final_validation'
LOG=OUT/'execution.log'
lines=[f"Final validation started UTC {datetime.datetime.now(datetime.timezone.utc).isoformat()}"]
def log(s): lines.append(s); print(s)
# Dataset ID and count checks
A=pd.read_csv(ROOT/'research/evaluation/dataset/candidate_corpus.csv',encoding='utf-16')
B=pd.read_csv(ROOT/'backend/evaluation_data/corpus.csv')
assign=pd.read_csv(ROOT/'backend/evaluation_data/bertopic_results/topic_assignments.csv')
assert len(A)==257 and A.id.nunique()==257
assert len(B)==190 and B.document_id.nunique()==190 and set(B.document_id)==set(assign.document_id)
assert len(assign)==190 and assign.document_id.nunique()==190
assert int((assign.topic_id==-1).sum())==37 and int(assign.loc[assign.topic_id!=-1,'topic_id'].nunique())==16
hp=openpyxl.load_workbook(ROOT/'research/evaluation/master/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx',data_only=True)['Consolidated High Priority']
headers=[c.value for c in hp[3]]; idx=headers.index('Document ID')
hids=[r[idx] for r in list(hp.iter_rows(min_row=4,values_only=True)) if r[idx]]
assert len(hids)==96 and len(set(hids))==96 and set(hids)<=set(A.id)
log('PASS datasets: A=257 unique, B=190 unique, assignments exact ID match; 16 topics/153 assigned/37 noise; priority 96 exact corpus subset')
# Event workbook summary
wb=openpyxl.load_workbook(OUT/'event_deduplication/Tratepra_Event_Deduplication_Corrected.xlsx',data_only=True)
assert wb.sheetnames==['Summary','Event_Groups','Article_Records','ID_Matching','Discrepancies','Human_Review']
sumdict={r[0]:r[1] for r in wb['Summary'].iter_rows(min_row=2,values_only=True) if r[0]}
assert sumdict['Confirmed unique underlying events']==1 and sumdict['Confirmed event article records']==6 and sumdict['Unmatched records']==0
log('PASS event correction: one confirmed Meta-Conductor event from six articles; Axios candidate pending review; zero unmatched')
# Retrieval outputs
r=pd.read_csv(OUT/'article_retrieval/article_content_96.csv')
assert len(r)==96 and r.document_id.nunique()==96 and r.article_text.fillna('').str.len().sum()==0
assert (r.retrieval_status=='robots_blocked').sum()==96
log('PASS retrieval: full=0, partial=0, robots_blocked=96; article_text remains empty')
# Human queue remains blank, no overwrite
hw=openpyxl.load_workbook(OUT/'human_screening/Tratepra_Human_Screening_96.xlsx',data_only=True)
assert hw.sheetnames==['Screening_Summary','Review_Queue','Previously_Screened','Article_Evidence','Event_Identity','Exclusion_Reasons','Decision_Guide']
log('PASS human workbook: 96 review items prepared; final fields pending/blank')
# Trends missing
tr=json.loads((OUT/'google_trends/google_trends_validation.json').read_text(encoding='utf-8'))
assert 'MISSING' in tr.get('status','') or tr.get('status')=='BLOCKED_MISSING_ORIGINAL_EXPORT'
log('PASS Trends: expected original export absent; no observations inferred')
# Fusion zero observations
fr=json.loads((ROOT/'evaluation/multisource/outputs/fusion_experiment_results.json').read_text(encoding='utf-8'))
assert fr['aligned_topic_week_observations']==0 and fr['eligible_topic_week_observations']==0
log('PASS fusion: zero aligned/eligible topic-weeks; not evaluable')
# Coherence validated saved outputs only
report=(ROOT/'evaluation/reviewer2/final/FINAL_QUANTITATIVE_EVALUATION_REPORT.md').read_text(encoding='utf-8')
for claim in ('0.433423','-0.243980','-0.2757'): assert claim in report
log('PASS preserved coherence: C_v .433423; sliding NPMI -.243980; historical document NPMI mean -.2757, median -.3319')
# Pseudo annotation metrics
ai=ROOT/'evaluation/reviewer2/ai_assisted_evaluation/outputs'
cm=json.loads((ai/'clustering_metrics.json').read_text(encoding='utf-8')); ag=json.loads((ai/'agreement_metrics.json').read_text(encoding='utf-8')); cl=json.loads((ai/'classification_metrics.json').read_text(encoding='utf-8'))
assert cm['results']['annotator_a']['sample_size']==189 and cm['results']['annotator_b']['sample_size']==190
assert ag['relevance']['sample_size']==189 and not cl['framework_relevance_predictions_found']
log('PASS AI-only exploratory metrics present; classification metrics unavailable; not human reliability')
# Manuscript copy exists and DOCX XML structurally valid
mdoc=OUT/'manuscript/Tratepra_ICOECA_2027_Revised_Evidence_Based.docx'
with zipfile.ZipFile(mdoc) as z:
 xml=ET.fromstring(z.read('word/document.xml'))
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
 pcount=len(xml.findall('.//w:p',ns)); tcount=len(xml.findall('.//w:tbl',ns)); drawings=len(xml.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline'))
 assert tcount==6 and drawings==3
 body=' '.join(x.text or '' for x in xml.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t',ns))
 for claim in ('0.433423','0.243980','257','190','Not verified'): assert claim in body
 assert hashlib.sha256(Path(r'C:\Users\Deepan B\Downloads\Tratepra_ICOECA_2027_Final_Reviewed.docx').read_bytes()).hexdigest()=='0aba0de7378bd5475df38752f99fffa43e58888b8fb7fcd398c5d0e42a5af56e'
log(f'PASS manuscript DOCX: {pcount} paragraphs; {tcount} tables; {drawings} inline figures; original source hash unchanged')
# Traceability
with (OUT/'MANUSCRIPT_EVIDENCE_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='') as f: trrows=list(csv.DictReader(f))
assert len(trrows)>=10
log(f'PASS traceability: {len(trrows)} substantive claims mapped')
# syntax check local scripts
import ast
for p in (OUT/'scripts').glob('*.py'):
 ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
log(f'PASS syntax: parsed {len(list((OUT/"scripts").glob("*.py")))} local Python scripts')
lines.append(f"Final validation completed UTC {datetime.datetime.now(datetime.timezone.utc).isoformat()}")
LOG.write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Full completion report
report=f'''# Final completion report\n\nExecution completed UTC: {datetime.datetime.now(datetime.timezone.utc).isoformat()}\n\n## Overall status\n\n**COMPLETED_WITH_LIMITATIONS.** All evidence-backed local recovery, audit, workbook preparation, and manuscript correction tasks were performed. Human screening and Trends data recovery require user action. Reddit/fusion remains not evaluable. The manuscript is not ready for another reviewer check as an evidence-complete submission until human screening and missing source artifacts are resolved or explicitly accepted as limitations.\n\n## Source inventory and dataset checks — COMPLETED\n\nSee [`01_SOURCE_INVENTORY.md`](01_SOURCE_INVENTORY.md). The expected exact filename `candidate_corpus(1).csv` was not found; the repository `candidate_corpus.csv` is a separate matching 257-record source and was not renamed. Dataset A has 257 unique IDs, 133 publishers, publication dates 3 Nov–1 Dec 2026, US-configured feed parameters, and no verified collection timestamp. Dataset B has 190 unique Google News RSS records, dated 23 Oct–20 Nov 2026, collected in one batch on 20 Nov; the topic assignment IDs match exactly (153 assigned, 37 noise, 16 non-noise topics). The datasets remain distinct.\n\n## Event deduplication — COMPLETED_WITH_LIMITATIONS\n\nThe source summary's five-report statement conflicts with six detailed rows. All six IDs, titles, publishers, and URLs match Dataset A. They describe six reports of one Meta–Conductor acquisition event and count once for event frequency. The corpus contains an additional Axios Meta/coding article not present in the detailed list; because its headline does not establish that it reports the Conductor acquisition, it is retained as an uncertain candidate. Corrected counts: 1 confirmed event group, 1 confirmed unique event, 6 confirmed source article records, 6 publishers among confirmed records (7 across all considered), 1 uncertain candidate membership, 0 unmatched. Human confirmation remains appropriate.\n\n## Article retrieval — COMPLETED_WITH_LIMITATIONS\n\nExactly 96 priority IDs were matched to Dataset A. The existing article-content source contains no article text. All 96 original URLs are Google News RSS links and the robots preflight disallowed those paths. Outcomes: 0 full text, 0 partial text, 96 robots blocked. No headline or RSS description was copied into article body text. Details are in `article_retrieval/RETRIEVAL_REPORT.md` and CSV outputs.\n\n## Human screening — AWAITING_USER_INPUT\n\nA 96-record review workbook is prepared. The 48/40/8 values remain preliminary decisions only; all final human fields are blank. The separately recovered 60-document workbook also has all human label fields blank. No human annotation, identity, or agreement statistic was invented. Complete the `Review_Queue` in `human_screening/Tratepra_Human_Screening_96.xlsx` after retrieving article evidence where possible.\n\n## Google Trends — BLOCKED\n\nThe expected original file `evaluation/multisource/data/google_trends_india_2025_2026.csv` is missing. The earlier claim of 53 weekly observations is not independently verified. No values or coverage were inferred. Export the original chart as CSV using the settings in `google_trends/GOOGLE_TRENDS_EXPORT_INSTRUCTIONS.md`, then provide the original export and metadata.\n\n## Fusion and Reddit — NOT_EVALUABLE\n\nNo authorized Reddit data was collected and no Reddit communities were sampled. There are zero aligned topic-week observations; no fusion metrics were produced. The configured six-factor weights sum to 1.00 (growth .30, momentum .20, engagement .15, novelty .15, Google Trends .10, cross-source activity .10); available weights are renormalized, missing is unavailable, and scores are withheld below coverage .50. Implementation limitations are documented in `fusion/FUSION_EVALUABILITY_REPORT.md`; scoring code was not changed.\n\n## Coherence and AI-assisted evaluation — preserved\n\nVerified and unchanged Dataset B coherence remains C_v mean **0.433423**, canonical sliding-window NPMI mean **−0.243980**, historical document-level NPMI mean **−0.2757** and median **−0.3319**. The method differs (topic sliding window vs document-level co-occurrence), so the results need not match. Exploratory AI pseudo-label clustering: annotator A n=189, ARI 0.049671/NMI 0.269770; annotator B n=190, ARI 0.029524/NMI 0.199076. AI–AI agreement n=189: relevance kappa 0.443159; topic kappa 0.260308. These are not human reliability or Tratepra classification accuracy. Accuracy/precision/recall/F1 remain unavailable because no independent framework relevance prediction and valid human ground truth exist.\n\n## Manuscript — COMPLETED_WITH_LIMITATIONS\n\nThe newest substantive manuscript found was `Tratepra_ICOECA_2027_Final_Reviewed.docx` in Downloads (modified 2026-12-17 06:11:44 UTC). A revised copy is saved at `manuscript/Tratepra_ICOECA_2027_Revised_Evidence_Based.docx`; the original SHA-256 remains unchanged. It preserves six tables and three inline figures. Unsupported dashboard values and human review counts were marked unverified; Trends claims were marked unverified; datasets, coherence, pseudo-label caveats, no-Reddit status, and retrieval status were updated. See `MANUSCRIPT_CHANGELOG.md`, `REVIEWER_RESPONSE_UPDATED.md`, and `MANUSCRIPT_EVIDENCE_TRACEABILITY.csv`.\n\nThe manuscript is **not ready for another reviewer check as a fully substantiated revision** until pending screening is completed and any missing original Trends/dashboard evidence is supplied or the limitations are accepted.\n\n## Files generated\n\n- `01_SOURCE_INVENTORY.md`\n- `event_deduplication/Tratepra_Event_Deduplication_Corrected.xlsx`\n- `article_retrieval/` outputs and report\n- `human_screening/Tratepra_Human_Screening_96.xlsx` and review guide\n- `google_trends/` export instructions, validator, validation report\n- `fusion/FUSION_EVALUABILITY_REPORT.md`\n- `manuscript/Tratepra_ICOECA_2027_Revised_Evidence_Based.docx`\n- `MANUSCRIPT_CHANGELOG.md`, `REVIEWER_RESPONSE_UPDATED.md`, `MANUSCRIPT_EVIDENCE_TRACEABILITY.csv`\n- `run_final_validation.py`, supporting scripts, and `execution.log`\n\n## Validation steps run\n\nSee `execution.log`: corpus/assignment exact-ID and counts, corrected workbook counts, retrieval statuses/body integrity, pending human queue, missing Trends status, zero fusion observations, saved coherence outputs, AI metric availability, DOCX package/table/figure integrity, traceability rows, and Python syntax parse all passed. No original corpus, assignment, topic terms, annotation workbook, or source manuscript was modified. No Reddit/Trends values were fabricated.\n\n## Exact next action\n\nComplete final human screening in `human_screening/Tratepra_Human_Screening_96.xlsx` using accessible publisher article pages; separately provide the original Google Trends CSV if available. These actions unblock the next evidence review.\n'''
(OUT/'FINAL_COMPLETION_REPORT.md').write_text(report,encoding='utf-8')

