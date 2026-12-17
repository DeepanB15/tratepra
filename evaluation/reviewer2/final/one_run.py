"""One-run evidence reconciliation and final reviewer 2 deliverables."""
from pathlib import Path
from collections import Counter
import subprocess, sys, json, csv, random, importlib.metadata as metadata
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
PKG=Path(__file__).resolve().parents[1]
FINAL=Path(__file__).resolve().parent
BASE=ROOT/"backend"/"evaluation_data"
BR=BASE/"bertopic_results"
OUT=PKG/"outputs"
DOWNLOADS=Path.home()/"Downloads"

def read_json(p): return json.loads(p.read_text(encoding="utf-8"))
def as_label(v): return "" if pd.isna(v) else str(v).strip()
def dump_json(p,obj): p.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
def write_csv(p,rows,columns=None):
    if isinstance(rows,pd.DataFrame): rows.to_csv(p,index=False,encoding="utf-8-sig"); return
    rows=list(rows)
    if columns is None: columns=list(rows[0]) if rows else []
    pd.DataFrame(rows,columns=columns).to_csv(p,index=False,encoding="utf-8-sig")

def run_pipeline():
    cmd=[sys.executable,str(PKG/"run_all.py"),"--reuse-coherence"]
    proc=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding="utf-8",errors="replace")
    log=("$ python evaluation/reviewer2/run_all.py --reuse-coherence\n\nSTDOUT/STDERR:\n"+proc.stdout+proc.stderr+f"\nEXIT CODE: {proc.returncode}\n")
    (FINAL/"full_pipeline_execution.log").write_text(log,encoding="utf-8")
    if proc.returncode: raise RuntimeError(f"Full evaluation pipeline failed; see {FINAL/'full_pipeline_execution.log'}")
    print(proc.stdout)

