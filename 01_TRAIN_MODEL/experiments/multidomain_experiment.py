"""Standalone Multidomain Experiment Script (restored from original notebook history)."""
from __future__ import annotations

import json
import platform
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.naive_bayes import ComplementNB, MultinomialNB
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs"
sys.path.insert(0, str(ROOT))
from preprocessing import PREPROCESSING_VERSION as PREPROCESSING_VERSION_V4, normalize_text as normalize_text_v4  # noqa: E402

BINARY_NAMES = {0: "Không tiêu cực", 1: "Tiêu cực"}
BEST_TFIDF_CFG = "word_plus_char_wb_40k"


# --- Section 2 ---
s140_train_path = DATA / 'sentiment140_train.csv'
assert s140_train_path.is_file(), 'Thiếu tệp sentiment140_train.csv trong thư mục dữ liệu.'

s140_raw_full = pd.read_csv(s140_train_path, encoding='latin-1', low_memory=False)
s140_survey = [
    ('sentiment140_train.csv', len(s140_raw_full), str(list(s140_raw_full.columns)), str(s140_raw_full['sentiment'].value_counts(dropna=False).to_dict())),
]
if s140_test_df is not None:
    s140_te_raw = pd.read_csv(DATA / 'sentiment140_test.csv', encoding='latin-1', low_memory=False)
    s140_survey.append(('sentiment140_test.csv', len(s140_te_raw), str(list(s140_te_raw.columns)), str(s140_te_raw['sentiment'].value_counts(dropna=False).to_dict())))

s140_df = s140_raw_full.dropna(subset=['sentence', 'sentiment']).copy()
s140_df['text'] = s140_df['sentence'].map(normalize_text_v4)
n_s140_empty = int((s140_df['text'].str.len() == 0).sum())
n_s140_lt3 = int(((s140_df['text'].str.len() > 0) & (s140_df['text'].str.len() < 3)).sum())
s140_df = s140_df.loc[s140_df['text'].str.len() >= 3].copy()
s140_df['dedup_key'] = s140_df['text'].map(lambda t: token_key(t, norm_fn=normalize_text_v4))
s140_df = s140_df.loc[s140_df['dedup_key'].str.len() > 0].copy()
s140_df['label'] = s140_df['sentiment'].map({0: 1, 1: 0}).astype(int)
_g_s = s140_df.groupby('dedup_key')['label'].nunique()
_conf_s = set(_g_s[_g_s > 1].index)
n_s140_conf = int(s140_df['dedup_key'].isin(_conf_s).sum())
s140_df = s140_df.loc[~s140_df['dedup_key'].isin(_conf_s)].copy()
_b_dup = len(s140_df)
s140_df = s140_df.drop_duplicates('dedup_key', keep='first').copy()
n_s140_dup = int(_b_dup - len(s140_df))
s140_df['near_sig'] = s140_df['text'].map(lambda t: near_duplicate_signature(t, norm_fn=normalize_text_v4))

_blk_keys = set(clean_df['text'].map(lambda t: token_key(t, norm_fn=normalize_text_v4)))
_blk_sigs = set(clean_df['text'].map(lambda t: near_duplicate_signature(t, norm_fn=normalize_text_v4)))
s140_test_v4 = None
if s140_test_df is not None:
    s140_test_v4 = s140_te_raw.dropna(subset=['sentence', 'sentiment']).copy()
    s140_test_v4['text'] = s140_test_v4['sentence'].map(normalize_text_v4)
    s140_test_v4['label'] = s140_test_v4['sentiment'].map({0: 1, 1: 0}).astype(int)
    s140_test_v4['dedup_key'] = s140_test_v4['text'].map(lambda t: token_key(t, norm_fn=normalize_text_v4))
    s140_test_v4['near_sig'] = s140_test_v4['text'].map(lambda t: near_duplicate_signature(t, norm_fn=normalize_text_v4))
    s140_test_v4 = s140_test_v4.loc[s140_test_v4['text'].str.len() >= 3, ['text', 'label', 'dedup_key', 'near_sig']].reset_index(drop=True)
    _blk_keys |= set(s140_test_v4['dedup_key'])
    _blk_sigs |= set(s140_test_v4['near_sig'])

