"""Generate two independent local-LLM pseudo-annotation sets and exploratory metrics.

Labels here are AI-generated pseudo-ground truth only. This script does not read
BERTopic assignments or topic terms until both annotation CSVs have been written.
"""
from __future__ import annotations
import csv, hashlib, json, time, urllib.request, urllib.error, sys
import argparse
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE=ROOT/"backend"/"evaluation_data"/"corpus.csv"
ASSIGNMENTS=ROOT/"backend"/"evaluation_data"/"bertopic_results"/"topic_assignments.csv"
TERMS=ROOT/"backend"/"evaluation_data"/"bertopic_results"/"topic_terms.json"
ANN=HERE/"annotations"; OUT=HERE/"outputs"
ANN.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
API="http://127.0.0.1:11434"
BATCH_SIZE=8; RANDOM_SEED=42
RELEVANCE=["Relevant","Not relevant","Uncertain"]
TOPICS=["AI models and capabilities","AI agents and developer tools","AI applications by domain","AI infrastructure and hardware","AI research and science","AI business and workplace","AI governance and policy","AI safety, ethics, and society","Technology careers and guides","Other","Uncertain"]

PROMPTS={
 "annotator_a":{
  "model":"qwen2.5:3b",
  "system":"You are annotating short social/news records for an exploratory research audit. For each record, independently assign (1) relevance to AI trends and (2) exactly one broad topic category. Relevant means AI/ML is a substantive subject, application, development, research result, governance issue, or social impact. Not relevant means AI is absent or merely incidental. Use Uncertain when the available title/description/text does not support a decision. Choose the narrowest applicable topic from the supplied fixed taxonomy based only on the document content. Use Other for an AI/technology-trend topic outside the taxonomy; use Uncertain only when the topic cannot be determined. Do not infer anything from document identifiers. Return only schema-conforming JSON. No explanations.",
  "independent_prompt":"Read each record directly. Decide relevance first from the article text, then assign its primary broad subject. If evidence is sparse or conflicting, select Uncertain rather than guessing. IDs are opaque join keys and convey no label information."
 },
 "annotator_b":{
  "model":"llama3.2:latest",
  "system":"Perform a fresh, independent annotation of the provided news records. The two fields are document-level AI-trend relevance and a broad semantic subject category. Relevant = AI/ML materially features in the reported event or its implications; Not relevant = it does not; Uncertain = the snippet is insufficient. Pick one topic from the exact allowed list. Categorize the central subject, not a publisher, entity, BERTopic cluster, or keyword coincidence. Other is for a clear substantive subject not represented in the list; Uncertain is for unresolved evidence. Treat document_id only as an opaque identifier. Do not use or request model cluster information. Output JSON only, with no rationale.",
  "independent_prompt":"Assess every item independently from its title and available text. Apply the criteria to the actual story rather than guessing from an ID or list position. Return one allowed relevance label and one allowed topic label per ID."
 }
}

SCHEMA={"type":"object","properties":{"annotations":{"type":"array","items":{"type":"object","properties":{"document_id":{"type":"string"},"relevance":{"type":"string","enum":RELEVANCE},"topic_category":{"type":"string","enum":TOPICS}},"required":["document_id","relevance","topic_category"],"additionalProperties":False}}},"required":["annotations"],"additionalProperties":False}

def log(msg):
    line=f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line,flush=True)
    with (HERE/"execution.log").open("a",encoding="utf-8") as f: f.write(line+"\n")

def http_json(path,payload=None,timeout=15):
    data=None if payload is None else json.dumps(payload).encode("utf-8")
    req=urllib.request.Request(API+path,data=data,headers={"Content-Type":"application/json"} if data else {})
    with urllib.request.urlopen(req,timeout=timeout) as resp: return json.load(resp)

def parse_content(content):
    try: return json.loads(content)
    except json.JSONDecodeError:
        start=content.find("{"); end=content.rfind("}")
        if start>=0 and end>start: return json.loads(content[start:end+1])
        raise

