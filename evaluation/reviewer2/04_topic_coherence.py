"""Compute canonical Gensim C_v and sliding-window NPMI from original inputs."""
import ast
import itertools
import re
from common import *

def main():
    import numpy as np
    import pandas as pd
    from sklearn.feature_extraction.text import CountVectorizer
    from gensim.corpora import Dictionary
    from gensim.models import CoherenceModel

    corpus=read_csv(BASE/"corpus.csv")
    assignments=read_csv(RESULTS/"topic_assignments.csv")
    topic_info=read_csv(RESULTS/"topic_info.csv")
    terms_map=read_json(RESULTS/"topic_terms.json")
    if len(corpus)!=190: raise ValueError(f"Expected original 190-document corpus, found {len(corpus)}")
    if corpus.document_id.astype(str).duplicated().any(): raise ValueError("Corpus document IDs are not unique")
    if set(corpus.document_id.astype(str))!=set(assignments.document_id.astype(str)):
        raise ValueError("Original corpus and topic assignment document IDs differ")
    if "normalized_text" not in corpus: raise ValueError("Original normalized_text column is missing")
    model_topics={int(k):[str(w).strip().lower() for w in v] for k,v in terms_map.items()}
    nonnoise=sorted(t for t in model_topics if t!=-1)
    saved_ids={int(t) for t in topic_info.Topic if int(t)!=-1}
    if len(nonnoise)!=16 or set(nonnoise)!=saved_ids:
        raise ValueError(f"Expected 16 saved non-noise topic representations; found {len(nonnoise)}, topic_info IDs match={set(nonnoise)==saved_ids}")
    if any(not model_topics[t] for t in nonnoise): raise ValueError("A non-noise topic has no saved top words")
    # Verify saved BERTopic top words against topic_info Representation; never regenerate terms.
    representation_match={}
    for row in topic_info.itertuples(index=False):
        tid=int(row.Topic)
        if tid==-1: continue
        repr_data=ast.literal_eval(row.Representation)
        repr_terms=[str(item[0] if isinstance(item,(tuple,list)) else item).lower().strip() for item in repr_data]
        representation_match[tid]=(repr_terms[:len(model_topics[tid])]==model_topics[tid])
    # Original 190-document normalized corpus; lowercase + Unicode alphanumeric tokenization.
    # Add each saved multiword top term as its own token only when it occurs on word boundaries.
    texts_raw=corpus.normalized_text.fillna("").astype(str).tolist()
    topic_terms=[model_topics[t] for t in nonnoise]
    all_terms=sorted({w for words in topic_terms for w in words},key=len,reverse=True)
    token_docs=[]; matched_terms={t:[] for t in nonnoise}
    for text in texts_raw:
        low=text.lower()
        tokens=re.findall(r"(?u)\b\w\w+\b",low)
        for term in all_terms:
            if len(term.split())>1 and re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)",low):
                tokens.append(term)
        token_docs.append(tokens)
    dictionary=Dictionary(token_docs)
    usable_topics=[]; skipped_by_topic={}
    for tid in nonnoise:
        usable=[term for term in model_topics[tid] if term in dictionary.token2id]
        matched_terms[tid]=usable; skipped_by_topic[tid]=len(model_topics[tid])-len(usable)
        if len(usable)>=2: usable_topics.append((tid,usable))
    if len(usable_topics)!=16:
        raise ValueError(f"Only {len(usable_topics)}/16 topics have >=2 original saved words in the corpus dictionary")
    topic_ids=[t for t,_ in usable_topics]; topic_words=[w for _,w in usable_topics]
    cv_model=CoherenceModel(topics=topic_words,texts=token_docs,dictionary=dictionary,coherence="c_v",window_size=110,processes=1)
    npmi_model=CoherenceModel(topics=topic_words,texts=token_docs,dictionary=dictionary,coherence="c_npmi",window_size=10,processes=1)
    cv_scores=[float(x) for x in cv_model.get_coherence_per_topic()]
    npmi_scores=[float(x) for x in npmi_model.get_coherence_per_topic()]

    # Independently reproduce the legacy document-level diagnostic using its exact source settings.
    vectorizer=CountVectorizer(stop_words="english",ngram_range=(1,3),binary=True,min_df=1)
    X=vectorizer.fit_transform(texts_raw); vocab=set(vectorizer.get_feature_names_out()); word_to_index=vectorizer.vocabulary_
    dfs=np.asarray(X.sum(axis=0)).ravel(); n_docs=X.shape[0]
    historical=[]
    for tid in nonnoise:
        words=[w for w in model_topics[tid] if w in vocab]; pair=[]; zero=0
        for w1,w2 in itertools.combinations(words,2):
            i,j=word_to_index[w1],word_to_index[w2]
            co=int(X[:,i].multiply(X[:,j]).sum())
            if co==0: pair.append(-1.0); zero+=1; continue
            p_i=dfs[i]/n_docs; p_j=dfs[j]/n_docs; p_ij=co/n_docs
            pmi=np.log(p_ij/(p_i*p_j)); pair.append(float(pmi/(-np.log(p_ij))))
        historical.append({"matched":len(words),"skipped":len(model_topics[tid])-len(words),"pairs":len(pair),"zero_pairs":zero,"score":float(np.mean(pair)) if pair else None})

    hist_file=read_csv(RESULTS/"coherence_by_topic.csv").set_index("topic_id")
    legacy_diff={}
    result_rows=[]
    for i,tid in enumerate(topic_ids):
        h=historical[i]; old=float(hist_file.loc[tid,"document_npmi"])
        new_legacy=round(h["score"],4) if h["score"] is not None else None
        legacy_diff[tid]=None if new_legacy is None else round(new_legacy-old,4)
        result_rows.append({"topic_id":tid,"document_count":int((assignments.topic_id==tid).sum()),"top_word_count":len(model_topics[tid]),"words_in_gensim_dictionary":len(matched_terms[tid]),"words_skipped_for_gensim":skipped_by_topic[tid],"c_v":cv_scores[i],"npmi_window10":npmi_scores[i],"historical_document_npmi_recomputed":new_legacy,"historical_document_npmi_saved":old,"historical_recompute_matches_saved":new_legacy==old,"historical_zero_cooccurrence_pairs":h["zero_pairs"],"saved_topic_info_representation_matches_topic_terms":representation_match.get(tid,False)})
    result_df=pd.DataFrame(result_rows)
    write_csv(OUT/"topic_coherence_per_topic.csv",result_df)
    cv_mean=float(np.mean(cv_scores)); npmi_mean=float(np.mean(npmi_scores))
    saved_hist=read_json(RESULTS/"coherence_results.json")["summary"]["mean_topic_npmi"]
    recomputed_hist=round(float(np.mean([x["score"] for x in historical])),4)
    noise_count=int(assignments.topic_id.eq(-1).sum())
    assigned_count=int(assignments.topic_id.isin(topic_ids).sum())
    summary={"status":"COMPLETED","corpus_path":"backend/evaluation_data/corpus.csv","corpus_documents":n_docs,"assignment_documents":len(assignments),"assigned_nonnoise_documents":assigned_count,"noise_documents":noise_count,"assignment_id_match":True,"representations_path":"backend/evaluation_data/bertopic_results/topic_terms.json","topic_info_representation_matches":all(representation_match.values()),"nonnoise_topics_included":len(topic_ids),"noise_topic_excluded":True,"topic_word_source":"Original BERTopic topic_terms.json, cross-checked against topic_info.csv Representation; top words were not regenerated.","text_column":"normalized_text","preprocessing":"Lowercase; regex Unicode word tokenization (\\w\\w+); retain original top-word phrases as phrase tokens when exact word-boundary occurrence is present. No new stopword removal for Gensim coherence.","dictionary":"Gensim Dictionary built from tokenized original normalized_text documents; original saved topic terms not present in dictionary are counted as skipped per topic.","saved_top_words_per_topic":10,"original_top_words_total":sum(len(model_topics[t]) for t in topic_ids),"terms_in_gensim_dictionary_total":sum(len(matched_terms[t]) for t in topic_ids),"terms_not_in_dictionary_total":sum(skipped_by_topic[t] for t in topic_ids),"gensim_version":__import__("gensim").__version__,"cv_method":"Gensim CoherenceModel coherence=c_v, window_size=110, processes=1.","npmi_method":"Gensim CoherenceModel coherence=c_npmi, sliding window_size=10, processes=1.","aggregation":"Unweighted arithmetic mean across valid non-noise topics.","valid_topics_cv":len(cv_scores),"mean_cv":cv_mean,"valid_topics_npmi":len(npmi_scores),"mean_npmi":npmi_mean,"historical_method":"Recomputed from original backend/evaluate_topic_coherence.py settings: CountVectorizer stop_words=english, ngram_range=(1,3), binary=True, min_df=1; document-level keyword co-occurrence.","historical_mean_saved":saved_hist,"historical_mean_recomputed":recomputed_hist,"historical_recompute_matches_saved":recomputed_hist==saved_hist,"historical_vs_sliding_window_npmi_difference":round(npmi_mean-recomputed_hist,4),"interpretation":"Historical score uses document-level co-occurrence and -1 for zero co-occurrence; new Gensim c_npmi uses a 10-token sliding window. They are different estimators and are not expected to match."}
    write_json(OUT/"topic_coherence_summary.json",summary)
    topic_table=markdown_table(["Topic","Documents","C_v","NPMI (window=10)"],[(r.topic_id,r.document_count,f"{r.c_v:.6f}",f"{r.npmi_window10:.6f}") for r in result_df.itertuples()])
    report=f'''# Topic coherence

**Status: COMPLETED.** The computation used the original {n_docs}-document corpus and the original {len(topic_ids)} non-noise BERTopic representations. The topic terms were read from `topic_terms.json` and checked against `topic_info.csv`; no terms were invented or regenerated. Noise topic -1 was excluded from topic-word coherence, as it has no topic representation.

| Measure | Valid topics | Mean |
|---|---:|---:|
| Gensim C_v (window=110) | {len(cv_scores)} | {cv_mean:.6f} |
| Gensim NPMI (sliding window=10) | {len(npmi_scores)} | {npmi_mean:.6f} |

The Gensim corpus is the original `normalized_text`, lowercased and tokenized with the Unicode `\\w\\w+` pattern. Original multiword top terms are inserted as phrase tokens only when an exact word-boundary occurrence exists. A Gensim `Dictionary` is built from these tokenized documents. Terms absent from the dictionary are counted per topic and omitted from that topic's coherence term set; all 16 topics retained at least two terms. C_v uses Gensim's C_v estimator with an explicit 110-token window. NPMI uses `c_npmi` with a 10-token sliding window. Topic means are an unweighted arithmetic mean.

## Historical comparison

The historical document-level NPMI mean was {saved_hist:.4f}; independently rerunning its original CountVectorizer algorithm on this corpus and the original topic terms yields {recomputed_hist:.4f} (match={recomputed_hist==saved_hist}). The Gensim sliding-window NPMI mean is {npmi_mean:.4f}, a difference of {npmi_mean-recomputed_hist:+.4f}. The values differ because the historical method measures document-level co-occurrence and assigns -1 to zero-co-occurrence pairs, whereas Gensim NPMI uses sliding-window co-occurrence. They are not interchangeable and were not forced to match.

Per-topic values, word coverage, representation checks, and historical recomputation are in `topic_coherence_per_topic.csv`.

{topic_table}
'''
    write_text(OUT/"topic_coherence_report.md",report)
    print(f"Coherence COMPLETED: docs={n_docs}, topics={len(topic_ids)}, mean C_v={cv_mean:.6f}, mean sliding-window NPMI={npmi_mean:.6f}")
    print(f"Historical document NPMI: saved={saved_hist:.4f}, recomputed={recomputed_hist:.4f}, matches={recomputed_hist==saved_hist}")
    return summary

if __name__=="__main__": main()