_mk = s140_df['dedup_key'].isin(_blk_keys)
_ms = (~_mk) & s140_df['near_sig'].isin(_blk_sigs)
s140_clean_pool = s140_df.loc[~(_mk | _ms)].copy()
s140_clean_pool['domain'] = 'general'
s140_clean_pool['source'] = 'sentiment140_train.csv'

print(pd.DataFrame(s140_survey, columns=['Tệp', 'Số dòng thô', 'Cột', 'Phân bố nhãn gốc']))
print(f'Làm sạch sentiment140_train: rỗng={n_s140_empty}, <3={n_s140_lt3}, mâu thuẫn={n_s140_conf}, trùng={n_s140_dup}, loại rò rỉ key={int(_mk.sum())}, near_sig={int(_ms.sum())} -> Còn {len(s140_clean_pool):,} dòng sạch (tỷ lệ lớp 1 = {s140_clean_pool["label"].mean()*100:.2f}%).')

# --- Section 3 ---
# 6.2 Chia 70/15/15 theo near_sig cho miền general (giữ tỷ lệ tự nhiên) và chọn r in {0.1, 0.2, 0.4} bằng Validation
gen_pool_sub, _ = train_test_split(s140_clean_pool, train_size=82_000, random_state=SEED, stratify=s140_clean_pool['label'])
gen_pool_sub = gen_pool_sub.reset_index(drop=True)
gen_sig_groups = gen_pool_sub.groupby('near_sig', as_index=False).agg(rep_label=('label', 'first'))
gen_tv_sigs, gen_te_sigs = train_test_split(gen_sig_groups['near_sig'], test_size=0.15, random_state=SEED, stratify=gen_sig_groups['rep_label'])
gen_tv_mask = gen_sig_groups['near_sig'].isin(set(gen_tv_sigs))
gen_tr_sigs, gen_va_sigs = train_test_split(gen_sig_groups.loc[gen_tv_mask, 'near_sig'], test_size=0.15/0.85, random_state=SEED, stratify=gen_sig_groups.loc[gen_tv_mask, 'rep_label'])

gen_train_full = gen_pool_sub.loc[gen_pool_sub['near_sig'].isin(set(gen_tr_sigs))].sample(frac=1.0, random_state=SEED).reset_index(drop=True)
gen_val_df = gen_pool_sub.loc[gen_pool_sub['near_sig'].isin(set(gen_va_sigs))].reset_index(drop=True)
gen_test_df = gen_pool_sub.loc[gen_pool_sub['near_sig'].isin(set(gen_te_sigs))].reset_index(drop=True)

pol_tr_m = train_df[['text', 'label', 'source']].assign(domain='political')
pol_va_m = val_df[['text', 'label', 'source']].assign(domain='political')
pol_te_m = test_df[['text', 'label', 'source']].assign(domain='political')
va_comb_df = pd.concat([pol_va_m, gen_val_df[['text', 'label', 'source', 'domain']]], ignore_index=True)
te_comb_df = pd.concat([pol_te_m, gen_test_df[['text', 'label', 'source', 'domain']]], ignore_index=True)

# Kiểm tra 0 rò rỉ đa miền (cùng chuẩn v4)
md_leak = {
    'gen_train_vs_gen_val': len(set(gen_train_full['near_sig']) & set(gen_val_df['near_sig'])),
    'gen_train_vs_gen_test': len(set(gen_train_full['near_sig']) & set(gen_test_df['near_sig'])),
    'gen_val_vs_gen_test': len(set(gen_val_df['near_sig']) & set(gen_test_df['near_sig'])),
    'gen_vs_political': len(set(gen_pool_sub['near_sig']) & set(clean_df['text'].map(lambda t: near_duplicate_signature(t, norm_fn=normalize_text_v4)))),
}
assert all(v == 0 for v in md_leak.values()), f'Rò rỉ đa miền: {md_leak}'

