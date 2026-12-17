from common import *
from collections import Counter

def main():
    result={"status":"PENDING HUMAN INPUT","metrics_status":"PENDING","reason":"The human-reviewed workbook contains three topic labels, all for noise assignments, but they are free-text labels rather than a standardized reusable taxonomy. Its human_relevant column is cluster-match judgment (per workbook instructions), not AI relevance. The automated phrase-rule subject file is not human ground truth.","matched_documents_with_any_human_topic_text":3,"matched_documents_with_standardized_human_topic_category":0,"uncertain_labels_excluded":0,"noise_topic_documents_available":37,"ari":None,"nmi":None,"homogeneity":None,"completeness":None,"v_measure":None,"cluster_to_human_mapping":"Not calculated; no validated standardized human labels.","required_action":"Complete standardized human_topic_category labels, independently of BERTopic outputs, then rerun."}
    template=TEMPLATES/"human_annotation_template.csv"
    if template.exists():
        import pandas as pd
        human=read_csv(template)
        assignments=read_csv(RESULTS/"topic_assignments.csv")[["document_id","topic_id"]]
        merged=human[["document_id","human_topic_category"]].merge(assignments,on="document_id",validate="one_to_one")
        taxonomy={"AI models, capabilities, and agents","AI applications by domain (health, education, finance, security, science, public services, etc.)","AI infrastructure and hardware","AI business adoption and labor","AI governance, policy, and regulation","AI ethics, safety, and societal impact","AI research and methods","Other","Uncertain"}
        categories=merged.human_topic_category.fillna("").astype(str).str.strip()
        uncertain=int(categories.eq("Uncertain").sum())
        valid=categories.isin(taxonomy-{"Uncertain"}) & merged.topic_id.notna()
        result["matched_documents_with_any_human_topic_text"]=int(categories.ne("").sum())
        result["matched_documents_with_standardized_human_topic_category"]=int(valid.sum())
        result["uncertain_labels_excluded"]=uncertain
        if valid.any():
            try:
                from sklearn.metrics import adjusted_rand_score,normalized_mutual_info_score,homogeneity_completeness_v_measure
                y=categories[valid].tolist(); clusters=merged.loc[valid,"topic_id"].astype(int).tolist()
                h,c,v=homogeneity_completeness_v_measure(y,clusters)
                result.update({"status":"COMPLETED","metrics_status":"COMPUTED","reason":"Direct partition metrics on independently assigned standardized categories; noise topic -1 retained as a cluster.","matched_documents":len(y),"ari":float(adjusted_rand_score(y,clusters)),"nmi":float(normalized_mutual_info_score(y,clusters)),"homogeneity":float(h),"completeness":float(c),"v_measure":float(v)})
                mapping_rows=[]
                counts=Counter(y)
                if len(y)>=10 and min(counts.values())>=2:
                    try:
                        from sklearn.model_selection import train_test_split
                        from sklearn.metrics import accuracy_score
                        idx=list(range(len(y))); tr,te=train_test_split(idx,test_size=.25,random_state=42,stratify=y)
                        grouped={}
                        for i in tr: grouped.setdefault(clusters[i],Counter())[y[i]]+=1
                        mapping={cl:ct.most_common(1)[0][0] for cl,ct in grouped.items()}
                        mapped=[mapping.get(cl,"UNMAPPED") for cl in [clusters[i] for i in te]]
                        acc=accuracy_score([y[i] for i in te],mapped)
                        mapping_rows=[{"model_topic_id":cl,"human_topic_category":lab,"reference_count":ct[lab],"mapping_status":"reference majority"} for cl,ct in sorted(grouped.items()) for lab in [mapping[cl]]]
                        result["cluster_to_human_mapping"]={"method":"70/30 stratified split, majority mapping fit on reference only; random_state=42","reference_records":len(tr),"held_out_records":len(te),"held_out_accuracy":float(acc)}
                    except ValueError:
                        result["cluster_to_human_mapping"]="Not calculated; stratified split was unsupported by the available class counts."
                else:
                    result["cluster_to_human_mapping"]="Not calculated; at least 10 labels and at least two examples per category are required for the documented holdout."
                write_csv(OUT/"cluster_human_mapping.csv",mapping_rows,["model_topic_id","human_topic_category","reference_count","mapping_status"])
            except ImportError:
                result.update({"status":"BLOCKED — MISSING DATA","reason":"Standardized labels exist, but scikit-learn is unavailable to calculate the requested clustering metrics."})
    write_json(OUT/"clustering_metrics.json",result)
    write_csv(OUT/"clustering_metrics.csv",[{"metric":k,"value":v} for k,v in result.items() if not isinstance(v,(dict,list))])
    write_csv(OUT/"cluster_human_mapping.csv",[],["model_topic_id","human_topic_category","reference_count","mapping_status"])
    if result["status"]!="COMPLETED":
        write_text(OUT/"clustering_evaluation_report.md","# Clustering evaluation\n\n**Status: PENDING HUMAN INPUT.** The human-reviewed workbook has three topic descriptions, all attached to noise assignments, but they are free-text and not a standardized reusable taxonomy. Its `human_relevant` field measures whether a model cluster match exists, not AI relevance. Therefore ARI, NMI, homogeneity, completeness, V-measure, and a cluster-to-class mapping are not calculated. The 190-record phrase-rule diagnostic is automated, not a human label set. Noise topic -1 will be retained as one model partition cluster once comparable human categories exist; uncertain human categories will be counted and excluded.\n")
    else:
        write_text(OUT/"clustering_evaluation_report.md",f"# Clustering evaluation\n\n**Status: COMPLETED.** Matched documents: {result['matched_documents']}; uncertain categories excluded: {result['uncertain_labels_excluded']}. ARI={result['ari']:.4f}, NMI={result['nmi']:.4f}, homogeneity={result['homogeneity']:.4f}, completeness={result['completeness']:.4f}, V-measure={result['v_measure']:.4f}. Noise topic -1 is included as a partition cluster. Mapping details are in `clustering_metrics.json` and `cluster_human_mapping.csv`.\n")
    return result
if __name__=="__main__": main()
