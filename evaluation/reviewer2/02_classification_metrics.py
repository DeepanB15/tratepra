from common import *

def main():
    result={"status":"NOT APPLICABLE","metrics_status":"NOT AVAILABLE","reason":"No genuine AI-trend relevance prediction output exists. BERTopic IDs and deterministic phrase-rule classifications are not relevance predictions. The three values in human_relevant are documented in their workbook as cluster-match judgments (with no for noise), not AI relevance labels.","evaluated_records":0,"uncertain_labels_excluded":0,"missing_predictions":190,"missing_ai_relevance_labels":190,"positive_count":0,"negative_count":0,"accuracy":None,"precision":None,"recall":None,"f1":None,"specificity":None,"balanced_accuracy":None,"macro_f1":None,"weighted_f1":None,"per_class":[],"method":"No classification metric computed; no prediction/ground-truth pair available."}
    pred_path=INPUTS/"relevance_predictions.csv"
    template= TEMPLATES/"human_annotation_template.csv"
    if pred_path.exists() and template.exists():
        import pandas as pd
        human=read_csv(template); pred=read_csv(pred_path)
        if {"document_id","predicted_relevance"}.issubset(pred.columns):
            joined=human[["document_id","human_ai_relevance"]].merge(pred[["document_id","predicted_relevance"]],on="document_id",how="left",validate="one_to_one")
            canon={"relevant":"Relevant","not relevant":"Not relevant","not_relevant":"Not relevant","uncertain":"Uncertain"}
            labels=joined.human_ai_relevance.fillna("").astype(str).str.strip().str.lower().map(canon)
            guesses=joined.predicted_relevance.fillna("").astype(str).str.strip().str.lower().map(canon)
            uncertain=int(labels.eq("Uncertain").sum()); missing=int(guesses.isna().sum())
            keep=labels.isin(["Relevant","Not relevant"]) & guesses.isin(["Relevant","Not relevant"])
            if keep.any():
                from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix,balanced_accuracy_score
                y=labels[keep]; yhat=guesses[keep]; classes=["Relevant","Not relevant"]
                pr,re,fs,sup=precision_recall_fscore_support(y,yhat,labels=classes,zero_division=0)
                cm=confusion_matrix(y,yhat,labels=classes)
                result={"status":"COMPLETED","metrics_status":"COMPUTED","evaluated_records":int(keep.sum()),"uncertain_labels_excluded":uncertain,"missing_predictions":missing,"positive_count":int(y.eq("Relevant").sum()),"negative_count":int(y.eq("Not relevant").sum()),"accuracy":float(accuracy_score(y,yhat)),"precision":float(pr[0]),"recall":float(re[0]),"f1":float(fs[0]),"specificity":float(re[1]),"balanced_accuracy":float(balanced_accuracy_score(y,yhat)),"macro_f1":float(precision_recall_fscore_support(y,yhat,average="macro",zero_division=0)[2]),"weighted_f1":float(precision_recall_fscore_support(y,yhat,average="weighted",zero_division=0)[2]),"per_class":[{"class":cl,"precision":float(pr[i]),"recall":float(re[i]),"f1":float(fs[i]),"support":int(sup[i])} for i,cl in enumerate(classes)],"method":"Paired relevance_predictions.csv vs human_annotation_template.csv; uncertain labels and missing prediction pairs excluded."}
                write_csv(OUT/"confusion_matrix.csv",[{"actual_label":classes[i],"predicted_relevant":int(cm[i,0]),"predicted_not_relevant":int(cm[i,1])} for i in range(2)])
                write_text(OUT/"classification_evaluation_report.md","# Classification evaluation\n\nStatus: **COMPLETED**. See `classification_metrics.json` and `confusion_matrix.csv`.\n")
            else: result.update({"uncertain_labels_excluded":uncertain,"missing_predictions":missing,"reason":"Prediction input exists, but there are no complete Certain human-label/prediction pairs."})
    write_json(OUT/"classification_metrics.json",result)
    metric_rows=[{"metric":k,"value":v,"class":"","support":""} for k,v in result.items() if not isinstance(v,(dict,list))]
    for item in result.get("per_class",[]):
        metric_rows.extend([{"metric":k,"value":item[k],"class":item["class"],"support":item["support"]} for k in ["precision","recall","f1"]])
    write_csv(OUT/"classification_metrics.csv",metric_rows,["metric","value","class","support"])
    if result.get("metrics_status")!="COMPUTED":
        write_csv(OUT/"confusion_matrix.csv",[{"actual_label":cl,"predicted_relevant":None,"predicted_not_relevant":None} for cl in ["Relevant","Not relevant"]])
    write_text(OUT/"classification_evaluation_report.md","# Classification evaluation\n\n**Status: NOT AVAILABLE.** The saved BERTopic assignments are clusters, not relevance decisions. The independent-validation file is a phrase-rule diagnostic with all rows marked pending human review. Human relevance labels in the available annotation workbook are blank. Therefore no accuracy, precision, recall, F1, specificity, balanced accuracy, class support, or confusion matrix can be validly calculated. All 190 documents lack a paired genuine relevance prediction and ground-truth label.\n")
    return result
if __name__=="__main__": main()
