import json
import re
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import GridSearchCV, cross_val_score
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("  TN 2026 MODEL FINE-TUNING")
print("=" * 70)

# Load data
with open('../data/constituency_history_raw.js', 'r', encoding='utf-8') as f:
    raw = f.read()
start = raw.find('{', raw.find('TN_CONST_HISTORY'))
depth, end = 0, start
for i, c in enumerate(raw[start:], start):
    if c == '{': depth += 1
    elif c == '}':
        depth -= 1
        if depth == 0: end = i + 1; break
hist_raw = json.loads(raw[start:end])

SPA_P = {'DMK','INC','CPI','CPI(M)','VCK','IUML','MMK','MDMK','IJK','CPM'}
NDA_P = {'ADMK','AIADMK','BJP','PMK','AMMK','DMDK','TMC'}
def al(party):
    p = str(party).upper().strip()
    if p in SPA_P: return 'SPA'
    if p in NDA_P: return 'NDA'
    return 'OTHER'
def sfloat(v):
    try: return float(str(v).replace('%','').strip())
    except: return 0.0
def pyr(e):
    s = re.sub(r'[^0-9]','', str(e.get('year','0'))[:4])
    return int(s) if s else 0

rows = []
for ac_str, data in hist_raw.items():
    h = sorted(data.get('history',[]), key=pyr, reverse=True)
    for i, entry in enumerate(h):
        yr = str(entry.get('year',''))
        if yr not in {'2021','2016','2011','2006','2001'}: continue
        wp = entry.get('party','UNK'); wpc = sfloat(entry.get('pct',0))
        pp  = h[i+1].get('party','UNK') if i+1<len(h) else 'UNK'
        ppc = sfloat(h[i+1].get('pct',0)) if i+1<len(h) else 0.0
        pp2 = h[i+2].get('party','UNK') if i+2<len(h) else 'UNK'
        pal=al(pp); pal2=al(pp2); wal=al(wp)
        yr_int = int(re.sub(r'[^0-9]','',yr)[:4]) if re.sub(r'[^0-9]','',yr) else 0
        rows.append({'ac':int(ac_str),'year':yr_int,'winner_al':wal,
                     'prev_pct':ppc,'prev_al':pal,'prev2_al':pal2,
                     'inc_won':1 if pp==wp else 0})

df_h = pd.DataFrame(rows)
LE = LabelEncoder().fit(['SPA','NDA','OTHER'])
df_h['prev_enc']  = LE.transform(df_h['prev_al'])
df_h['prev2_enc'] = LE.transform(df_h['prev2_al'])
df_h['y_enc']     = LE.transform(df_h['winner_al'])

X = df_h[['prev_pct','prev_enc','prev2_enc','year','inc_won']].fillna(0)
y = df_h['y_enc']

# Base model evaluation
base_gbm = GradientBoostingClassifier(n_estimators=300, learning_rate=0.08, max_depth=5, subsample=0.8, random_state=42)
cv_base = cross_val_score(base_gbm, X, y, cv=5, scoring='accuracy')
print(f"Base Model CV Accuracy: {cv_base.mean():.4f} (std: {cv_base.std():.4f})")

# Hyperparameter grid
param_grid = {
    'n_estimators': [100, 200, 300, 500],
    'learning_rate': [0.01, 0.05, 0.08, 0.1, 0.2],
    'max_depth': [3, 4, 5, 6, 8],
    'subsample': [0.7, 0.8, 0.9, 1.0],
    'min_samples_split': [2, 5, 10]
}

print("\nStarting Grid Search. This might take a few minutes...")
gbm = GradientBoostingClassifier(random_state=42)
grid_search = GridSearchCV(estimator=gbm, param_grid=param_grid, cv=5, scoring='accuracy', n_jobs=-1, verbose=1)
grid_search.fit(X, y)

print("\nGrid Search Complete!")
print(f"Best Parameters: {grid_search.best_params_}")
print(f"Best CV Accuracy: {grid_search.best_score_:.4f}")

improvement = grid_search.best_score_ - cv_base.mean()
print(f"\nImprovement: {improvement*100:.2f}%")

# Generate python snippet to update script
best_params_str = ", ".join([f"{k}={v}" for k, v in grid_search.best_params_.items()])
print("\nUpdate your model instantiation to:")
print(f"gbm = GradientBoostingClassifier({best_params_str}, random_state=42)")