# Chấm mô hình cũ trên Validation đa miền (cố định)
old_va_pol_sc = get_model_scores(locked_pipeline, pol_va_m['text'].to_numpy(), selected_score_type)
old_va_gen_sc = get_model_scores(locked_pipeline, gen_val_df['text'].to_numpy(), selected_score_type)
old_va_comb_sc = np.concatenate([old_va_pol_sc, old_va_gen_sc])
old_va_gen_pred = (old_va_gen_sc > selected_threshold).astype(int)
old_va_comb_pred = (old_va_comb_sc > selected_threshold).astype(int)
old_va_gen_f1 = float(f1_score(gen_val_df['label'], old_va_gen_pred))
old_va_comb_f1 = float(f1_score(va_comb_df['label'], old_va_comb_pred))

r_grid_rows = []
r_models_cache = {}
for r_val in (0.1, 0.2, 0.4):
    n_gen = int(round(r_val * len(pol_tr_m)))
    gen_r, _ = train_test_split(gen_train_full, train_size=n_gen, random_state=SEED, stratify=gen_train_full['label'])
    tr_r = pd.concat([pol_tr_m, gen_r[['text', 'label', 'source', 'domain']]], ignore_index=True)
    v_r = build_vectorizer(BEST_TFIDF_CFG)
    X_tr_r = v_r.fit_transform(tr_r['text'])
    X_va_r = v_r.transform(va_comb_df['text'])
    best_ap_r, best_est_r, best_c_r = -1.0, None, None
    for c_v in (0.2, 0.5, 1.0, 2.0, 5.0):
        est = LogisticRegression(C=c_v, l1_ratio=1.0, solver='liblinear', tol=1e-2, max_iter=150, random_state=SEED)
        est.fit(X_tr_r, tr_r['label'])
        ap = float(average_precision_score(va_comb_df['label'], get_model_scores(est, X_va_r, 'predict_proba')))
        if ap > best_ap_r:
            best_ap_r, best_est_r, best_c_r = ap, est, c_v
    sc_r = get_model_scores(best_est_r, X_va_r, 'predict_proba')
    thr_r, f1_r = choose_threshold(sc_r, va_comb_df['label'].to_numpy())
    pr_r = (sc_r > thr_r).astype(int)
    m_pol_v = (va_comb_df['domain'] == 'political').to_numpy()
    m_gen_v = (va_comb_df['domain'] == 'general').to_numpy()
    f1_gen_r = float(f1_score(va_comb_df.loc[m_gen_v, 'label'], pr_r[m_gen_v]))
    pb_g = paired_bootstrap_f1_diff(gen_val_df['label'].to_numpy(), pr_r[m_gen_v], old_va_gen_pred, n_boot=1000, seed=SEED)
    r_grid_rows.append({
        'r': r_val, 'Số mẫu general Train': n_gen, 'C tốt nhất': best_c_r, 'Ngưỡng Val gộp': thr_r,
        'F1 Val gộp': f1_r, 'F1 Val political': float(f1_score(va_comb_df.loc[m_pol_v, 'label'], pr_r[m_pol_v])),
        'F1 Val general': f1_gen_r, 'Tăng general vs Cũ': pb_g['diff_mean'], 'Tăng có ý nghĩa 95%': pb_g['significant_95'],
    })
    r_models_cache[r_val] = (Pipeline([('tfidf', v_r), ('classifier', best_est_r)]), float(thr_r))

