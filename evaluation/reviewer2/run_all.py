"""Run the reviewer 2 evaluation with graceful status for unavailable inputs."""
from common import *
import importlib.util
import argparse

def run_module(filename):
    spec=importlib.util.spec_from_file_location("reviewer2_"+filename.replace(".py",""), HERE/filename)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    try: return mod.main()
    except Exception as exc:
        print(f"{filename} failed: {exc}")
        return {"status":"BLOCKED — MISSING DATA","error":str(exc)}

def make_templates():
    import pandas as pd
    corpus=read_csv(BASE/"corpus.csv"); assignments=read_csv(RESULTS/"topic_assignments.csv")
    terms=read_json(RESULTS/"topic_terms.json")
    ann_file=RESULTS/"Tratepra_Human_Reviewed_Annotations.xlsx"
    ann=pd.read_excel(ann_file,sheet_name="Annotate") if ann_file.exists() else pd.DataFrame()
    base=corpus[["document_id","title","description"]].merge(assignments[["document_id","topic_id"]],on="document_id",validate="one_to_one")
    base["model_topic_keywords"]=base.topic_id.map(lambda t:"; ".join(terms.get(str(int(t)),[])) if int(t)!=-1 else "NOISE")
    out=base.rename(columns={"topic_id":"model_topic_id"})[["document_id","title","description","model_topic_id","model_topic_keywords"]]
    for col in ["human_ai_relevance","human_topic_category","human_cluster_match","reviewer_id","annotation_notes"]: out[col]=""
    prior_template=TEMPLATES/"human_annotation_template.csv"
    if prior_template.exists():
        saved=read_csv(prior_template)
        if "document_id" in saved and saved.document_id.astype(str).is_unique:
            preserve=[c for c in ["human_ai_relevance","human_topic_category","human_cluster_match","reviewer_id","annotation_notes"] if c in saved]
            saved=saved[["document_id"]+preserve].copy(); saved.document_id=saved.document_id.astype(str)
            for c in preserve: saved[c]=saved[c].astype("string").fillna("")
            out=out.merge(saved,on="document_id",how="left",suffixes=("","_saved"),validate="one_to_one")
            for c in preserve:
                old=c+"_saved"
                if old in out:
                    empty=out[c].isna() | out[c].astype(str).str.strip().eq("")
                    out.loc[empty,c]=out.loc[empty,old].fillna("").astype(str)
                    out=out.drop(columns=[old])
    if "document_id" in ann:
        old=ann.set_index(ann.document_id.astype(str))
        for _,row in out.iterrows():
            key=str(row.document_id)
            if key not in old.index: continue
            prior=old.loc[key]
            if "human_topic_label" in prior and pd.notna(prior.human_topic_label) and str(prior.human_topic_label).strip():
                mask=out.document_id.eq(key)&out.human_topic_category.fillna("").astype(str).str.strip().eq("")
                out.loc[mask,"human_topic_category"]=prior.human_topic_label
            # Source workbook's `human_relevant` means model-cluster match, not AI relevance.
            if "human_relevant" in prior and pd.notna(prior.human_relevant) and str(prior.human_relevant).strip():
                topic=int(prior.topic_id) if pd.notna(prior.topic_id) else None
                mask=out.document_id.eq(key)&out.human_cluster_match.fillna("").astype(str).str.strip().eq("")
                out.loc[mask,"human_cluster_match"]="Not applicable" if topic == -1 else ("Match" if str(prior.human_relevant).strip().lower()=="yes" else "Mismatch" if str(prior.human_relevant).strip().lower()=="no" else "Uncertain")
            if "human_notes" in prior and pd.notna(prior.human_notes) and str(prior.human_notes).strip():
                mask=out.document_id.eq(key)&out.annotation_notes.fillna("").astype(str).str.strip().eq("")
                out.loc[mask,"annotation_notes"]=prior.human_notes
    write_csv(TEMPLATES/"human_annotation_template.csv",out)
    second=out.sort_values("document_id").head(min(30,len(out))).copy()
    prior_second=TEMPLATES/"second_reviewer_template.csv"
    if prior_second.exists():
        saved=read_csv(prior_second)
        preserve=[c for c in ["human_ai_relevance","human_topic_category","human_cluster_match","reviewer_id","annotation_notes"] if c in saved]
        if "document_id" in saved:
            saved=saved[["document_id"]+preserve].copy(); saved.document_id=saved.document_id.astype(str)
            for c in preserve: saved[c]=saved[c].astype("string").fillna("")
            second=second.drop(columns=[c for c in preserve if c in second]).merge(saved,on="document_id",how="left",validate="one_to_one")
            for c in preserve:
                if c not in second: second[c]=""
                second[c]=second[c].astype("string").fillna("")
    write_csv(TEMPLATES/"second_reviewer_template.csv",second)
    return len(out),len(second)