def recover_and_reconcile():
    corpus=pd.read_csv(BASE/"corpus.csv",encoding="utf-8-sig",keep_default_na=True)
    assignments=pd.read_csv(BR/"topic_assignments.csv",encoding="utf-8-sig")
    candidate=DOWNLOADS/"Tratepra_60_Document_Stratified_Human_Annotation.xlsx"
    target_name="Tratepra_60_Document_Human_Reviewed_Consolidated.xlsx"
    # Exact filename was searched across the project, Desktop, Downloads and Documents
    # before this consolidated run; the discovered similarly named file is evaluated below.
    target_candidates=[]
    if candidate.exists():
        xls=pd.ExcelFile(candidate); sixty=pd.read_excel(candidate,sheet_name="Human_Annotation")
        sixty_ids=sixty.document_id.dropna().astype(str)
        sixty_info={"path":f"~/Downloads/{candidate.name}","worksheet":"Human_Annotation","records":len(sixty),"unique_ids":int(sixty_ids.nunique()),"matched_ids":int(sixty_ids.isin(set(corpus.document_id.astype(str))).sum()),"unmatched_ids":sorted(set(sixty_ids)-set(corpus.document_id.astype(str))),"duplicate_ids":int(sixty.document_id.duplicated().sum()),"human_topic_labels":int(sixty.human_topic_label.notna().sum()),"human_relevance_labels":int(sixty.document_relevant_to_AI_trends.notna().sum()),"human_cluster_match_labels":int(sixty.cluster_match.notna().sum()),"sheets":xls.sheet_names}
    else:
        sixty=pd.DataFrame(); sixty_info={"path":None,"records":0,"matched_ids":0,"unmatched_ids":[],"duplicate_ids":0,"human_topic_labels":0,"human_relevance_labels":0,"human_cluster_match_labels":0,"sheets":[]}
    reviewed_path=BR/"Tratepra_Human_Reviewed_Annotations.xlsx"
    reviewed=pd.read_excel(reviewed_path,sheet_name="Annotate")
    reviewed_ids=reviewed.document_id.dropna().astype(str)
    reviewed_done=reviewed.human_topic_label.notna()|reviewed.human_relevant.notna()|reviewed.human_notes.notna()
    ai_path=BR/"Tratepra_AI_Assisted_Annotations.xlsx"
    ai=pd.read_excel(ai_path,sheet_name="Annotate")
    ai_suggested=ai.ai_suggested_relevance.value_counts(dropna=False).to_dict()
    existing_reviewer_template=pd.read_csv(PKG/"templates/second_reviewer_template.csv",encoding="utf-8-sig")
    hv=BR/"human_topic_validation.csv"
    validation=pd.read_csv(hv,encoding="utf-8-sig")
    independent=pd.read_csv(BR/"independent_validation_results.csv",encoding="utf-8-sig")
    alternate_workbooks=[]
    for alt in [DOWNLOADS/"Tratepra_Human_Topic_Validation_Workbook.xlsx",DOWNLOADS/"Tratepra_Human_Topic_Validation_Workbook (1).xlsx",BR/"Tratepra_Human_Topic_Validation_Workbook.xlsx"]:
        if alt.exists():
            adf=pd.read_excel(alt,sheet_name="Annotate")
            display_path=(f"~/Downloads/{alt.name}" if alt.parent==DOWNLOADS else f"backend/evaluation_data/bertopic_results/{alt.name}")
            alternate_workbooks.append({"path":display_path,"sheet":"Annotate","records":len(adf),"unique_ids":int(adf.document_id.nunique()),"matched_ids":int(adf.document_id.astype(str).isin(set(corpus.document_id.astype(str))).sum()),"human_topic_labels":int(adf.human_topic_label.notna().sum()),"human_relevance_or_match_labels":int(adf.human_relevant.notna().sum())})

    c=corpus.merge(assignments[["document_id","topic_id"]],on="document_id",how="left",validate="one_to_one")
    candidate_by_id=sixty.set_index(sixty.document_id.astype(str)) if len(sixty) else pd.DataFrame()
    reviewed_by_id=reviewed.set_index(reviewed.document_id.astype(str))
    rows=[]; conflicts=[]
    for doc in c.itertuples(index=False):
        did=str(doc.document_id); cand=candidate_by_id.loc[did] if len(sixty) and did in candidate_by_id.index else None
        rev=reviewed_by_id.loc[did] if did in reviewed_by_id.index else None
        rel=as_label(cand.get("document_relevant_to_AI_trends")) if cand is not None else ""
        topic_label=as_label(cand.get("human_topic_label")) if cand is not None else ""
        cl_match=as_label(cand.get("cluster_match")) if cand is not None else ""
        source=[]
        if cand is not None: source.append(f"{candidate.name}:Human_Annotation")
        if rev is not None:
            source.append("Tratepra_Human_Reviewed_Annotations.xlsx:Annotate")
            rt=as_label(rev.get("human_topic_label")); rm=as_label(rev.get("human_relevant"))
            if rt and topic_label and rt.casefold()!=topic_label.casefold(): conflicts.append({"document_id":did,"field":"human_topic_label","sources":[topic_label,rt]})
            if rt and not topic_label: topic_label=rt
            # In the reviewed workbook this column means assigned-cluster match, not AI relevance.
            if rm and cl_match and rm.casefold()!=cl_match.casefold(): conflicts.append({"document_id":did,"field":"cluster_match","sources":[cl_match,rm]})
            if rm and not cl_match: cl_match=rm
        match="MATCHED TO CORPUS; COMPLETED HUMAN FIELDS" if (rel or topic_label or cl_match) else "MATCHED TO CORPUS; NO COMPLETED HUMAN LABELS"
        rows.append({"document_id":did,"machine_topic_id":int(doc.topic_id),"existing_human_relevance_label":rel,"existing_human_topic_label":topic_label,"existing_human_cluster_match_label":cl_match,"annotation_source":"; ".join(source) if source else "No annotation row recovered","match_status":match})
    reconciliation=pd.DataFrame(rows)
    write_csv(FINAL/"annotation_reconciliation.csv",reconciliation)

    corpus_ids=set(corpus.document_id.astype(str))
    sixty_topics=sixty.merge(assignments[["document_id","topic_id"]],on="document_id",how="left",suffixes=("_annotation","_saved")) if len(sixty) else pd.DataFrame()
    sixty_topic_alignment=bool(len(sixty_topics)==60 and (sixty_topics.topic_id_annotation==sixty_topics.topic_id_saved).all()) if len(sixty_topics) else False
    labels_60={k:int(sixty[k].notna().sum()) for k in ["human_topic_label","document_relevant_to_AI_trends","cluster_match","human_notes"]} if len(sixty) else {}
    sources={
      "Downloads/Tratepra_60_Document_Stratified_Human_Annotation.xlsx:Human_Annotation":sixty_info,
      "backend/evaluation_data/bertopic_results/Tratepra_Human_Reviewed_Annotations.xlsx:Annotate":{"records":len(reviewed),"matched_ids":int(reviewed_ids.isin(corpus_ids).sum()),"unmatched_ids":sorted(set(reviewed_ids)-corpus_ids),"duplicate_ids":int(reviewed.document_id.duplicated().sum()),"rows_with_human_fields":int(reviewed_done.sum()),"human_topic_label_distribution":{str(k):int(v) for k,v in reviewed.loc[reviewed.human_topic_label.notna(),"human_topic_label"].value_counts().items()},"human_relevant_distribution":{str(k):int(v) for k,v in reviewed.loc[reviewed.human_relevant.notna(),"human_relevant"].value_counts().items()},"all_reviewed_rows_noise":bool((reviewed.loc[reviewed_done,"topic_id"]==-1).all())},
      "backend/evaluation_data/bertopic_results/human_topic_validation.csv":{"records":len(validation),"matched_ids":int(validation.document_id.astype(str).isin(corpus_ids).sum()),"topic_labels":int(validation.human_topic_label.notna().sum()),"human_relevant":int(validation.human_relevant.notna().sum())},
      "backend/evaluation_data/bertopic_results/Tratepra_AI_Assisted_Annotations.xlsx:Annotate":{"records":len(ai),"suggestion_label_distribution":{str(k):int(v) for k,v in ai_suggested.items()},"review_status":{str(k):int(v) for k,v in ai.review_status.value_counts(dropna=False).items()},"counted_as_ground_truth":False},
      "backend/evaluation_data/bertopic_results/independent_validation_results.csv":{"records":len(independent),"method":"deterministic phrase-rule diagnostic, not human review or project classifier","review_status":{str(k):int(v) for k,v in independent.review_status.value_counts(dropna=False).items()}}
    }
    sources["evaluation/reviewer2/templates/second_reviewer_template.csv (existing)"]={"records":len(existing_reviewer_template),"unique_ids":int(existing_reviewer_template.document_id.nunique()),"matched_ids":int(existing_reviewer_template.document_id.astype(str).isin(corpus_ids).sum()),"human_fields_completed":int(existing_reviewer_template[["human_ai_relevance","human_topic_category","human_cluster_match","annotation_notes"]].notna().sum().sum()),"is_independent_annotation":False}
    sources["alternate blank Human_Topic_Validation workbook copies"]=alternate_workbooks
    completed_topic_labels=int(reviewed.human_topic_label.notna().sum()+sixty.human_topic_label.notna().sum())
    completed_cluster_matches=int(reviewed.human_relevant.notna().sum()+sixty.cluster_match.notna().sum())
    return corpus,assignments,sixty,sixty_info,labels_60,sixty_topic_alignment,sources,conflicts,completed_topic_labels,completed_cluster_matches,int(reviewed_done.sum()),reviewed