r_grid_df = pd.DataFrame(r_grid_rows).sort_values('F1 Val gộp', ascending=False).reset_index(drop=True)
max_f1_r = float(r_grid_df['F1 Val gộp'].max())
near_top_r = r_grid_df.loc[(max_f1_r - r_grid_df['F1 Val gộp']) < 0.002].sort_values('r', ascending=True)
BEST_R = float(near_top_r.iloc[0]['r'])
r_tie_note = 'hòa thống kê (< 0,002), ưu tiên r nhỏ nhất để giữ miền chính trị' if len(near_top_r) > 1 else 'dẫn đầu rõ ràng trên Validation gộp'
r_grid_df.to_csv(OUTPUT / 'binary_multidomain_r_grid.csv', index=False, encoding='utf-8-sig')
print(r_grid_df.round(4))
print(f'Kết luận chọn r: Chọn r = {BEST_R} ({r_tie_note}; F1 Val gộp = {float(r_grid_df.loc[r_grid_df["r"]==BEST_R, "F1 Val gộp"].iloc[0]):.4f} vs cũ {old_va_comb_f1:.4f}).')

# --- Section 4 ---
# 6.3 Huấn luyện công bằng 5 mô hình Nhóm 1 trên Train đa miền (với BEST_R) + 2 mốc tham chiếu
n_gen_best = int(round(BEST_R * len(pol_tr_m)))
gen_tr_best, _ = train_test_split(gen_train_full, train_size=n_gen_best, random_state=SEED, stratify=gen_train_full['label'])
tr_multi_df = pd.concat([pol_tr_m, gen_tr_best[['text', 'label', 'source', 'domain']]], ignore_index=True)

vec_multi = build_vectorizer(BEST_TFIDF_CFG)
X_tr_m = vec_multi.fit_transform(tr_multi_df['text'])
y_tr_m = tr_multi_df['label'].to_numpy(dtype=int)
X_va_m = vec_multi.transform(va_comb_df['text'])
y_va_m = va_comb_df['label'].to_numpy(dtype=int)

MULTI_RESULTS = []
MULTI_MODELS = {}

def eval_multi(name: str, loai: str, grid: list[dict], make_est, score_type: str, note: str = ''):
    t0 = time.perf_counter()
    best_ap, best_p, best_e = -1.0, None, None
    for prm in grid:
        est = make_est(prm)
        est.fit(X_tr_m, y_tr_m)
        ap = float(average_precision_score(y_va_m, get_model_scores(est, X_va_m, score_type)))
        if ap > best_ap:
            best_ap, best_p, best_e = ap, prm, est
    tr_s = time.perf_counter() - t0
    t_i = time.perf_counter()
    sc = get_model_scores(best_e, X_va_m, score_type)
    inf_ms = (time.perf_counter() - t_i) / len(y_va_m) * 1000.0
    thr, _ = choose_threshold(sc, y_va_m)
    pr = (sc > thr).astype(int)
    m_comb = binary_scores(y_va_m, pr, sc)
    m_pol_idx = (va_comb_df['domain'] == 'political').to_numpy()
    m_gen_idx = (va_comb_df['domain'] == 'general').to_numpy()
    MULTI_RESULTS.append({
        'Mô hình': name, 'Nhóm': loai, 'Số dòng train': len(y_tr_m),
        'F1 Val gộp': m_comb['f1_1'],
        'F1 Val political': float(f1_score(y_va_m[m_pol_idx], pr[m_pol_idx])),
        'F1 Val general': float(f1_score(y_va_m[m_gen_idx], pr[m_gen_idx])),
        'AP (PR-AUC) Val gộp': m_comb['pr_auc'], 'Ngưỡng': thr,
        'Siêu tham số': str(best_p), 'Train (s)': round(tr_s, 2), 'Suy luận/câu (ms)': round(inf_ms, 4), 'Ghi chú': note,
    })
    MULTI_MODELS[name] = {'est': best_e, 'params': best_p, 'thr': thr, 'score_type': score_type, 'val_pred': pr, 'val_sc': sc}