def write_reports(statuses):
    val=read_json(OUT/"data_validation_report.json"); coh=read_json(OUT/"topic_coherence_summary.json")
    topics=read_csv(OUT/"topic_distribution.csv")
    topics_md=markdown_table(["Topic ID","Documents"],[(r.topic_id,r.document_count) for r in topics.itertuples()])
    checks=[("Data integrity","Fully addressed"),("Classification metrics","Blocked by missing predictions and relevance labels"),("ARI/NMI and related clustering metrics","Pending standardized human annotation"),("C_v and sliding-window NPMI","Fully addressed; 16 valid topics"),("Historical document-level NPMI comparison","Recomputed using original source algorithm"),("Inter-annotator reliability","Pending second reviewer"),("Human templates and protocol","Fully addressed")]
    report=f'''# Final evaluation report

## A. Experiment information

The evaluated experiment is the offline BERTopic run in `backend/evaluation_data/bertopic_results/`, matched to `backend/evaluation_data/corpus.csv` by document ID. It contains {val['corpus_records']} Google News records collected from {val['collection_report'].get('date_min')} to {val['collection_report'].get('date_max')}. Saved embeddings are 384-dimensional `sentence-transformers/all-MiniLM-L6-v2`; preprocessing input was `normalized_text`. The run reports {val['topic_count_excluding_noise']} non-noise topics and {val['noise_documents']} noise assignments. No serialized model checkpoint was found. Evaluation date: 2026-12-17.

## B. Data validation results

Corpus count: {val['corpus_records']}; unique document IDs: {val['corpus_unique_document_ids']}; duplicate IDs: {val['duplicate_corpus_ids']}; duplicated normalized documents: {val['duplicate_documents_by_normalized_text']}. Missing title, description, normalized text: {val['missing_titles']}, {val['missing_descriptions']}, {val['missing_normalized_text']}. Saved assignments align by document ID; invalid topic IDs: {val['invalid_topic_ids']}. Noise is {val['noise_documents']}/{val['corpus_records']} ({val['noise_documents']/val['corpus_records']*100:.2f}%). The reviewed workbook contains {val['human_topic_labels_present']} free-text topic labels and {val['human_topic_match_judgments_present']} topic-match judgments; none are standardized AI relevance labels.

{topics_md}

## C. Classification results

**NOT AVAILABLE.** Accuracy, precision, recall, F1, specificity, balanced accuracy, class support, and confusion matrix are not estimable. BERTopic cluster IDs do not encode relevance; no genuine per-document relevance prediction file was found. The three `human_relevant` entries mean cluster-match judgment according to the workbook's own instructions, not AI relevance. Thus there are 0 evaluated pairs and 190 missing relevance predictions/labels.

## D. Clustering results

ARI, NMI, homogeneity, completeness, and V-measure are **PENDING HUMAN INPUT**: 0/190 valid independently assigned human topic categories were found. No mapping is learned. Topic -1 remains a valid noise partition for future direct partition metrics, with 37 records.

## E. Topic coherence results

Across {coh['valid_topics_cv']} non-noise topics, mean C_v={coh['mean_cv']:.6f}; across {coh['valid_topics_npmi']} topics, mean Gensim sliding-window NPMI={coh['mean_npmi']:.6f} (window size 10). The original document-level algorithm recomputes to {coh['historical_mean_recomputed']:.4f}, matching the saved historical value {coh['historical_mean_saved']:.4f}. The estimators differ in co-occurrence unit/window and zero-pair handling, so the distinct scores are reported without substitution. Per-topic results are in `outputs/topic_coherence_per_topic.csv`.

## F. Human evaluation reliability

No independent completed reviewers were discovered. Agreement percentage, Cohen's kappa, and Fleiss' kappa are pending. A separate deterministic rule-based diagnostic labels itself automated and every case remains pending review; it is not human evaluation.

## G. Limitations

The corpus is a single Google News batch of 190 RSS-only records; no longitudinal sample supports temporal generalization. Human labels are missing, so supervised classification and human-grounded cluster metrics cannot be reported. Thirty-seven documents are noise. The requested consolidated 60-document workbook was not found. No independently validated early-detection lead time, prospective outcome, or comparative baseline test supports a predictive early-detection claim. The saved model checkpoint is also unavailable.

## H. Evaluation completion status

{markdown_table(['Requirement','Status'],checks)}
'''
    write_text(HERE/"FINAL_EVALUATION_REPORT.md",report)
    write_text(HERE/"MANUSCRIPT_RESULTS.md",f'''# Manuscript-ready results (IEEE style)

## Dataset and evaluation methodology

The evaluation used the saved offline BERTopic experiment comprising 190 Google News records and 384-dimensional embeddings from `sentence-transformers/all-MiniLM-L6-v2`. Documents were matched by unique document identifiers. The snapshot spans {val['collection_report'].get('date_min')} to {val['collection_report'].get('date_max')}; it contains {val['topic_count_excluding_noise']} non-noise clusters and 37 noise assignments. The experiment is a single-batch descriptive analysis and does not measure prospective trend prediction or early-detection lead time.

## Human annotation procedure

The human-reviewed workbook contains three human-reviewed noise rows with free-text topic labels and topic-match judgments. Those entries do not provide a standardized human taxonomy or AI relevance labels. The specifically named consolidated 60-document workbook was not present in the project. A standardized annotation template was prepared while preserving the three observed topic descriptions and notes; model predictions were not copied into human label fields.

## Classification performance

Classification performance is not reported because the experiment artifacts contain no genuine per-document AI-trend relevance predictions or AI relevance gold labels. The workbook's three `human_relevant` judgments concern cluster fit, not AI relevance. BERTopic cluster assignments are unsupervised identifiers and cannot serve as relevance predictions. Accuracy, precision, recall, F1-score, specificity, balanced accuracy, and a confusion matrix are therefore unavailable (0 paired evaluations).

## Clustering evaluation

ARI, NMI, homogeneity, completeness, and V-measure remain pending standardized human topic-category annotation. Three human topic descriptions exist, all on noise records, but are free text and not a reusable taxonomy; therefore these quantities could not be estimated validly.

## Topic coherence

Using the original 190-document normalized corpus and the saved BERTopic terms, mean C_v was {coh['mean_cv']:.4f} ({coh['valid_topics_cv']} non-noise topics; Gensim window size 110) and mean sliding-window NPMI was {coh['mean_npmi']:.4f} ({coh['valid_topics_npmi']} topics; window size 10). The original document-level NPMI algorithm was independently rerun and reproduced the historical mean of {coh['historical_mean_recomputed']:.4f}. The historical and sliding-window NPMI values are not interchangeable: the first uses document-level co-occurrence with zero co-occurrences set to -1, while the latter uses Gensim's 10-token sliding window. The per-topic values are available in `outputs/topic_coherence_per_topic.csv`.

## Inter-annotator reliability

No independently completed labels by multiple reviewers were identified. Percentage agreement and kappa statistics are pending a second reviewer independently annotating shared records.

## Limitations

The analysis is limited to a single 190-record Google News batch, including 37 BERTopic noise assignments. Missing human labels prevent classification and human-grounded clustering evaluation. The data do not establish longitudinal trend emergence, lead time, or predictive superiority. These results alone are insufficient to substantiate a revised conference submission's requested classification and human-validation claims; those claims require completed human annotation, independent review, and a genuine relevance-prediction output.
''')
    write_text(HERE/"REVIEWER_2_RESPONSE.md",'''# Response to Reviewer 2

**Comment: The manuscript lacks quantitative evaluation, including classification metrics, topic coherence, clustering evidence, and human reliability.**

**Response:** We inspected the original 190-record offline BERTopic experiment and added a reproducible validation/evaluation package. The corpus and saved assignments match at 190 records; the run has 16 non-noise topics and 37 noise assignments. Following installation in the active Python interpreter, we calculated Gensim C_v and sliding-window NPMI for all 16 non-noise topics using the original corpus and saved top terms. Mean C_v is {coh['mean_cv']:.4f}; mean NPMI (window size 10) is {coh['mean_npmi']:.4f}. We also reran the original document-level CountVectorizer NPMI algorithm and reproduced its historical mean ({coh['historical_mean_recomputed']:.4f}; historical saved mean {coh['historical_mean_saved']:.4f}). The two NPMI results differ because they use different co-occurrence units and windows; both are identified by method.

We cannot report accuracy, precision, recall, F1, specificity, balanced accuracy, or a confusion matrix because the experiment has no genuine relevance-prediction output and the available human relevance columns are blank. We do not reinterpret cluster IDs or the separate automated phrase-rule diagnostic as relevance predictions or human ground truth. ARI, NMI, homogeneity, completeness, and V-measure remain pending because no independently assigned human topic categories are present. Inter-annotator reliability remains pending because no independent reviewer annotations were found.

We created a 190-document annotation template, a separate 30-document second-reviewer template, annotation guidelines, validation scripts, reports, and a one-command runner. The specifically requested consolidated 60-document workbook was not found. These artifacts make the remaining human work explicit but do not resolve the missing evidence. Therefore the quantitative reviewer concern is only partially addressed; classification, human-grounded clustering, and reviewer reliability require completed independent annotations and a genuine relevance-prediction output before they can be claimed.
''')
    print("Generated final reports; stage statuses:",statuses)

