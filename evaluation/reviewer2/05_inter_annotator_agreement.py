from common import *

def main():
    result={"status":"PENDING HUMAN INPUT","independent_reviewers_identified":0,"single_reviewer_documents_present":3,"agreement_percent":None,"cohens_kappa":None,"fleiss_kappa":None,"reason":"Three human-reviewed noise records are present, but no reviewer IDs or second independent labels exist. independent_validation_results is automated and all review_status values are pending.","required_action":"A second reviewer should independently annotate at least 30 shared documents using the supplied template."}
    first_path=TEMPLATES/"human_annotation_template.csv"; second_path=TEMPLATES/"second_reviewer_template.csv"
    if first_path.exists() and second_path.exists():
        import pandas as pd
        a=read_csv(first_path); b=read_csv(second_path)
        reviewers=set()
        for frame in (a,b):
            if "reviewer_id" in frame:
                reviewers.update(frame.reviewer_id.fillna("").astype(str).str.strip().loc[lambda x:x.ne("")].unique())
        shared=a.merge(b,on="document_id",suffixes=("_r1","_r2"),validate="one_to_one")
        dim_result={}
        if len(reviewers)>=2:
            for dim in ["human_ai_relevance","human_topic_category","human_cluster_match"]:
                x=shared[dim+"_r1"].fillna("").astype(str).str.strip(); y=shared[dim+"_r2"].fillna("").astype(str).str.strip()
                valid=x.ne("")&y.ne("")&~x.str.casefold().eq("uncertain")&~y.str.casefold().eq("uncertain")
                x=x[valid].str.casefold(); y=y[valid].str.casefold(); n=len(x)
                if n:
                    agreement=float(x.eq(y).mean()); labels=set(x)|set(y)
                    p1=x.value_counts(normalize=True); p2=y.value_counts(normalize=True)
                    pe=sum(p1.get(l,0)*p2.get(l,0) for l in labels)
                    kappa=(agreement-pe)/(1-pe) if pe<1 else (1.0 if agreement==1 else 0.0)
                    dim_result[dim]={"paired_documents":n,"uncertain_or_missing_excluded":int(len(shared)-n),"raw_agreement":agreement,"cohens_kappa":float(kappa)}
            if dim_result:
                vals=[v["raw_agreement"] for v in dim_result.values()]
                result.update({"status":"COMPLETED","independent_reviewers_identified":len(reviewers),"agreement_percent":float(sum(vals)/len(vals)*100),"cohens_kappa":None,"fleiss_kappa":None,"by_dimension":dim_result,"reason":"Agreement calculated only for paired labels with two distinct recorded reviewer IDs."})
    write_json(OUT/"inter_annotator_agreement.json",result)
    if result["status"]!="COMPLETED":
        write_text(OUT/"inter_annotator_agreement_report.md","# Inter-annotator agreement\n\n**Status: PENDING HUMAN INPUT.** Three human-reviewed noise records are present, but there is no reviewer ID and no second independent label for any record. Agreement and kappa statistics are not calculated. Complete `templates/second_reviewer_template.csv` independently for at least 30 documents already annotated by Reviewer 1, using the same category definitions, then rerun. Enter distinct reviewer IDs. Model suggestions and duplicated annotations are not independent review.\n")
    else:
        write_text(OUT/"inter_annotator_agreement_report.md",f"# Inter-annotator agreement\n\n**Status: COMPLETED.** Distinct reviewers: {result['independent_reviewers_identified']}. Mean raw agreement across dimensions with paired valid labels: {result['agreement_percent']:.2f}%. Per-dimension Cohen's kappa and coverage are listed in `inter_annotator_agreement.json`.\n")
    return result
if __name__=="__main__": main()