eval_multi('Logistic Regression', 'Đã học', [{'l1_ratio': r, 'C': c, 'class_weight': cw} for r in (0.0, 1.0) for c in (0.2, 0.5, 1.0, 2.0, 5.0) for cw in (None, 'balanced') if not (r == 0.0 and cw == 'balanced' and c in (0.2, 5.0))],
           lambda p: LogisticRegression(C=p['C'], l1_ratio=p['l1_ratio'], class_weight=p['class_weight'], solver='liblinear', tol=1e-2, max_iter=150, random_state=SEED), 'predict_proba', 'L1/L2 + 5 giá trị C + class_weight')
eval_multi('Linear SVM (LinearSVC)', 'Đã học', [{'C': c, 'penalty': pen, 'class_weight': cw} for pen in ('l1', 'l2') for c in (0.1, 0.5, 1.0, 2.0) for cw in (None, 'balanced') if not (cw == 'balanced' and c in (0.1, 2.0))],
           lambda p: LinearSVC(C=p['C'], penalty=p['penalty'], dual=(False if p['penalty'] == 'l1' else 'auto'), class_weight=p['class_weight'], tol=(1e-1 if p['penalty'] == 'l1' else 5e-3), max_iter=(120 if p['penalty'] == 'l1' else 1000), random_state=SEED), 'decision_function', 'L1/L2 trên ma trận thưa toàn Train đa miền')
eval_multi('Naive Bayes', 'Đã học', [{'variant': v, 'alpha': a} for v in ('MultinomialNB', 'ComplementNB') for a in (0.05, 0.2, 0.5, 1.0, 2.0)],
           lambda p: MultinomialNB(alpha=p['alpha']) if p['variant'] == 'MultinomialNB' else ComplementNB(alpha=p['alpha']), 'predict_proba', 'Cùng TF-IDF toàn Train đa miền')
eval_multi('Random Forest', 'Đã học', [{'n_estimators': 100, 'max_depth': 35, 'min_samples_leaf': 3}, {'n_estimators': 120, 'max_depth': 50, 'min_samples_leaf': 2}],
           lambda p: RandomForestClassifier(max_features='sqrt', n_jobs=-1, random_state=SEED, **p), 'predict_proba', 'Ma trận thưa toàn Train đa miền')
eval_multi('MLP (ANN)', 'Đã học', [{'hidden_layer_sizes': (64,), 'alpha': 1e-3}],
           lambda p: MLPClassifier(hidden_layer_sizes=p['hidden_layer_sizes'], alpha=p['alpha'], early_stopping=True, max_iter=20, n_iter_no_change=3, batch_size=512, random_state=SEED), 'predict_proba', 'Ma trận thưa trực tiếp toàn Train đa miền')

_vd = SentimentIntensityAnalyzer()
vd_va_m = np.array([-_vd.polarity_scores(t)['compound'] for t in va_comb_df['text']], dtype=float)
vd_thr_m, _ = choose_threshold(vd_va_m, y_va_m)
vd_pr_m = (vd_va_m > vd_thr_m).astype(int)
MULTI_RESULTS.append({'Mô hình': 'VADER (lexicon)', 'Nhóm': 'Mốc tham chiếu', 'Số dòng train': 0, 'F1 Val gộp': float(f1_score(y_va_m, vd_pr_m)), 'F1 Val political': float(f1_score(y_va_m[(va_comb_df['domain']=='political').to_numpy()], vd_pr_m[(va_comb_df['domain']=='political').to_numpy()])), 'F1 Val general': float(f1_score(y_va_m[(va_comb_df['domain']=='general').to_numpy()], vd_pr_m[(va_comb_df['domain']=='general').to_numpy()])), 'AP (PR-AUC) Val gộp': float(average_precision_score(y_va_m, vd_va_m)), 'Ngưỡng': vd_thr_m, 'Siêu tham số': 'VADER', 'Train (s)': 0.0, 'Suy luận/câu (ms)': 0.0, 'Ghi chú': 'Công cụ từ điển'})
MULTI_RESULTS.append({'Mô hình': 'Majority (all 0)', 'Nhóm': 'Mốc tham chiếu', 'Số dòng train': 0, 'F1 Val gộp': 0.0, 'F1 Val political': 0.0, 'F1 Val general': 0.0, 'AP (PR-AUC) Val gộp': float(y_va_m.mean()), 'Ngưỡng': 0.0, 'Siêu tham số': 'Lớp 0', 'Train (s)': 0.0, 'Suy luận/câu (ms)': 0.0, 'Ghi chú': 'Mốc nền lớp đa số'})