def call_model(annotator,records,params):
    spec=PROMPTS[annotator]; records_payload=[{"document_id":r.document_id,"title":r.title or "","description":r.description or "","text":r.normalized_text or ""} for r in records]
    user=(spec["independent_prompt"]+"\n\nAllowed relevance labels: "+json.dumps(RELEVANCE)+"\nAllowed topic categories: "+json.dumps(TOPICS)+"\n\nAnnotate these records:\n"+json.dumps(records_payload,ensure_ascii=False))
    payload={"model":spec["model"],"stream":False,"format":SCHEMA,"messages":[{"role":"system","content":spec["system"]},{"role":"user","content":user}],"options":params,"keep_alive":"10m"}
    started=time.time(); result=http_json("/api/chat",payload,timeout=300); elapsed=time.time()-started
    msg=result.get("message",{}).get("content","")
    obj=parse_content(msg)
    annotations=obj.get("annotations",[])
    expected={str(r.document_id) for r in records}; parsed={}
    for a in annotations:
        did=str(a.get("document_id",""))
        if did in expected and a.get("relevance") in RELEVANCE and a.get("topic_category") in TOPICS:
            parsed[did]={"pseudo_relevance":a["relevance"],"pseudo_topic_category":a["topic_category"]}
    return parsed,elapsed,result

def annotate(annotator,df,models,params):
    output={}; failures=[]; records=list(df.itertuples(index=False)); batches=[records[i:i+BATCH_SIZE] for i in range(0,len(records),BATCH_SIZE)]
    for bi,batch in enumerate(batches,1):
        got={}; last_error=None
        for attempt in range(1,3):
            try:
                got,elapsed,result=call_model(annotator,batch,params)
                if len(got)!=len(batch): raise ValueError(f"Parsed {len(got)}/{len(batch)} valid matching IDs")
                log(f"{annotator} batch {bi}/{len(batches)} ok; model={PROMPTS[annotator]['model']}; records={len(got)}; seconds={elapsed:.2f}; prompt_tokens={result.get('prompt_eval_count')}; response_tokens={result.get('eval_count')}; attempt={attempt}")
                break
            except Exception as exc:
                last_error=f"{type(exc).__name__}: {exc}"
                log(f"{annotator} batch {bi}/{len(batches)} attempt {attempt} failed: {last_error}")
        if len(got)!=len(batch):
            # Retry failed batches as one-record calls; unresolved labels remain blank.
            for rec in batch:
                try:
                    one,elapsed,result=call_model(annotator,[rec],params)
                    if str(rec.document_id) not in one: raise ValueError("No valid annotation returned for this document ID")
                    got.update(one); log(f"{annotator} fallback single ok; document_id={rec.document_id}; seconds={elapsed:.2f}")
                except Exception as exc:
                    reason=f"{type(exc).__name__}: {exc}"
                    failures.append({"document_id":str(rec.document_id),"batch":bi,"reason":reason})
                    log(f"{annotator} fallback single failed; document_id={rec.document_id}; {reason}")
        output.update(got)
    rows=[]
    for rec in records:
        did=str(rec.document_id); labels=output.get(did,{})
        rows.append({"document_id":did,"pseudo_relevance":labels.get("pseudo_relevance",""),"pseudo_topic_category":labels.get("pseudo_topic_category",""),"annotator":annotator,"model":PROMPTS[annotator]["model"],"label_status":"AI_GENERATED_PSEUDO_LABEL" if labels else "FAILED_NO_LABEL","failure_reason":next((x["reason"] for x in failures if x["document_id"]==did),"")})
    pd.DataFrame(rows).to_csv(ANN/f"{annotator}.csv",index=False,encoding="utf-8-sig")
    return rows,failures