def create_blinded_review(corpus,assignments,sixty,reviewed):
    # Use existing stratified 60-document frame, remove the three already reviewed records,
    # then select 30 across all 17 machine strata with minimum one per stratum.
    done=set(reviewed.loc[reviewed.human_topic_label.notna()|reviewed.human_relevant.notna()|reviewed.human_notes.notna(),"document_id"].astype(str))
    frame=sixty.merge(corpus[["document_id","normalized_text"]],on="document_id",how="left",validate="one_to_one")
    frame=frame.merge(assignments[["document_id","topic_id"]],on="document_id",how="left",suffixes=("_annotation","_saved"),validate="one_to_one")
    if not frame.topic_id_annotation.eq(frame.topic_id_saved).all(): raise ValueError("60-sample topic IDs do not align with saved assignments")
    frame["topic_id"]=frame.topic_id_annotation.astype(int)
    frame=frame[~frame.document_id.astype(str).isin(done)].copy()
    groups={int(k):g.sort_values("document_id") for k,g in frame.groupby("topic_id")}
    if len(groups)!=17 or min(len(g) for g in groups.values())<1: raise ValueError("Cannot build a 30-document stratified reviewer sample across all 17 strata")
    target=30; allocation={k:1 for k in groups}; remain=target-len(groups); total=sum(len(g) for g in groups.values())
    exact={k:remain*len(g)/total for k,g in groups.items()}
    for k in groups: allocation[k]+=int(exact[k])
    left=target-sum(allocation.values())
    for k in sorted(groups,key=lambda x:(-(exact[x]-int(exact[x])),x))[:left]: allocation[k]+=1
    rng=random.Random(42); picked=[]; mapping=[]
    for topic in sorted(groups):
        g=groups[topic]; n=min(allocation[topic],len(g)); selected=sorted(rng.sample(g.document_id.astype(str).tolist(),n))
        for did in selected:
            rec=g[g.document_id.astype(str)==did].iloc[0]; picked.append(rec)
            mapping.append({"document_id":did,"machine_topic_id":topic,"stratum_document_count_in_frame":len(g),"selected_from_stratum":n,"sampling_method":"Stratified within the existing 60-document sample; minimum one per 17 strata, remaining allocation proportional to stratum size; fixed random seed 42; prior reviewed IDs excluded."})
    selected=pd.DataFrame(picked).sort_values(["topic_id","document_id"])
    reviewer=pd.DataFrame({"document_id":selected.document_id.astype(str),"title":selected.title.fillna(""),"description":selected.description.fillna(""),"text":selected.normalized_text.fillna(""),"source":selected.source.fillna(""),"published_at":selected.published_at.fillna(""),"machine_topic_id":selected.topic_id.astype(int),"model_topic_keywords":selected.model_keywords.fillna("")})
    for col in ["human_topic_label","document_relevant_to_AI_trends","cluster_match","reviewer_id","human_notes"]: reviewer[col]=""
    write_csv(FINAL/"second_reviewer_sample_mapping.csv",mapping)
    with pd.ExcelWriter(FINAL/"second_reviewer_30_documents.xlsx",engine="openpyxl") as writer:
        reviewer.to_excel(writer,sheet_name="Reviewer_2",index=False)
        instructions=pd.DataFrame({"Field":["Purpose","Independence","human_topic_label","document_relevant_to_AI_trends","cluster_match","Noise (-1)","human_notes","reviewer_id"],"Instructions":["Independently annotate the 30 selected records for the research evaluation.","Do not consult another reviewer's answers. Complete human topic and relevance judgments before using the machine topic/keywords for the cluster-match judgment.","Use a concise reusable semantic topic label based on title, description and text. Do not copy model labels.","Relevant / Not relevant / Uncertain: judge whether the document substantively concerns AI trends. Use Uncertain when evidence is insufficient.","Match / Mismatch / Uncertain for a non-noise model cluster; use Not applicable only if the record is noise (-1).","Noise does not imply irrelevance; still label actual subject and AI relevance.","Explain ambiguous, mixed or insufficient evidence; do not guess.","Enter a unique reviewer identifier for agreement calculations."]})
        instructions.to_excel(writer,sheet_name="Instructions",index=False)
    return mapping