multi_rank_df = pd.DataFrame(MULTI_RESULTS).sort_values('F1 Val gộp', ascending=False).reset_index(drop=True)
multi_rank_df['Xếp hạng'] = np.arange(1, len(multi_rank_df) + 1)
multi_rank_df.to_csv(OUTPUT / 'binary_multidomain_comparison.csv', index=False, encoding='utf-8-sig')
_m_learned = multi_rank_df.loc[multi_rank_df['Nhóm'] == 'Đã học'].reset_index(drop=True)
BEST_MULTI_NAME = str(_m_learned.iloc[0]['Mô hình'])
if len(_m_learned) > 1 and BEST_MULTI_NAME == 'Linear SVM (LinearSVC)' and str(_m_learned.iloc[1]['Mô hình']) == 'Logistic Regression':
    _diff_m = float(_m_learned.iloc[0]['F1 Val gộp'] - _m_learned.iloc[1]['F1 Val gộp'])
    if _diff_m < 0.002:
        BEST_MULTI_NAME = 'Logistic Regression'
        print(f'Hòa thống kê trên Validation đa miền (chênh {_diff_m:+.4f}); chọn Logistic Regression vì có predict_proba.')
print(multi_rank_df[['Xếp hạng', 'Mô hình', 'Nhóm', 'Số dòng train', 'F1 Val gộp', 'F1 Val political', 'F1 Val general', 'AP (PR-AUC) Val gộp', 'Ngưỡng', 'Train (s)']].round(4))

# --- Section 5 ---
# 6.4 Kiểm tra Quy tắc 6.4, quyết định triển khai và lưu mô hình đa miền sau quyết định
mb = MULTI_MODELS[BEST_MULTI_NAME]
multi_pipe = Pipeline([('tfidf', vec_multi), ('classifier', mb['est'])])
multi_thr = float(mb['thr'])
multi_st = str(mb['score_type'])

m_pol_v = (va_comb_df['domain'] == 'political').to_numpy()
m_gen_v = (va_comb_df['domain'] == 'general').to_numpy()
thr_pol_only, f1_pol_only = choose_threshold(mb['val_sc'][m_pol_v], y_va_m[m_pol_v])
thr_gen_only, f1_gen_only = choose_threshold(mb['val_sc'][m_gen_v], y_va_m[m_gen_v])

pb_va_gen = paired_bootstrap_f1_diff(y_va_m[m_gen_v], mb['val_pred'][m_gen_v], old_va_gen_pred, n_boot=1000, seed=SEED)
new_va_comb_f1 = float(f1_score(y_va_m, mb['val_pred']))

rule_64_a = bool(pb_va_gen['diff_mean'] > 0 and pb_va_gen['significant_95'])
old_va_pol_f1 = float(f1_score(y_va_m[m_pol_v], (old_va_pol_sc > selected_threshold).astype(int)))
new_va_pol_f1 = float(f1_score(y_va_m[m_pol_v], mb['val_pred'][m_pol_v]))
rule_64_b = bool(new_va_pol_f1 >= (old_va_pol_f1 - 0.01))
rule_64_c = bool(new_va_comb_f1 >= old_va_comb_f1)
DEPLOY_MULTIDOMAIN = rule_64_a and rule_64_b and rule_64_c