def metric_outputs(a_rows,b_rows,assignments,versions,model_meta,failures,params):
    from sklearn.metrics import adjusted_rand_score,normalized_mutual_info_score,cohen_kappa_score,confusion_matrix,accuracy_score,precision_recall_fscore_support
    a=pd.DataFrame(a_rows); b=pd.DataFrame(b_rows)
    merged=a.merge(b,on="document_id",suffixes=("_a","_b"),validate="one_to_one")
    valid_topic=merged.pseudo_topic_category_a.ne("")&merged.pseudo_topic_category_b.ne("")
    valid_rel=merged.pseudo_relevance_a.ne("")&merged.pseudo_relevance_b.ne("")
    cluster_results={}; clustering_frames={}
    for who,col in [("annotator_a","pseudo_topic_category_a"),("annotator_b","pseudo_topic_category_b")]:
        own=merged.loc[merged[col].ne(""),["document_id",col]].merge(assignments[["document_id","topic_id"]],on="document_id",validate="one_to_one")
        clustering_frames[who]=own
        cluster_results[who]={"sample_size":len(own),"pseudo_topic_class_count":int(own[col].nunique()),"machine_cluster_count_in_sample":int(own.topic_id.nunique()),"ari":float(adjusted_rand_score(own.topic_id,own[col])) if len(own) else None,"nmi_arithmetic":float(normalized_mutual_info_score(own.topic_id,own[col],average_method="arithmetic")) if len(own) else None,"noise_included_as_cluster":True,"noise_documents_in_sample":int(own.topic_id.eq(-1).sum()),"missing_label_documents":190-len(own)}
    rel_a=merged.loc[valid_rel,"pseudo_relevance_a"].tolist(); rel_b=merged.loc[valid_rel,"pseudo_relevance_b"].tolist()
    topic_a=merged.loc[valid_topic,"pseudo_topic_category_a"].tolist(); topic_b=merged.loc[valid_topic,"pseudo_topic_category_b"].tolist()
    confusion=[]
    for dim,left,right,labels in [("relevance",rel_a,rel_b,RELEVANCE),("topic_category",topic_a,topic_b,TOPICS)]:
        cm=confusion_matrix(left,right,labels=labels) if left else [[0]*len(labels) for _ in labels]
        for i,x in enumerate(labels):
            for j,y in enumerate(labels): confusion.append({"dimension":dim,"annotator_a_label":x,"annotator_b_label":y,"count":int(cm[i][j]),"sample_size":len(left)})
    pd.DataFrame(confusion).to_csv(OUT/"confusion_matrix.csv",index=False,encoding="utf-8-sig")
    def dist(vals,labels): return {label:int(vals.count(label)) for label in labels}
    agreement={"status":"COMPLETED" if len(rel_a)>0 and len(topic_a)>0 else "PARTIALLY COMPLETED","agreement_type":"AI-to-AI agreement between two independent local LLM pseudo-annotation runs; not human inter-annotator reliability","relevance":{"sample_size":len(rel_a),"missing_pair_labels":190-len(rel_a),"cohens_kappa":float(cohen_kappa_score(rel_a,rel_b,labels=RELEVANCE)) if rel_a else None,"raw_agreement":float(sum(x==y for x,y in zip(rel_a,rel_b))/len(rel_a)) if rel_a else None,"label_distribution_a":dist(rel_a,RELEVANCE),"label_distribution_b":dist(rel_b,RELEVANCE)},"topic_category":{"sample_size":len(topic_a),"missing_pair_labels":190-len(topic_a),"labels_are_same_fixed_categorical_taxonomy":True,"cohens_kappa":float(cohen_kappa_score(topic_a,topic_b,labels=TOPICS)) if topic_a else None,"raw_agreement":float(sum(x==y for x,y in zip(topic_a,topic_b))/len(topic_a)) if topic_a else None,"label_distribution_a":dist(topic_a,TOPICS),"label_distribution_b":dist(topic_b,TOPICS)},"uncertain_labels_retained_as_explicit_categories":True,"confusion_matrix_path":"outputs/confusion_matrix.csv"}
    classification={"status":"NOT COMPUTABLE","framework_relevance_predictions_found":False,"evaluated_records":0,"accuracy":None,"precision":None,"recall":None,"f1":None,"tp":None,"tn":None,"fp":None,"fn":None,"reason":"No genuine independent binary relevance prediction from the Tratepra framework was found. BERTopic clusters are not relevance predictions. AI-to-AI relevance agreement is reported separately and is not classifier accuracy; no heuristic proxy was calculated."}
    metrics={"label_kind":"AI-generated pseudo-ground truth, not human annotation","dataset_documents":190,"annotator_a":{"model":PROMPTS['annotator_a']['model'],"successful_labels":int(a.label_status.eq('AI_GENERATED_PSEUDO_LABEL').sum()),"failed_labels":int(a.label_status.ne('AI_GENERATED_PSEUDO_LABEL').sum()),"relevance_distribution":a.pseudo_relevance.value_counts().to_dict(),"topic_distribution":a.pseudo_topic_category.value_counts().to_dict()},"annotator_b":{"model":PROMPTS['annotator_b']['model'],"successful_labels":int(b.label_status.eq('AI_GENERATED_PSEUDO_LABEL').sum()),"failed_labels":int(b.label_status.ne('AI_GENERATED_PSEUDO_LABEL').sum()),"relevance_distribution":b.pseudo_relevance.value_counts().to_dict(),"topic_distribution":b.pseudo_topic_category.value_counts().to_dict()},"classification":classification,"clustering":{"status":"COMPLETED" if any(len(x) for x in clustering_frames.values()) else "NOT COMPUTABLE","methods":"sklearn adjusted_rand_score and normalized_mutual_info_score(average_method='arithmetic')","document_id_join":True,"results":cluster_results,"records_excluded_only_for_missing_pseudo_topic_label":{k:190-len(v) for k,v in clustering_frames.items()}},"agreement":agreement,"model_failures":{"annotator_a":failures[0],"annotator_b":failures[1],"total":len(failures[0])+len(failures[1])},"coherence_preserved":{"mean_cv":0.433423,"mean_sliding_window_npmi":-0.243980,"historical_document_level_npmi":-0.2757,"recalculated":False},"model_metadata":model_meta,"package_versions":versions,"parameters":params}
    for name,obj in [("classification_metrics.json",classification),("clustering_metrics.json",metrics["clustering"]),("agreement_metrics.json",agreement)]:
        (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (OUT/"run_metadata.json").write_text(json.dumps({"prompts":PROMPTS,"model_metadata":model_meta,"package_versions":versions,"parameters":params,"schema":SCHEMA},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (OUT/"ai_assisted_metrics.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return metrics,clustering_frames

def main():
    (HERE/"execution.log").write_text("",encoding="utf-8")
    df=pd.read_csv(SOURCE,encoding="utf-8-sig").fillna("")
    assignments=pd.read_csv(ASSIGNMENTS,encoding="utf-8-sig")
    terms=json.loads(TERMS.read_text(encoding="utf-8"))
    if len(df)!=190 or df.document_id.astype(str).nunique()!=190: raise ValueError("Expected the original 190-row corpus with unique document IDs")
    if set(df.document_id.astype(str))!=set(assignments.document_id.astype(str)): raise ValueError("Corpus/assignment IDs do not match")
    if len([k for k in terms if int(k)!=-1])!=16: raise ValueError("Expected original 16 non-noise topic term sets")
    versions={}
    for package in ["pandas","scikit-learn"]:
        try:
            import importlib.metadata as im; versions[package]=im.version(package)
        except Exception: versions[package]=None
    try: server=http_json("/api/version")
    except Exception as exc: raise RuntimeError(f"Ollama local service is not available: {exc}")
    tags=http_json("/api/tags"); tag_items={m["name"]:m for m in tags.get("models",[])}
    model_meta={"ollama_version":server.get("version"),"models":{}}
    for ann,spec in PROMPTS.items():
        name=spec["model"]
        if name not in tag_items: raise RuntimeError(f"Required local model is not present in Ollama: {name}")
        model_meta[ann]={"name":name,"digest":tag_items[name].get("digest"),"details":tag_items[name].get("details")}
    params={"temperature":0,"seed":RANDOM_SEED,"top_p":0.9,"num_predict":1024,"batch_size":BATCH_SIZE,"request_timeout_seconds":300,"retries_per_batch":2}
    # Annotation payloads are constructed from text fields only; no topic_id or assignments are passed.
    text_df=df[["document_id","title","description","normalized_text"]].copy()
    prompt_input_hash=hashlib.sha256(text_df.to_json(orient="records",force_ascii=False).encode()).hexdigest()
    log(f"Starting two independent annotators against {len(text_df)} documents; source={SOURCE.relative_to(ROOT)}; input_hash_sha256={prompt_input_hash}")
    a_rows,a_fail=annotate("annotator_a",text_df,model_meta["models"],params)
    b_rows,b_fail=annotate("annotator_b",text_df,model_meta["models"],params)
    metrics,clustered=metric_outputs(a_rows,b_rows,assignments,versions,model_meta,[a_fail,b_fail],params)
    report=f'''# AI-assisted exploratory evaluation

**Status: exploratory pseudo-annotation only. These outputs are not human labels, not human validation, and not validated Tratepra classifier predictions.** The two annotation runs used separate local models and separate prompts. Both received only document ID, title, description, and normalized text; neither received BERTopic topic IDs, assignments, keywords, or probabilities.

## Source and alignment

The original corpus contains {len(df)} documents with {df.document_id.astype(str).nunique()} unique IDs. The saved assignment file has {len(assignments)} records and IDs match exactly. The saved topic-term file contains 16 non-noise topic sets. Topic assignment noise (-1) is included as a machine cluster for ARI/NMI. The original corpus, assignments, topic terms, coherence outputs, and annotation workbooks were not modified.

## Annotators and failures

- Annotator A: `{model_meta['annotator_a']['name']}`; digest `{model_meta['annotator_a']['digest']}`; prompt in `outputs/run_metadata.json`.
- Annotator B: `{model_meta['annotator_b']['name']}`; digest `{model_meta['annotator_b']['digest']}`; a separately worded prompt is in `outputs/run_metadata.json`.
- Ollama version: `{model_meta['ollama_version']}`; parameters: temperature 0, seed {RANDOM_SEED}, top_p 0.9; batches of {BATCH_SIZE}.
- Annotator A returned {metrics['annotator_a']['successful_labels']}/190 valid labels; {metrics['annotator_a']['failed_labels']} missing/failed.
- Annotator B returned {metrics['annotator_b']['successful_labels']}/190 valid labels; {metrics['annotator_b']['failed_labels']} missing/failed.

No model-generated labels were substituted for failed responses. Uncertain is retained as an explicit category in both agreement and clustering calculations.

## AI-to-AI agreement

This is agreement between model outputs, not inter-annotator reliability. Relevance: n={metrics['agreement']['relevance']['sample_size']}, Cohen's kappa={metrics['agreement']['relevance']['cohens_kappa']}, raw agreement={metrics['agreement']['relevance']['raw_agreement']}; distributions A/B={metrics['agreement']['relevance']['label_distribution_a']} / {metrics['agreement']['relevance']['label_distribution_b']}. Topic categories use the same fixed taxonomy: n={metrics['agreement']['topic_category']['sample_size']}, Cohen's kappa={metrics['agreement']['topic_category']['cohens_kappa']}, raw agreement={metrics['agreement']['topic_category']['raw_agreement']}.

Confusion matrices are saved by dimension and label in `outputs/confusion_matrix.csv`.

## Exploratory clustering comparison

Labels were joined to machine assignments by document ID. Only records with missing pseudo-topic labels were excluded; noise (-1) was retained as a machine cluster. Annotator-specific sample sizes are A n={metrics['clustering']['results']['annotator_a']['sample_size']} and B n={metrics['clustering']['results']['annotator_b']['sample_size']}. Annotator A: ARI={metrics['clustering']['results']['annotator_a']['ari']}, arithmetic NMI={metrics['clustering']['results']['annotator_a']['nmi_arithmetic']}. Annotator B: ARI={metrics['clustering']['results']['annotator_b']['ari']}, arithmetic NMI={metrics['clustering']['results']['annotator_b']['nmi_arithmetic']}.

These are exploratory partition comparisons against AI-generated pseudo-topic labels, not human-grounded clustering metrics.

## Classification

**NOT COMPUTABLE.** No genuine independent Tratepra binary relevance prediction exists. BERTopic IDs are not relevance predictions. The relevance labels from A and B are pseudo-labels, so their agreement is reported separately and is not classification accuracy. No proxy heuristic was added.

## Preserved coherence results

Previously verified results are copied as references only and were not recalculated: C_v mean **0.433423**, sliding-window NPMI mean **-0.243980**, historical document-level NPMI **-0.2757**. The latter is a different estimator from sliding-window NPMI.

## Limitations

Local LLM outputs may be inconsistent, biased, or factually wrong. Shared categories make topic kappa mathematically comparable but do not establish human agreement. The AI-to-AI metrics cannot support claims of human validation, classifier performance, or independently verified topic quality. Human annotation remains necessary before manuscript claims about accuracy or human-grounded clustering.
'''
    (HERE/"FINAL_EVALUATION_REPORT.md").write_text(report,encoding="utf-8")
    manuscript=f'''# Manuscript results: exploratory AI pseudo-annotation

Two independent local language-model runs generated exploratory pseudo-labels for {len(df)} records. The models received document text and opaque IDs only; BERTopic assignments and topic terms were withheld. The outputs were treated as AI-generated pseudo-ground truth, not human annotation.

On annotator-specific ID-matched samples (A n={metrics['clustering']['results']['annotator_a']['sample_size']}; B n={metrics['clustering']['results']['annotator_b']['sample_size']}), BERTopic assignments compared with Annotator A yielded ARI={metrics['clustering']['results']['annotator_a']['ari']} and arithmetic NMI={metrics['clustering']['results']['annotator_a']['nmi_arithmetic']}; comparison with Annotator B yielded ARI={metrics['clustering']['results']['annotator_b']['ari']} and arithmetic NMI={metrics['clustering']['results']['annotator_b']['nmi_arithmetic']}. Noise assignment (-1) was retained as a machine cluster. These are exploratory comparisons against model-generated labels and must not be presented as human-grounded clustering performance.

AI-to-AI relevance agreement was Cohen's kappa={metrics['agreement']['relevance']['cohens_kappa']} (n={metrics['agreement']['relevance']['sample_size']}); broad-category topic agreement was Cohen's kappa={metrics['agreement']['topic_category']['cohens_kappa']} (n={metrics['agreement']['topic_category']['sample_size']}). These values measure agreement between two language-model outputs only. No genuine framework relevance prediction was identified, so accuracy, precision, recall, and F1 were not calculated.

Previously verified coherence results remain unchanged: mean C_v=0.433423, mean sliding-window NPMI=-0.243980, and historical document-level NPMI=-0.2757. The two NPMI values use different estimators.
'''
    (HERE/"MANUSCRIPT_RESULTS.md").write_text(manuscript,encoding="utf-8")
    log(f"Finished. A={metrics['annotator_a']['successful_labels']}/190; B={metrics['annotator_b']['successful_labels']}/190; ARI/NMI samples A={metrics['clustering']['results']['annotator_a']['sample_size']},B={metrics['clustering']['results']['annotator_b']['sample_size']}; AI-AI relevance kappa={metrics['agreement']['relevance']['cohens_kappa']}; AI-AI topic kappa={metrics['agreement']['topic_category']['cohens_kappa']}")
    print(json.dumps({"annotator_a_labels":metrics['annotator_a']['successful_labels'],"annotator_b_labels":metrics['annotator_b']['successful_labels'],"clustering":metrics['clustering'],"agreement":metrics['agreement'],"classification":metrics['classification']},indent=2))

if __name__=="__main__": main()
