"""Scoring and ranking metrics. Relevance labels never enter scoring functions."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def lexical_scores(jobs,resumes):
 v=TfidfVectorizer(lowercase=True,ngram_range=(1,1))
 r=v.fit_transform(resumes)
 return cosine_similarity(v.transform(jobs),r)

def masked_mean(hidden,mask):
 m=np.asarray(mask,dtype=np.float32)[...,None]
 pooled=(hidden*m).sum(axis=1)/np.maximum(m.sum(axis=1),1e-9)
 return pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-12)

def embeddings(texts,model_dir):
 from tokenizers import Tokenizer
 import onnxruntime as ort
 tokenizer=Tokenizer.from_file(str(model_dir/'tokenizer.json'))
 tokenizer.enable_truncation(max_length=256)
 tokenizer.enable_padding(pad_id=0,pad_token='[PAD]')
 encoded=tokenizer.encode_batch(texts)
 inputs={'input_ids':np.array([e.ids for e in encoded],dtype=np.int64),'attention_mask':np.array([e.attention_mask for e in encoded],dtype=np.int64),'token_type_ids':np.array([e.type_ids for e in encoded],dtype=np.int64)}
 opts=ort.SessionOptions(); opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 session=ort.InferenceSession(str(model_dir/'model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
 hidden=session.run(None,{i.name:inputs[i.name] for i in session.get_inputs()})[0]
 return masked_mean(hidden,inputs['attention_mask']),sum(len(e.ids)>=256 for e in encoded)

def hybrid_scores(lexical,semantic,weight=.5):
 if not 0<=weight<=1: raise ValueError('weight must lie in [0,1]')
 return weight*lexical+(1-weight)*semantic

def ranking(scores,ids):
 return sorted(range(len(ids)),key=lambda i:(-float(scores[i]),ids[i]))

def precision_at_k(grades,k=3):
 if k<1 or len(grades)<k: raise ValueError('k must be positive and <= candidate count')
 return float(np.count_nonzero(np.asarray(grades[:k])>=1)/k)

def ndcg_at_k(grades,k=3):
 if k<1 or len(grades)<k: raise ValueError('k must be positive and <= candidate count')
 def dcg(g): return float(np.sum((2.**np.asarray(g[:k])-1)/np.log2(np.arange(2,k+2))))
 ideal=dcg(sorted(grades,reverse=True))
 return dcg(grades)/ideal if ideal else 0.


import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/step_3_expanded"
OUT = ROOT / "results/step_3_expanded"

def load_inputs():
    manifest = json.loads((DATA / "manifest.json").read_text())
    for name, spec in manifest["files"].items():
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != spec["sha256"]:
            raise ValueError("Fingerprint mismatch: " + name)
    def read(name):
        with (DATA / name).open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    jobs, resumes, labels = map(read, ("jobs.csv", "resumes.csv", "relevance_labels.csv"))
    ji = [r["job_id"] for r in jobs]
    ri = [r["resume_id"] for r in resumes]
    grades = {(r["job_id"], r["resume_id"]): int(r["relevance"]) for r in labels}
    if len(ji) != 3 or len(set(ji)) != 3 or len(ri) != 18 or len(set(ri)) != 18:
        raise ValueError("Unexpected input counts")
    if len(labels) != 54 or set(grades) != {(j,r) for j in ji for r in ri} or any(g not in (0,1,2) for g in grades.values()):
        raise ValueError("Invalid relevance grid")
    return jobs, resumes, grades

def run(model_dir):
    jobs, resumes, grades = load_inputs()
    jt, rt = [r["text"] for r in jobs], [r["text"] for r in resumes]
    ids = [r["resume_id"] for r in resumes]
    lexical = lexical_scores(jt, rt)
    vectors, truncated = embeddings(jt + rt, model_dir)
    semantic = vectors[:len(jt)] @ vectors[len(jt):].T
    scores = {"lexical": lexical, "semantic": semantic, "hybrid": hybrid_scores(lexical, semantic)}
    rows, metrics = [], []
    for method, matrix in scores.items():
        if matrix.shape != (3,18) or not np.isfinite(matrix).all():
            raise ValueError("Invalid score matrix")
        for j, job in enumerate(jobs):
            jid = job["job_id"]
            order = ranking(matrix[j], ids)
            gs = [grades[jid,ids[i]] for i in order]
            for rank, i in enumerate(order, 1):
                rows.append(dict(method=method, job_id=jid, resume_id=ids[i], rank=rank, score=float(matrix[j,i]), relevance=grades[jid,ids[i]]))
            for k in (1,3,5):
                metrics.append(dict(method=method, job_id=jid, k=k, precision=precision_at_k(gs,k), ndcg=ndcg_at_k(gs,k), irrelevant=sum(g==0 for g in gs[:k])))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, records in (("rankings.csv",rows),("metrics.csv",metrics)):
        with (OUT / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]))
            w.writeheader()
            w.writerows(records)
    print("Saved rankings and metrics; sequences at length limit:", truncated)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Score expanded benchmark using the original verified MiniLM cache.")
    parser.add_argument("--model-dir", type=Path, required=True, help="Model directory verified by the Week 2 notebook")
    args = parser.parse_args()
    run(args.model_dir)