multi_model_path = OUTPUT / 'binary_logistic_regression_multidomain.joblib'
joblib.dump({
    'pipeline': multi_pipe, 'model_name': f'{BEST_MULTI_NAME} (Multidomain r={BEST_R})',
    'task': 'binary', 'class_names': BINARY_NAMES, 'threshold': multi_thr,
    'threshold_political_only': float(thr_pol_only), 'threshold_general_only': float(thr_gen_only),
    'score_type': multi_st, 'best_params': mb['params'], 'r': BEST_R, 'tfidf_config': BEST_TFIDF_CFG,
    'preprocessing_version': PREPROCESSING_VERSION_V4, 'sklearn_version': sklearn.__version__,
    'python_version': platform.python_version(), 'created_utc': datetime.now(timezone.utc).isoformat(),
    'adopted_for_deployment': DEPLOY_MULTIDOMAIN,
}, multi_model_path, compress=3)
multi_sha256 = sha256_file(multi_model_path)

mc_path = ROOT / 'model_card.json'
model_card = json.loads(mc_path.read_text('utf-8')) if mc_path.is_file() else {}
model_card.update({
    'project': 'TextSense — Gắn nhãn các đoạn tweet có nội dung tiêu cực',
    'deployed_model': {'file': 'outputs/binary_logistic_regression.joblib', 'sha256': model_sha256, 'threshold': selected_threshold, 'preprocessing_version': PREPROCESSING_VERSION, 'sklearn_version': sklearn.__version__, 'python_version': platform.python_version()},
    'multidomain_experiment': {'file': 'outputs/binary_logistic_regression_multidomain.joblib', 'sha256': multi_sha256, 'r': BEST_R, 'threshold_combined': multi_thr, 'threshold_political_only': float(thr_pol_only), 'threshold_general_only': float(thr_gen_only), 'preprocessing_version': PREPROCESSING_VERSION_V4, 'adopted_for_deployment': DEPLOY_MULTIDOMAIN},
})
(ROOT / 'model_card.json').write_text(json.dumps(model_card, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"Quy tắc 6.4 (chỉ dùng Validation): (a) tăng Val general={rule_64_a} ({pb_va_gen['diff_mean']:+.4f}) | (b) giảm Val political <=0.01={rule_64_b} ({new_va_pol_f1:.4f} vs {old_va_pol_f1:.4f}) | (c) Val gộp >= cũ={rule_64_c} ({new_va_comb_f1:.4f} vs {old_va_comb_f1:.4f}).")
print(f"Kết luận triển khai: {'CHỌN MÔ HÌNH ĐA MIỀN' if DEPLOY_MULTIDOMAIN else 'GIỮ MÔ HÌNH CŨ (chính trị) làm mô hình triển khai; mô hình đa miền giữ vai trò thí nghiệm'}.")

# --- Section 6 ---
# 6.5 Đánh giá hậu nghiệm (post-hoc): Cũ vs Mới (không dùng để chọn mô hình; Test đã từng tiếp xúc ở thí nghiệm trước)
def eval_pair(label_name: str, texts_old, texts_new, y_arr) -> dict:
    sc_old = get_model_scores(locked_pipeline, texts_old, selected_score_type)
    pr_old = (sc_old > selected_threshold).astype(int)
    m_old = binary_scores(y_arr, pr_old, sc_old)
    ci_old = bootstrap_ci_metrics(y_arr, pr_old, sc_old, n_boot=1000, seed=SEED)
    sc_new = get_model_scores(multi_pipe, texts_new, multi_st)
    pr_new = (sc_new > multi_thr).astype(int)
    m_new = binary_scores(y_arr, pr_new, sc_new)
    ci_new = bootstrap_ci_metrics(y_arr, pr_new, sc_new, n_boot=1000, seed=SEED)
    return {
        'Tập kiểm thử': label_name, 'n': int(len(y_arr)), 'Tỷ lệ lớp 1': round(float(y_arr.mean()), 4),
        'Cũ F1': m_old['f1_1'], 'Cũ F1 CI': f"[{ci_old['f1_1']['ci_low']:.4f}; {ci_old['f1_1']['ci_high']:.4f}]",
        'Cũ Recall': m_old['recall_1'], 'Cũ AP (PR-AUC)': m_old['pr_auc'],
        'Mới F1': m_new['f1_1'], 'Mới F1 CI': f"[{ci_new['f1_1']['ci_low']:.4f}; {ci_new['f1_1']['ci_high']:.4f}]",
        'Mới Recall': m_new['recall_1'], 'Mới Recall CI': f"[{ci_new['recall_1']['ci_low']:.4f}; {ci_new['recall_1']['ci_high']:.4f}]",
        'Mới Precision': m_new['precision_1'], 'Mới AP (PR-AUC)': m_new['pr_auc'],
        '_pr_old': pr_old, '_pr_new': pr_new, '_sc_new': sc_new,
    }

eval_sets = [
    ('Test political', pol_te_m['text'].to_numpy(), pol_te_m['text'].to_numpy(), pol_te_m['label'].to_numpy(int)),
    ('Test general (Sentiment140)', gen_test_df['text'].to_numpy(), gen_test_df['text'].to_numpy(), gen_test_df['label'].to_numpy(int)),
    ('Test gộp (political + general)', te_comb_df['text'].to_numpy(), te_comb_df['text'].to_numpy(), te_comb_df['label'].to_numpy(int)),
    ('sentiment140_test (cùng miền general)', s140_test_df['text'].to_numpy(), s140_test_v4['text'].to_numpy(), s140_test_v4['label'].to_numpy(int)),
]
cmp_rows = [eval_pair(nm, txo, txn, yy) for nm, txo, txn, yy in eval_sets]
cmp_df = pd.DataFrame([{k: v for k, v in r.items() if not k.startswith('_')} for r in cmp_rows]).round(4)
cmp_df.to_csv(OUTPUT / 'binary_old_vs_multidomain.csv', index=False, encoding='utf-8-sig')
print(cmp_df)

# Phụ lục thăm dò hậu nghiệm (post-hoc): biến thể ngưỡng riêng và 3 mức r trên Test (chỉ tham khảo, không dùng chọn mô hình)
dom_thr_rows = [
    {'Biến thể ngưỡng': f'Ngưỡng gộp ({multi_thr:.4f})',
     'F1 Test political': float(f1_score(pol_te_m['label'], (cmp_rows[0]['_sc_new'] > multi_thr).astype(int))),
     'F1 Test general': float(f1_score(gen_test_df['label'], (cmp_rows[1]['_sc_new'] > multi_thr).astype(int)))},
    {'Biến thể ngưỡng': f'Ngưỡng riêng từng miền (pol={thr_pol_only:.4f}, gen={thr_gen_only:.4f})',
     'F1 Test political': float(f1_score(pol_te_m['label'], (cmp_rows[0]['_sc_new'] > thr_pol_only).astype(int))),
     'F1 Test general': float(f1_score(gen_test_df['label'], (cmp_rows[1]['_sc_new'] > thr_gen_only).astype(int)))},
]
print(pd.DataFrame(dom_thr_rows).round(4))

r_test_rows = []
for rv, (p_r, t_r) in r_models_cache.items():
    sc_tp = get_model_scores(p_r, pol_te_m['text'].to_numpy(), 'predict_proba')
    sc_tg = get_model_scores(p_r, gen_test_df['text'].to_numpy(), 'predict_proba')
    sc_tc = np.concatenate([sc_tp, sc_tg])
    r_test_rows.append({
        'r': rv, 'Ngưỡng': t_r,
        'F1 Test political': float(f1_score(pol_te_m['label'], (sc_tp > t_r).astype(int))),
        'F1 Test general': float(f1_score(gen_test_df['label'], (sc_tg > t_r).astype(int))),
        'F1 Test gộp': float(f1_score(te_comb_df['label'], (sc_tc > t_r).astype(int))),
    })
print(pd.DataFrame(r_test_rows).round(4))