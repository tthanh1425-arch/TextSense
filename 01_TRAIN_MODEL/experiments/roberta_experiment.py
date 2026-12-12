"""Staged zero-shot evaluation of cardiffnlp/twitter-roberta-base-sentiment-latest on PyTorch CPU."""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import torch
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL_ID = "cardiffnlp/twitter-roberta-base-sentiment-latest"
SEED = 42
ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "outputs"
DATA_DIR = ROOT / "data" / "raw"
EXP_DIR = ROOT / "experiments" / "roberta"
EXP_DIR.mkdir(parents=True, exist_ok=True)


def choose_threshold(scores: np.ndarray, y_true: np.ndarray) -> tuple[float, float]:
    prec, rec, thrs = precision_recall_curve(y_true, scores)
    if len(thrs) == 0:
        return 0.5, float(f1_score(y_true, (scores > 0.5).astype(int), pos_label=1, zero_division=0))
    f1s = 2 * prec[:-1] * rec[:-1] / np.maximum(prec[:-1] + rec[:-1], 1e-12)
    best_i = int(np.argmax(f1s))
    return float(thrs[best_i]), float(f1s[best_i])


def compute_metrics(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> dict:
    preds = (scores > threshold).astype(int)
    cm = confusion_matrix(y_true, preds, labels=[0, 1])
    tn, fp, fn, tp = (int(x) for x in cm.ravel())
    return {
        "n": int(len(y_true)),
        "pos_rate": round(float(y_true.mean()), 4),
        "threshold": float(threshold),
        "precision": float(precision_score(y_true, preds, pos_label=1, zero_division=0)),
        "recall": float(recall_score(y_true, preds, pos_label=1, zero_division=0)),
        "f1": float(f1_score(y_true, preds, pos_label=1, zero_division=0)),
        "pr_auc": float(average_precision_score(y_true, scores)),
        "roc_auc": float(roc_auc_score(y_true, scores)) if len(np.unique(y_true)) == 2 else 0.0,
        "confusion_matrix": [[tn, fp], [fn, tp]],
    }


def load_roberta(num_threads: int | None = None):
    if num_threads is None:
        num_threads = min(16, os.cpu_count() or 8)
    torch.set_num_threads(num_threads)
    t0 = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID)
    model.eval()
    load_sec = time.perf_counter() - t0
    id2label = {int(k): str(v).lower() for k, v in model.config.id2label.items()}
    neg_idx = next((idx for idx, lbl in id2label.items() if "neg" in lbl), None)
    if neg_idx is None:
        raise RuntimeError(f"Cannot identify negative label index from id2label={id2label}")
    return tokenizer, model, neg_idx, id2label, load_sec, num_threads