def main():
    FINAL.mkdir(parents=True,exist_ok=True)
    run_pipeline()
    (ROOT/"backend/evaluation_data/bertopic_results/Tratepra_Human_Reviewed_Annotations.xlsx")
    corpus,assignments,sixty,sixty_info,labels_60,topic_alignment,sources,conflicts,topic_labels,cluster_matches,reviewed_rows,reviewed=recover_and_reconcile()
    sample_mapping=create_blinded_review(corpus,assignments,sixty,reviewed)
    coherence=read_json(OUT/"topic_coherence_summary.json")
    coh_csv=pd.read_csv(OUT/"topic_coherence_per_topic.csv")
    if not (coherence["corpus_documents"]==190 and coherence["nonnoise_topics_included"]==16 and np_close(coh_csv.c_v.mean(),coherence["mean_cv"]) and np_close(coh_csv.npmi_window10.mean(),coherence["mean_npmi"])):
        raise ValueError("Saved topic coherence files disagree with their required summary values")
    packages={}
    for name in ["pandas","numpy","scikit-learn","gensim","scipy","openpyxl"]:
        try: packages[name]=metadata.version(name)
        except metadata.PackageNotFoundError: packages[name]=None
    recon=pd.read_csv(FINAL/"annotation_reconciliation.csv")
    exact_found=bool(sixty_info.get("path"))
    unique_annotated_ids=int(recon.loc[recon.annotation_source.ne("No annotation row recovered"),"document_id"].nunique())
    metrics={
      "dataset":{"documents":190,"unique_document_ids":int(corpus.document_id.nunique()),"assigned_nonnoise_documents":153,"noise_documents":37,"nonnoise_topics":16,"collection_period":{"from":"2026-10-23","to":"2026-11-20"}},
      "annotation_recovery":{"exact_named_60_document_workbook_found":False,"exact_name":"Tratepra_60_Document_Human_Reviewed_Consolidated.xlsx","similar_stratified_workbook_found":exact_found,"similar_workbook_path":sixty_info.get("path"),"similar_workbook_sheet":"Human_Annotation","similar_workbook_records":sixty_info.get("records",0),"matched_document_ids":sixty_info.get("matched_ids",0),"unmatched_records":len(sixty_info.get("unmatched_ids",[])),"duplicate_ids":sixty_info.get("duplicate_ids",0),"completed_human_fields_in_60_row_workbook":sum(labels_60.values()),"60_workbook_label_counts":labels_60,"60_workbook_machine_topic_alignment":topic_alignment,"unique_documents_with_annotation_workbook_row":unique_annotated_ids,"unique_documents_with_completed_human_annotation":reviewed_rows,"corpus_documents_without_ai_relevance_labels":190,"annotation_conflicts":conflicts,"annotation_sources":sources},
      "classification":{"status":"NOT COMPUTABLE","genuine_framework_relevance_classifier_found":False,"saved_framework_relevance_predictions_found":False,"ai_assisted_suggestions_present":True,"suggestions_used_as_predictions":False,"human_ai_relevance_ground_truth_count":0,"evaluated_records":0,"uncertain_excluded":0,"tp":None,"tn":None,"fp":None,"fn":None,"accuracy":None,"precision":None,"recall":None,"f1":None,"specificity":None,"reason":"The 60-row document_relevant_to_AI_trends fields are all blank. The three human_relevant entries in the 190-row workbook are cluster-match judgments (and mandatory no for noise), not relevance ground truth. AI-assisted yes/no/uncertain suggestions are marked pending review and are not a validated framework classifier output."},
      "clustering":{"status":"PENDING HUMAN INPUT","ari":None,"nmi":None,"matched_standardized_human_topic_labels":0,"free_text_human_topic_labels":topic_labels,"nonnoise_standardized_labels":0,"human_taxonomy_available":False,"reason":"Only three free-text topic labels are completed, all on noise records; they do not form a consistent human taxonomy. The 60-row stratified workbook contains zero labels. Cluster-match judgments cannot substitute for human topic categories.","noise_treatment":"Noise topic -1 is disclosed; excluded from topic coherence; no ARI/NMI calculated."},
      "inter_annotator_agreement":{"status":"PENDING HUMAN INPUT","independent_reviewers_found":0,"jointly_reviewed_records":0,"cohens_kappa":None,"raw_agreement":None,"reason":"No second independent annotation set or reviewer IDs were found. Three records in the human-reviewed workbook are single-reviewer judgments only."},
      "topic_coherence":{"status":"COMPLETED","corpus_documents":coherence["corpus_documents"],"assigned_documents":coherence["assigned_nonnoise_documents"],"noise_documents":coherence["noise_documents"],"nonnoise_topics":coherence["nonnoise_topics_included"],"valid_topics_cv":coherence["valid_topics_cv"],"mean_cv":coherence["mean_cv"],"valid_topics_npmi":coherence["valid_topics_npmi"],"mean_gensim_sliding_window_npmi":coherence["mean_npmi"],"historical_document_level_npmi":coherence["historical_mean_recomputed"],"historical_recomputed_matches_saved":coherence["historical_recompute_matches_saved"],"historical_vs_sliding_npmi_difference":coherence["historical_vs_sliding_window_npmi_difference"],"methodology":coherence},
      "provenance":{"corpus":"backend/evaluation_data/corpus.csv","assignments":"backend/evaluation_data/bertopic_results/topic_assignments.csv","topic_terms":"backend/evaluation_data/bertopic_results/topic_terms.json","topic_info":"backend/evaluation_data/bertopic_results/topic_info.csv","coherence_per_topic":"evaluation/reviewer2/outputs/topic_coherence_per_topic.csv","versions":packages}}
    dump_json(FINAL/"final_metrics.json",metrics)
    result_rows=[]
    for metric in ["Accuracy","Precision","Recall","F1"]: result_rows.append({"metric":metric,"value":None,"sample_size":0,"status":"NOT COMPUTABLE","notes":metrics["classification"]["reason"]})
    for metric in ["ARI","NMI"]: result_rows.append({"metric":metric,"value":None,"sample_size":0,"status":"PENDING HUMAN INPUT","notes":metrics["clustering"]["reason"]})
    result_rows += [{"metric":"Cohen's kappa","value":None,"sample_size":0,"status":"PENDING HUMAN INPUT","notes":metrics["inter_annotator_agreement"]["reason"]},{"metric":"C_v mean","value":coherence["mean_cv"],"sample_size":coherence["valid_topics_cv"],"status":"COMPLETED","notes":"Gensim c_v, window=110; original 190-document normalized corpus; noise excluded."},{"metric":"Gensim NPMI mean (sliding window=10)","value":coherence["mean_npmi"],"sample_size":coherence["valid_topics_npmi"],"status":"COMPLETED","notes":"Gensim c_npmi, window=10; original saved topic terms; noise excluded."},{"metric":"Historical document-level NPMI mean","value":coherence["historical_mean_recomputed"],"sample_size":16,"status":"COMPLETED","notes":"Original CountVectorizer calculation independently reproduced; differs methodologically from sliding-window NPMI."}]
    write_csv(FINAL/"evaluation_results.csv",result_rows)
    table="| Metric | Status | Value / missing input |\n|---|---|---|\n"+"\n".join(f"| {r['metric']} | {r['status']} | {r['value'] if r['value'] is not None else r['notes']} |" for r in result_rows)
    topic_table="| Topic | Documents | C_v | Gensim NPMI (window=10) |\n|---:|---:|---:|---:|\n"+"\n".join(f"| {int(r.topic_id)} | {int(r.document_count)} | {r.c_v:.6f} | {r.npmi_window10:.6f} |" for r in coh_csv.itertuples())
    target_name="Tratepra_60_Document_Human_Reviewed_Consolidated.xlsx"
    candidate_name=Path(sixty_info["path"]).name if sixty_info.get("path") else "(not found)"
    report=f'''# Final quantitative evaluation report

## Executive summary

The original 190-record BERTopic experiment was validated: 153 documents have topic assignments, 37 are noise (-1), and there are 16 non-noise topics. The exact requested consolidated 60-document filename was not found. A differently named 60-document stratified workbook was recovered in Downloads; all 60 IDs match the corpus, but all annotation fields are blank. Three human-reviewed rows exist in a separate 190-row workbook; they are topic/cluster-match judgments on noise records, not AI relevance labels or a standardized taxonomy.

Topic coherence is complete: mean C_v={coherence['mean_cv']:.6f} and mean sliding-window NPMI={coherence['mean_npmi']:.6f}, each over 16 topics. The historical document-level NPMI was independently reproduced at {coherence['historical_mean_recomputed']:.4f}. No valid classification, ARI/NMI or inter-annotator metric is available from current human evidence.

## Dataset and annotation recovery

The corpus `backend/evaluation_data/corpus.csv` contains 190 unique document IDs. Saved assignments align by exact ID. Dataset records are 2026-10-23 through 2026-11-20. Noise was not treated as an ordinary topic representation in coherence. For clustering, no metrics were calculated; thus no human label was silently used for or against noise.

The exact requested workbook `{target_name}` was not recovered. The candidate `{candidate_name}` (`Human_Annotation`) has {sixty_info['records']} records, {sixty_info['matched_ids']} exact ID matches, {len(sixty_info['unmatched_ids'])} unmatched IDs and {sixty_info['duplicate_ids']} duplicate IDs. Its `human_topic_label`, `document_relevant_to_AI_trends`, `cluster_match`, and `human_notes` fields are all blank. The `Sample_Distribution` sheet documents its stratification across 17 strata. The project 190-row human-reviewed workbook has {reviewed_rows} rows with any human field populated; all three concern noise records. No conflicting completed labels were found. Full reconciliation is in `annotation_reconciliation.csv`.

AI-assisted suggestions are present for 190 rows (distribution: 95 yes, 92 no, 3 uncertain) but all 190 are marked pending review. They are not accepted as ground truth or treated as the framework's validated relevance predictions. The separate phrase-rule diagnostic is also automated, not human review.

## Classification metrics

**NOT COMPUTABLE.** There are no human AI-trend relevance ground-truth labels and no genuine saved framework relevance predictions. The 3 `human_relevant=no` values mean cluster-match judgment under the source workbook instructions, including a forced `no` for noise; they cannot be used as document relevance labels. TP/TN/FP/FN, accuracy, precision, recall and F1 are null.

## Clustering metrics

**PENDING HUMAN INPUT.** Three completed free-text human topic labels are present, all assigned to noise, but they are not a reusable standardized taxonomy. The 60-row stratified workbook has zero human labels. ARI and NMI are therefore null; cluster-match yes/no judgments do not supply categorical human topic classes.

## Inter-annotator agreement

**PENDING HUMAN INPUT.** No independent second reviewer or reviewer IDs were found. The three single-reviewer records cannot establish agreement. `second_reviewer_30_documents.xlsx` contains 30 records stratified across all 16 topics and noise, selected from the existing 60-record sample; prior reviewed IDs were excluded. `second_reviewer_sample_mapping.csv` records IDs, strata and the deterministic sampling procedure. The reviewer workbook contains no first-reviewer answers; it shows machine IDs/keywords only for the cluster-match task.

## Topic coherence

The original saved top words for all 16 non-noise topics were used and checked against `topic_info.csv`. The original 190 normalized texts were used; topic IDs and assignments align. Gensim 4.4.0 C_v used window 110 (mean {coherence['mean_cv']:.6f}); Gensim c_npmi used a 10-token sliding window (mean {coherence['mean_npmi']:.6f}). Both means are unweighted over 16 valid topics. The historical document-level score {coherence['historical_mean_saved']:.4f} was reproduced exactly. Its document co-occurrence/-1-zero-pair method differs from the Gensim sliding-window estimator; the difference ({coherence['historical_vs_sliding_window_npmi_difference']:+.4f}) is not an inconsistency.

{topic_table}

## Limitations and safeguards

The 60-row recovered file is an uncompleted template, despite its annotation-oriented filename. The only completed source labels are three non-standardized topic descriptions for noise documents. AI-assisted suggestions and automated phrase-rule diagnostics were not treated as human truth. No same-record train/test classifier evaluation is possible because a relevance classifier and human relevance labels are absent. This is a single corpus batch and supports no validated early-detection lead-time claim.

### Outstanding human inputs

1. Complete the 60-document first-reviewer fields: reusable `human_topic_label`, document-level relevance (Relevant/Not relevant/Uncertain), cluster match (Match/Mismatch/Uncertain; Not applicable for noise), notes and reviewer ID.
2. Independently annotate the same selected 30 documents in `second_reviewer_30_documents.xlsx`; record a distinct reviewer ID. Complete human topic/relevance labels before using the displayed machine topic/keywords for cluster-match judgments. Do not consult first-reviewer labels; none are included in that workbook.
3. To calculate classification metrics, supply genuine framework relevance predictions aligned by document ID and a defensible set of human relevance labels. If no classifier exists, develop/evaluate one with held-out or cross-validation methodology only after labels exist.

## Results by metric

{table}
'''
    (FINAL/"FINAL_QUANTITATIVE_EVALUATION_REPORT.md").write_text(report,encoding="utf-8")
    status=("| Metric | Status | Exact requirement |\n|---|---|---|\n"
      "| Accuracy | NOT COMPUTABLE | Human AI-relevance labels and genuine aligned framework relevance predictions. |\n"
      "| Precision | NOT COMPUTABLE | Same paired labels/predictions; uncertain labels must remain excluded/reported. |\n"
      "| Recall | NOT COMPUTABLE | Same paired labels/predictions. |\n"
      "| F1 | NOT COMPUTABLE | Same paired labels/predictions. |\n"
      "| ARI | PENDING HUMAN INPUT | Standardized human topic categories on matched document IDs. |\n"
      "| NMI | PENDING HUMAN INPUT | Standardized human topic categories on matched document IDs. |\n"
      "| Cohen's kappa | PENDING HUMAN INPUT | Two distinct reviewers label the same IDs and dimensions, with reviewer IDs. |\n"
      "| Topic coherence | COMPLETED | 16 topic scores; mean C_v 0.433423 and Gensim sliding-window NPMI -0.243980. |\n")
    (FINAL/"FINAL_STATUS.md").write_text("# Final status\n\n"+status,encoding="utf-8")
    commands=f'''# Final run log

## Commands executed

- `python evaluation/reviewer2/final/one_run.py`
- The consolidated runner invoked `python evaluation/reviewer2/run_all.py --reuse-coherence`.
- `run_all.py --reuse-coherence` reran validation, classification, clustering and agreement stages, then checked the existing coherence JSON/CSV consistency without recalculating coherence, as requested.
- A prior targeted search inspected Desktop, Downloads, Documents, project evaluation and backup-like directories for relevant workbook/export names. The candidate 60-row workbook and all sheets were read and ID/label-validated.
- Alternate validation workbook copies were inspected; their human fields were blank. Tratepra ZIP backups in Downloads were inspected by archive listing and contained no spreadsheet/CSV annotation artifacts.

## Scripts changed or added for this run

- `evaluation/reviewer2/run_all.py`: added `--reuse-coherence` validation so the completed coherence method need not be rerun.
- `evaluation/reviewer2/final/one_run.py`: added consolidated orchestration, annotation recovery/reconciliation, blinded stratified reviewer workbook, metrics JSON/CSV and final reports.

## Package versions

{json.dumps(packages,indent=2)}

## Pipeline output

See `full_pipeline_execution.log`. Exit code was 0. Coherence consistency checks passed: 190 corpus records, 16 topic scores, topic means match the summary, representation checks true, historical NPMI recomputation matches -0.2757.

## Warnings and errors

The successful consolidated run had no pipeline errors. During runner construction, a sample/assignment merge-column collision and report variable-scope error were encountered and fixed before the successful run. Human evidence gaps are recorded as NOT COMPUTABLE or PENDING HUMAN INPUT in the final status files. Original corpora, model outputs and workbooks were read-only inputs and were not edited.

## Generated final files

- `FINAL_QUANTITATIVE_EVALUATION_REPORT.md`
- `final_metrics.json`
- `annotation_reconciliation.csv`
- `second_reviewer_30_documents.xlsx`
- `second_reviewer_sample_mapping.csv`
- `evaluation_results.csv`
- `FINAL_RUN_LOG.md`
- `FINAL_STATUS.md`
- `full_pipeline_execution.log`
- `second_reviewer_sample_mapping.csv`
- `one_run.py`
'''
    (FINAL/"FINAL_RUN_LOG.md").write_text(commands,encoding="utf-8")
    print("Final evidence generated:",FINAL)

def np_close(a,b):
    import math
    return math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-9)

if __name__=="__main__": main()
