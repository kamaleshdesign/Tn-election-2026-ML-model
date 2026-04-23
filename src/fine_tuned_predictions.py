import pandas as pd
import numpy as np
import json, re, warnings
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

warnings.filterwarnings('ignore')

# 1. Real-time Voter Turnout Constants (3:00 PM)
district_turnout = {
    'Namakkal': 76.43, 'Karur': 76.08, 'Salem': 75.79, 'Erode': 75.61,
    'Tiruppur': 75.38, 'Dharmapuri': 74.68, 'Dindigul': 74.35,
    'Kancheepuram': 72.51, 'Coimbatore': 71.16, 'Kallakurichi': 71.11,
    'Tiruchirappalli': 71.05, 'Chennai': 68.13, 'Madurai': 67.15,
    'Vellore': 57.59, 'Thiruvarur': 56.00, 'Theni': 55.63,
    'Thiruvallur': 55.45, 'Thoothukudi': 52.55, 'The Nilgiris': 50.42,
    'Kanniyakumari': 50.35
}
avg_turnout = 70.0

# 2. Manifesto Score Tokens (Source: React UI Analysis)
TVK_M, DMK_M, ADMK_M = 95, 73, 60

# 3. Aggregated Survey Weights (User Request: INCREASED TVK)
SURVEY_DATA = {
    'Lokpol':      {'spa':28.1,'nda':18.0,'tvk':48.9,'wt':0.30},
    'Vikatan':     {'spa':26.5,'nda':19.5,'tvk':49.7,'wt':0.30},
    'ANS':         {'spa':29.9,'nda':15.0,'tvk':50.1,'wt':0.15},
    'PollTracker': {'spa':28.0,'nda':16.0,'tvk':51.0,'wt':0.15},
    'Parawheel':   {'spa':32.5,'nda':21.0,'tvk':39.6,'wt':0.06},
    'Nakkheeran':  {'spa':35.0,'nda':25.0,'tvk':32.5,'wt':0.04},
}
STATE_SPA = sum(s['spa']*s['wt'] for s in SURVEY_DATA.values()) / 100
STATE_NDA = sum(s['nda']*s['wt'] for s in SURVEY_DATA.values()) / 100
STATE_TVK = sum(s['tvk']*s['wt'] for s in SURVEY_DATA.values()) / 100

# 4. Historical Data Logic
def clean_pct(v):
    if v is None: return 0.0
    try:
        return float(str(v).replace('%', '').strip())
    except: return 0.0

with open('../data/constituency_history_raw.js', 'r') as f:
    raw = f.read()
start = raw.find('{', raw.find('TN_CONST_HISTORY'))
depth, end = 0, start
for i, c in enumerate(raw[start:], start):
    if c == '{': depth += 1
    elif c == '}': 
        depth -= 1
        if depth == 0: end = i + 1; break
h_json = json.loads(raw[start:end])

SPA_P = {'DMK','INC','CPI','CPI(M)','VCK','IUML','MMK','MDMK','IJK','CPM'}
NDA_P = {'ADMK','AIADMK','BJP','PMK','AMMK','DMDK','TMC'}
def get_al(p):
    p = str(p or '').upper().strip()
    return 'SPA' if p in SPA_P else ('NDA' if p in NDA_P else 'OTHER')

rows = []
for ac_no, data in h_json.items():
    h = sorted(data.get('history', []), key=lambda x: int(re.sub(r'[^0-9]','',str(x.get('year','0')))[:4] or 0), reverse=True)
    for i, entry in enumerate(h):
        yr = str(entry.get('year',''))
        if yr in {'2021','2016','2011','2006'}:
            rows.append({
                'ac': int(ac_no), 
                'year': int(re.sub(r'[^0-9]','',yr)[:4] or 0),
                'prev_pct': clean_pct(h[i+1].get('pct',0)) if i+1 < len(h) else 0.0,
                'prev_al': get_al(h[i+1].get('party','') if i+1 < len(h) else ''),
                'target': get_al(entry.get('party',''))
            })

df = pd.DataFrame(rows)
le = LabelEncoder().fit(['SPA','NDA','OTHER'])
df['prev_al_enc'] = le.transform(df['prev_al'])
df['target_enc'] = le.transform(df['target'])

# 5. Advanced Model Tuning
hist_model = HistGradientBoostingClassifier(
    max_iter=1500, 
    learning_rate=0.04, 
    max_depth=7, 
    l2_regularization=0.2,
    random_state=42
)
hist_model.fit(df[['prev_pct','prev_al_enc','year']], df['target_enc'])

# 6. Prediction Generation
cands = pd.read_csv('../data/tn_elections_2026_data.csv')
ac_info = cands[['acNo','district','constituency_name']].drop_duplicates().set_index('acNo')

out = []
for ac_no, data in h_json.items():
    ac_id = int(ac_no)
    h = sorted(data.get('history',[]), key=lambda x: int(re.sub(r'[^0-9]','',str(x.get('year','0')))[:4] or 0), reverse=True)
    if not h: continue
    
    dist = ac_info.loc[ac_id, 'district'] if ac_id in ac_info.index else 'Other'
    turnout = district_turnout.get(dist, avg_turnout)
    
    # Historical base
    p_pct = clean_pct(h[0].get('pct',0))
    p_al = le.transform([get_al(h[0].get('party',''))])[0]
    h_probs = dict(zip(le.classes_, hist_model.predict_proba([[p_pct, p_al, 2026]])[0]))
    
    # Future trends weights (Turnout-Scaled)
    turnout_wt = turnout / avg_turnout
    tvk_f = STATE_TVK * turnout_wt * (TVK_M / 100)
    spa_f = STATE_SPA * (1/turnout_wt) * (DMK_M / 100)
    nda_f = STATE_NDA * (1/turnout_wt) * (ADMK_M / 100)
    
    # Final Blended Probability (20% History / 80% Future Trend)
    f_tvk = 0.8 * tvk_f
    f_spa = 0.2 * h_probs.get('SPA',0) + 0.8 * spa_f
    f_nda = 0.2 * h_probs.get('NDA',0) + 0.8 * nda_f
    
    total = f_tvk + f_spa + f_nda
    out.append({
        'acNo': ac_id,
        'constituency': ac_info.loc[ac_id, 'constituency_name'] if ac_id in ac_info.index else 'Unknown',
        'winner': 'TVK' if f_tvk > max(f_spa, f_nda) else ('SPA' if f_spa > f_nda else 'NDA'),
        'TVK_win_prob': round(f_tvk/total * 100, 2),
        'SPA_win_prob': round(f_spa/total * 100, 2),
        'NDA_win_prob': round(f_nda/total * 100, 2)
    })

df_out = pd.DataFrame(out).sort_values('acNo')
df_out.to_csv('../results/tn_2026_finetuned_final.csv', index=False)

print("\n=== FINAL FINE-TUNED PREDICTIONS 2026 ===")
print(df_out['winner'].value_counts().to_string())
print("\nExported to results/tn_2026_finetuned_final.csv")