def infer_scores(
    texts: list[str],
    tokenizer,
    model,
    neg_idx: int,
    batch_size: int = 32,
    max_length: int = 128,
    log_every: int = 2000,
) -> tuple[np.ndarray, dict]:
    proc = psutil.Process(os.getpid())
    psutil.cpu_percent(interval=None)
    t0 = time.perf_counter()
    scores = np.empty(len(texts), dtype=np.float32)
    peak_rss_mb = proc.memory_info().rss / (1024 * 1024)
    cpu_samples = []

    with torch.inference_mode():
        for start in range(0, len(texts), batch_size):
            batch = [str(t) if t is not None else "" for t in texts[start : start + batch_size]]
            enc = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            )
            logits = model(**enc).logits
            probs = torch.softmax(logits, dim=-1)[:, neg_idx].cpu().numpy()
            scores[start : start + len(batch)] = probs

            rss_mb = proc.memory_info().rss / (1024 * 1024)
            if rss_mb > peak_rss_mb:
                peak_rss_mb = rss_mb
            done = min(start + len(batch), len(texts))
            if done % log_every < batch_size or done == len(texts):
                elapsed = time.perf_counter() - t0
                cpu_pct = psutil.cpu_percent(interval=None)
                cpu_samples.append(cpu_pct)
                rate = done / max(elapsed, 1e-6)
                print(
                    f"  [{done:,}/{len(texts):,}] {elapsed:.1f}s | {rate:.2f} samples/s | "
                    f"RSS={rss_mb:.0f} MB | CPU={cpu_pct:.0f}%",
                    flush=True,
                )

    total_sec = time.perf_counter() - t0
    stats = {
        "n": len(texts),
        "batch_size": batch_size,
        "max_length": max_length,
        "total_sec": round(total_sec, 2),
        "samples_per_sec": round(len(texts) / max(total_sec, 1e-6), 3),
        "ms_per_sample": round(total_sec / max(len(texts), 1) * 1000.0, 2),
        "peak_rss_mb": round(peak_rss_mb, 1),
        "mean_cpu_pct": round(float(np.mean(cpu_samples)) if cpu_samples else 0.0, 1),
    }
    return scores, stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["pilot", "full"], required=True)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    val_df = pd.read_csv(OUTPUT_DIR / "splits" / "binary" / "validation.csv")
    tokenizer, model, neg_idx, id2label, load_sec, num_threads = load_roberta()
    print(f"Loaded {MODEL_ID} in {load_sec:.2f}s | id2label={id2label} | neg_idx={neg_idx} | threads={num_threads}")

    if args.stage == "pilot":
        pilot_df = val_df.sample(n=1000, random_state=SEED).reset_index(drop=True)
        scores, stats = infer_scores(
            pilot_df["text"].tolist(),
            tokenizer,
            model,
            neg_idx,
            batch_size=args.batch_size,
            log_every=250,
        )
        y_p = pilot_df["label"].to_numpy(dtype=int)
        thr_p, _ = choose_threshold(scores, y_p)
        m_p_05 = compute_metrics(y_p, scores, 0.5)
        m_p_opt = compute_metrics(y_p, scores, thr_p)
        proj_val_min = (len(val_df) / stats["samples_per_sec"]) / 60.0
        proj_test_min = (29370 / stats["samples_per_sec"]) / 60.0
        payload = {
            "model_id": MODEL_ID,
            "load_sec": round(load_sec, 2),
            "threads": num_threads,
            "pilot_stats": stats,
            "pilot_metrics_thr_0.5": m_p_05,
            "pilot_metrics_val_opt": m_p_opt,
            "projected_full_val_min": round(proj_val_min, 2),
            "projected_full_test_min": round(proj_test_min, 2),
        }
        (EXP_DIR / "pilot_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(json.dumps(payload, indent=2))
        return

    # Stage 2: Full Validation (29,356)
    val_cache = EXP_DIR / "val_scores.npy"
    if val_cache.is_file():
        val_scores = np.load(val_cache)
        val_stats = json.loads((EXP_DIR / "val_stats.json").read_text(encoding="utf-8"))
        print(f"Loaded cached Validation scores: {len(val_scores):,}")
    else:
        print("Stage 2: Running full Validation (29,356 samples)...")
        val_scores, val_stats = infer_scores(
            val_df["text"].tolist(), tokenizer, model, neg_idx, batch_size=args.batch_size, log_every=3000
        )
        np.save(val_cache, val_scores)
        (EXP_DIR / "val_stats.json").write_text(json.dumps(val_stats, indent=2), encoding="utf-8")

    y_val = val_df["label"].to_numpy(dtype=int)
    best_thr, _ = choose_threshold(val_scores, y_val)
    val_metrics_opt = compute_metrics(y_val, val_scores, best_thr)
    val_metrics_05 = compute_metrics(y_val, val_scores, 0.5)

    # Stage 3: Out-of-domain (Sentiment140 359 + Real-world 123 agreed)
    s140 = pd.read_csv(DATA_DIR / "sentiment140_test.csv", encoding="latin-1", low_memory=False).dropna(subset=["sentence", "sentiment"])
    s140_texts = s140["sentence"].astype(str).tolist()
    s140_y = s140["sentiment"].map({0: 1, 1: 0}).to_numpy(dtype=int)
    print("Stage 3a: Running sentiment140_test (359 samples)...")
    s140_scores, s140_stats = infer_scores(s140_texts, tokenizer, model, neg_idx, batch_size=args.batch_size, log_every=359)
    np.save(EXP_DIR / "s140_test_scores.npy", s140_scores)

    rw = pd.read_csv(DATA_DIR / "real_world_eval_tweets.csv", low_memory=False)
    rw_ag = rw.loc[rw["annotator_1"] == rw["annotator_2"]].reset_index(drop=True)
    print(f"Stage 3b: Running real_world_eval agreed ({len(rw_ag)} samples)...")
    rw_scores, rw_stats = infer_scores(rw_ag["text"].astype(str).tolist(), tokenizer, model, neg_idx, batch_size=args.batch_size, log_every=200)
    np.save(EXP_DIR / "real_world_123_scores.npy", rw_scores)

    # Stage 4: Full Test (29,370) with locked Validation threshold
    test_df = pd.read_csv(OUTPUT_DIR / "splits" / "binary" / "test.csv")
    test_cache = EXP_DIR / "test_scores.npy"
    if test_cache.is_file():
        test_scores = np.load(test_cache)
        test_stats = json.loads((EXP_DIR / "test_stats.json").read_text(encoding="utf-8"))
        print(f"Loaded cached Test scores: {len(test_scores):,}")
    else:
        print("Stage 4: Running full Test (29,370 samples)...")
        test_scores, test_stats = infer_scores(
            test_df["text"].tolist(), tokenizer, model, neg_idx, batch_size=args.batch_size, log_every=3000
        )
        np.save(test_cache, test_scores)
        (EXP_DIR / "test_stats.json").write_text(json.dumps(test_stats, indent=2), encoding="utf-8")

    y_test = test_df["label"].to_numpy(dtype=int)
    full_payload = {
        "model_id": MODEL_ID,
        "note": "Zero-shot pretrained only (not fine-tuned). Test split was previously viewed in earlier project experiments.",
        "validation_stats": val_stats,
        "validation_metrics_thr_0.5": val_metrics_05,
        "validation_metrics_opt": val_metrics_opt,
        "sentiment140_test_opt_thr": compute_metrics(s140_y, s140_scores, best_thr),
        "sentiment140_test_thr_0.5": compute_metrics(s140_y, s140_scores, 0.5),
        "real_world_123_opt_thr": compute_metrics(rw_ag["annotator_1"].to_numpy(dtype=int), rw_scores, best_thr),
        "real_world_123_thr_0.5": compute_metrics(rw_ag["annotator_1"].to_numpy(dtype=int), rw_scores, 0.5),
        "test_stats": test_stats,
        "test_metrics_locked_val_thr": compute_metrics(y_test, test_scores, best_thr),
    }
    (EXP_DIR / "full_results.json").write_text(json.dumps(full_payload, indent=2), encoding="utf-8")
    print("FULL_EXPERIMENT_DONE")


if __name__ == "__main__":
    main()
