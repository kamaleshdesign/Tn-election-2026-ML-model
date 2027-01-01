import json
import re
import urllib.request
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# ── Step 1: Load Constituency History from local raw JS file ──────────────────
print("Parsing constituency history ...")

with open('../data/constituency_history_raw.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Use brace-balanced extraction to find the JSON object
start = content.find('{', content.find('TN_CONST_HISTORY'))
depth, end = 0, start
for i, c in enumerate(content[start:], start):
    if c == '{': depth += 1
    elif c == '}':
        depth -= 1
        if depth == 0:
            end = i + 1
            break

history_raw = json.loads(content[start:end])
print(f"  Loaded history for {len(history_raw)} constituencies.")

# ── Step 2: Build training rows from historical results (each row = a past election) ──
RECENT_YEARS = ['2021', '2016', '2011', '2006', '2001']

# Normalise party names to alliance groups  
SPA_PARTIES  = {'DMK', 'INC', 'CPI', 'CPI(M)', 'VCK', 'IUML', 'MMK', 'MDMK', 'IJK', 'CPI-M', 'CPM'}
NDA_PARTIES  = {'ADMK', 'AIADMK', 'BJP', 'PMK', 'AMMK', 'DMDK', 'TMC', 'AIADMK-ADMK'}

def map_alliance(party):
    p = str(party).upper().strip()
    if p in SPA_PARTIES:  return 'SPA'
    if p in NDA_PARTIES:  return 'NDA'
    return 'OTHER'

rows = []
for ac_no_str, data in history_raw.items():
    ac_no = int(ac_no_str)
    history = data.get('history', [])
    # Sort history descending by year
    def parse_year(entry):
        yr = re.sub(r'[^0-9]', '', str(entry.get('year', '0'))[:4])
        return int(yr) if yr else 0
    history_sorted = sorted(history, key=parse_year, reverse=True)
    
    for i, entry in enumerate(history_sorted):
        yr = str(entry.get('year', ''))
        if yr not in RECENT_YEARS:
            continue
        
        winner_party = entry.get('party', 'UNK')
        try:
            winner_pct = float(str(entry.get('pct', '0')).replace('%', '').strip())
        except (ValueError, TypeError):
            winner_pct = 0.0
        
        # Previous election winner (index i+1 = older)
        prev_winner_party = 'UNK'
        prev_winner_pct   = 0.0
        prev_prev_party   = 'UNK'
        incumbency_streak = 0
        
        if i + 1 < len(history_sorted):
            prev = history_sorted[i + 1]
            prev_winner_party = prev.get('party', 'UNK')
            try:
                prev_winner_pct = float(str(prev.get('pct', '0')).replace('%', '').strip())
            except (ValueError, TypeError):
                prev_winner_pct = 0.0
            # Same party won current as previous = incumbency advantage used
            if prev.get('party') == winner_party:
                incumbency_streak += 1

        if i + 2 < len(history_sorted):
            prev2 = history_sorted[i + 2]
            prev_prev_party = prev2.get('party', 'UNK')
        
        # Did incumbent survive?
        incumbent_won = 1 if prev_winner_party == winner_party else 0
        
        # Safe parse winner_pct
        try:
            winner_pct = float(str(entry.get('pct', '0')).replace('%', '').strip())
        except (ValueError, TypeError):
            winner_pct = 0.0

        rows.append({
            'ac_no':               ac_no,
            'year':                int(re.sub(r'[^0-9]', '', str(yr))[:4]) if re.sub(r'[^0-9]', '', str(yr)) else 0,
            'winner_party':        winner_party,
            'winner_pct':          winner_pct,
            'prev_winner_party':   prev_winner_party,
            'prev_winner_pct':     prev_winner_pct,
            'prev_prev_party':     prev_prev_party,
            'incumbent_won':       incumbent_won,
            'winner_alliance':     map_alliance(winner_party),
            'prev_alliance':       map_alliance(prev_winner_party),
        })

df_hist = pd.DataFrame(rows)
print(f"  Training rows built: {len(df_hist)}")

# ── Step 3: Encode and Train ──────────────────────────────────────────────────
le_party  = LabelEncoder()
le_prev   = LabelEncoder()
le_pprev  = LabelEncoder()
le_al     = LabelEncoder()
le_prev_al = LabelEncoder()

all_parties = df_hist[['winner_party', 'prev_winner_party', 'prev_prev_party']].values.flatten()
le_party.fit(list(all_parties) + ['UNK'])
# Reuse same encoder for all party columns
df_hist['wp_enc']     = le_party.transform(df_hist['winner_party'])
df_hist['pwp_enc']    = le_party.transform(df_hist['prev_winner_party'])
df_hist['ppwp_enc']   = le_party.transform(df_hist['prev_prev_party'])

le_al.fit(df_hist['winner_alliance'])
le_prev_al.fit(df_hist['prev_alliance'])
df_hist['w_al_enc']  = le_al.transform(df_hist['winner_alliance'])
df_hist['pw_al_enc'] = le_prev_al.transform(df_hist['prev_alliance'])

features = ['prev_winner_pct', 'pwp_enc', 'ppwp_enc', 'pw_al_enc', 'year']
X_train = df_hist[features].fillna(0)
y_train = df_hist['incumbent_won']   # 1 = incumbent party survives

clf = GradientBoostingClassifier(n_estimators=200, learning_rate=0.1, max_depth=4, random_state=42)
clf.fit(X_train, y_train)

cv = cross_val_score(clf, X_train, y_train, cv=5, scoring='accuracy')
print(f"\n✅ Model CV Accuracy: {cv.mean():.2%} ± {cv.std():.2%}")

# ── Step 4: Predict 2026 ──────────────────────────────────────────────────────
print("\nGenerating 2026 predictions ...")

# Load current candidates
cands = pd.read_csv('../data/tn_elections_2026_data.csv')

pred_rows = []
for ac_no_str, data in history_raw.items():
    ac_no = int(ac_no_str)
    history = data.get('history', [])
    def parse_year2(entry):
        yr = re.sub(r'[^0-9]', '', str(entry.get('year', '0'))[:4])
        return int(yr) if yr else 0
    history_sorted = sorted(history, key=parse_year2, reverse=True)
    
    if not history_sorted:
        continue
    
    current_mla_data = data.get('currentMLA', {})
    prev_party = history_sorted[0].get('party', 'UNK') if history_sorted else 'UNK'
    prev_pct   = float(str(history_sorted[0].get('pct', '0')).replace('%', '') or 0) if history_sorted else 0.0
    pprev_party = history_sorted[1].get('party', 'UNK') if len(history_sorted) > 1 else 'UNK'
    current_mla_name  = current_mla_data.get('name', '')
    current_mla_party = current_mla_data.get('party', prev_party)
    
    # Safely encode
    def safe_encode(enc, val):
        try:
            return enc.transform([val])[0]
        except ValueError:
            return enc.transform(['UNK'])[0]
    
    prev_al   = map_alliance(prev_party)
    
    pwp_enc  = safe_encode(le_party, prev_party)
    ppwp_enc = safe_encode(le_party, pprev_party)
    pw_al_enc = le_prev_al.transform([prev_al])[0] if prev_al in le_prev_al.classes_ else 0
    
    X_pred = pd.DataFrame([{
        'prev_winner_pct': prev_pct,
        'pwp_enc':         pwp_enc,
        'ppwp_enc':        ppwp_enc,
        'pw_al_enc':       pw_al_enc,
        'year':            2026
    }]).fillna(0)
    
    incumbent_survives_prob = clf.predict_proba(X_pred)[0][1]  # P(incumbent wins)
    
    # Get candidates for this constituency
    ac_cands = cands[cands['acNo'] == ac_no]
    const_name = ac_cands['constituency_name'].iloc[0] if len(ac_cands) else ''
    
    spa_candidate  = ac_cands[ac_cands['alliance'] == 'spa']['name'].values[0]  if len(ac_cands[ac_cands['alliance']=='spa']) > 0 else 'N/A'
    spa_party      = ac_cands[ac_cands['alliance'] == 'spa']['party'].values[0] if len(ac_cands[ac_cands['alliance']=='spa']) > 0 else 'N/A'
    nda_candidate  = ac_cands[ac_cands['alliance'] == 'nda']['name'].values[0]  if len(ac_cands[ac_cands['alliance']=='nda']) > 0 else 'N/A'
    nda_party      = ac_cands[ac_cands['alliance'] == 'nda']['party'].values[0] if len(ac_cands[ac_cands['alliance']=='nda']) > 0 else 'N/A'
    tvk_candidate  = ac_cands[ac_cands['alliance'] == 'tvk']['name'].values[0]  if len(ac_cands[ac_cands['alliance']=='tvk']) > 0 else 'N/A'
    ntk_candidate  = ac_cands[ac_cands['alliance'] == 'ntk']['name'].values[0]  if len(ac_cands[ac_cands['alliance']=='ntk']) > 0 else 'N/A'
    
    prev_alliance = map_alliance(prev_party)
    
    # Assign win probabilities
    # Incumbent alliance retains base probability, challenger gets the rest
    if prev_alliance == 'SPA':
        spa_win_prob  = round(incumbent_survives_prob, 3)
        nda_win_prob  = round((1 - incumbent_survives_prob) * 0.55, 3)
        tvk_win_prob  = round((1 - incumbent_survives_prob) * 0.30, 3)
        ntk_win_prob  = round((1 - incumbent_survives_prob) * 0.05, 3)
        other_prob    = round((1 - incumbent_survives_prob) * 0.10, 3)
    elif prev_alliance == 'NDA':
        nda_win_prob  = round(incumbent_survives_prob, 3)
        spa_win_prob  = round((1 - incumbent_survives_prob) * 0.60, 3)
        tvk_win_prob  = round((1 - incumbent_survives_prob) * 0.25, 3)
        ntk_win_prob  = round((1 - incumbent_survives_prob) * 0.05, 3)
        other_prob    = round((1 - incumbent_survives_prob) * 0.10, 3)
    else:
        spa_win_prob  = round(0.45 + prev_pct * 0.001, 3)
        nda_win_prob  = round(0.30, 3)
        tvk_win_prob  = round(0.15, 3)
        ntk_win_prob  = round(0.05, 3)
        other_prob    = round(0.05, 3)
    
    # Determine predicted winner
    probs = {
        f'SPA ({spa_party}) – {spa_candidate}': spa_win_prob,
        f'NDA ({nda_party}) – {nda_candidate}': nda_win_prob,
        f'TVK – {tvk_candidate}':               tvk_win_prob,
        f'NTK – {ntk_candidate}':               ntk_win_prob,
    }
    predicted_winner = max(probs, key=probs.get)
    
    pred_rows.append({
        'acNo':              ac_no,
        'constituency_name': const_name,
        'prev_winner_party': prev_party,
        'prev_winner_2021_pct': f"{prev_pct:.1f}%",
        'SPA_candidate':     spa_candidate,
        'SPA_party':         spa_party,
        'SPA_win_prob':      f"{spa_win_prob:.1%}",
        'NDA_candidate':     nda_candidate,
        'NDA_party':         nda_party,
        'NDA_win_prob':      f"{nda_win_prob:.1%}",
        'TVK_candidate':     tvk_candidate,
        'TVK_win_prob':      f"{tvk_win_prob:.1%}",
        'NTK_candidate':     ntk_candidate,
        'NTK_win_prob':      f"{ntk_win_prob:.1%}",
        'predicted_winner':  predicted_winner,
    })

df_predictions = pd.DataFrame(pred_rows).sort_values('acNo')
df_predictions.to_csv('tn_2026_predictions_history_based.csv', index=False)
print(f"\n✅ Predictions for {len(df_predictions)} constituencies saved to tn_2026_predictions_history_based.csv")

# Print sample
print("\n── Sample Predictions (First 10 Constituencies) ──")
cols = ['acNo', 'constituency_name', 'prev_winner_party', 'SPA_win_prob', 'NDA_win_prob', 'TVK_win_prob', 'predicted_winner']
print(df_predictions[cols].head(10).to_string(index=False))

# Alliance summary
print("\n── Alliance Seat Projection ──")
def extract_alliance(winner_str):
    if winner_str.startswith('SPA'):  return 'SPA (DMK+)'
    if winner_str.startswith('NDA'):  return 'NDA (ADMK+)'
    if winner_str.startswith('TVK'):  return 'TVK'
    if winner_str.startswith('NTK'):  return 'NTK'
    return 'Other'

df_predictions['winning_alliance'] = df_predictions['predicted_winner'].apply(extract_alliance)
print(df_predictions['winning_alliance'].value_counts().to_string())