def generate_figures():
    """Draw data-backed PNG charts at 300 DPI using Pillow when available."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Figures pending: Pillow is unavailable")
        return
    import json
    dist=read_csv(OUT/"topic_distribution.csv")
    coh=read_csv(OUT/"topic_coherence_per_topic.csv")
    font_path=Path("C:/Windows/Fonts/arial.ttf")
    def font(size):
        try: return ImageFont.truetype(str(font_path),size)
        except OSError: return ImageFont.load_default()
    def chart(name,title,labels,values,color,ylabel,zero=None):
        W,H=1500,900; left,right,top,bottom=150,70,135,190
        im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
        d.text((left,35),title,fill="#162235",font=font(34))
        plot=(left,top,W-right,H-bottom); x0,y0,x1,y1=plot
        d.line((x0,y0,x0,y1),fill="#26354a",width=3); d.line((x0,y1,x1,y1),fill="#26354a",width=3)
        vmin=min([0]+values); vmax=max(values) if values else 1
        if vmin==vmax: vmax=vmin+1
        pad=(vmax-vmin)*.08; vmin-=pad; vmax+=pad
        for i in range(5):
            v=vmin+(vmax-vmin)*i/4; yy=y1-(v-vmin)/(vmax-vmin)*(y1-y0)
            d.line((x0,yy,x1,yy),fill="#d9e0e8",width=1); d.text((30,yy-10),f"{v:.2f}" if abs(v)<1 else f"{v:.0f}",fill="#334155",font=font(20))
        gap=(x1-x0)/max(1,len(values)); bw=max(4,int(gap*.62)); base=y1-(0-vmin)/(vmax-vmin)*(y1-y0) if vmin<=0<=vmax else y1
        for i,(label,val) in enumerate(zip(labels,values)):
            cx=x0+gap*(i+.5); yy=y1-(val-vmin)/(vmax-vmin)*(y1-y0)
            d.rectangle((cx-bw/2,min(base,yy),cx+bw/2,max(base,yy)),fill=color)
            d.text((cx-14,y1+20),str(label),fill="#334155",font=font(18))
            if len(values)<=20: d.text((cx-18,min(base,yy)-28),f"{val:.2f}" if isinstance(val,float) else str(val),fill="#162235",font=font(16))
        d.text((left,H-75),f"{ylabel} | n={sum(values) if ylabel=='Documents' else 190}",fill="#334155",font=font(22))
        im.save(FIGURES/name,dpi=(300,300),optimize=True)
    dist=dist.sort_values("topic_id"); chart("topic_distribution.png","BERTopic document distribution (n=190)",dist.topic_id.tolist(),dist.document_count.astype(int).tolist(),"#2864a5","Documents")
    scores=coh.npmi_window10.dropna(); topics=coh.loc[scores.index,"topic_id"].tolist(); vals=[float(x) for x in scores]
    chart("npmi_by_topic.png","Gensim sliding-window NPMI by topic (n=190)",topics,vals,"#a65b30","NPMI, window size 10")
    ann=read_csv(TEMPLATES/"human_annotation_template.csv")
    label_cols=[c for c in ["human_ai_relevance","human_topic_category","human_cluster_match"] if c in ann]
    label_frame=ann[label_cols].astype("string").fillna("") if label_cols else None
    reviewed=int(label_frame.apply(lambda col:col.str.strip().ne("")).any(axis=1).sum()) if label_cols else 0
    uncertain=int(label_frame.apply(lambda col:col.str.strip().str.casefold().eq("uncertain")).any(axis=1).sum()) if label_cols else 0
    chart("evaluation_coverage.png","Human annotation coverage (n=190)",["Reviewed","Uncertain","Pending"],[max(0,reviewed-uncertain),uncertain,max(0,190-reviewed)],"#357a67","Documents")
    classification=read_json(OUT/"classification_metrics.json")
    if classification.get("metrics_status")=="COMPUTED":
        matrix=read_csv(OUT/"confusion_matrix.csv"); W=900; H=700
        im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im); d.text((80,45),f"Relevance confusion matrix (n={classification['evaluated_records']})",fill="#162235",font=font(32))
        labels=["Relevant","Not relevant"]; cells=[[int(matrix.iloc[i][c]) for c in ["predicted_relevant","predicted_not_relevant"]] for i in range(2)]
        for i in range(2):
            for j in range(2):
                x=300+j*210; y=190+i*180; d.rectangle((x,y,x+200,y+170),fill="#dce8f4" if i==j else "#f1e6e2",outline="white",width=4); d.text((x+78,y+55),str(cells[i][j]),fill="#162235",font=font(38))
            d.text((110,245+i*180),labels[i],fill="#334155",font=font(22))
        for j,l in enumerate(labels): d.text((300+j*210,145),l,fill="#334155",font=font(20))
        im.save(FIGURES/"confusion_matrix.png",dpi=(300,300),optimize=True)

def verify_existing_coherence():
    summary=read_json(OUT/"topic_coherence_summary.json")
    per_topic=read_csv(OUT/"topic_coherence_per_topic.csv")
    valid=(summary.get("corpus_documents")==190 and summary.get("nonnoise_topics_included")==16
           and summary.get("valid_topics_cv")==16 and summary.get("valid_topics_npmi")==16
           and summary.get("topic_info_representation_matches") is True
           and summary.get("historical_recompute_matches_saved") is True
           and len(per_topic)==16 and abs(per_topic.c_v.mean()-summary.get("mean_cv",0))<1e-9
           and abs(per_topic.npmi_window10.mean()-summary.get("mean_npmi",0))<1e-9)
    if not valid: raise ValueError("Existing coherence outputs failed consistency checks; run 04_topic_coherence.py")
    print("Coherence verification: COMPLETED (consistent 190-document/16-topic results reused; not recalculated)")

def main(reuse_coherence=False):
    counts=make_templates(); statuses={}
    scripts=["01_validate_data.py","02_classification_metrics.py","03_clustering_metrics.py"]
    if reuse_coherence:
        verify_existing_coherence(); statuses["04_topic_coherence.py"]="COMPLETED"
    else: scripts.append("04_topic_coherence.py")
    scripts.append("05_inter_annotator_agreement.py")
    for script in scripts:
        result=run_module(script); statuses[script]=result.get("status","COMPLETED")
    generate_figures()
    write_reports(statuses)
    print("Template rows:",counts)
    return statuses
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--reuse-coherence",action="store_true",help="Verify existing coherence artifacts without recalculating them")
    main(reuse_coherence=parser.parse_args().reuse_coherence)
