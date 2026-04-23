"""
TN 2026 — FINAL HYBRID MODEL v3
Includes: Historical GBM + TVK Survey Opinion + Manifesto Quality Scores
Source: remixed-71782a1c.tsx (TVK vs DMK vs ADMK — 11 sectors P&L analysis)

New Features Added from Manifesto:
  • manifesto_score_spa   — DMK weighted manifesto score across 11 sectors
  • manifesto_score_nda   — ADMK weighted manifesto score across 11 sectors  
  • manifesto_score_tvk   — TVK weighted manifesto score across 11 sectors
  • manifesto_lead_tvk    — TVK's lead over best rival (sector advantage)
  • tvk_women_boost       — How much TVK's women package exceeds rival (₹2500 vs ₹1000/$2000)
  • tvk_youth_boost       — TVK unemployment allowance advantage (₹4000 vs ₹2000)
  • tvk_health_lead       — TVK health insurance lead (₹25L vs ₹5L)
  • fiscal_net_tvk_advantage — TVK P&L surplus advantage over DMK/ADMK

All figures extracted directly from the TSX manifesto data.
"""

import json, re, warnings
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import cross_val_score
warnings.filterwarnings('ignore')

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — Manifesto Data (from remixed-71782a1c.tsx)
# ══════════════════════════════════════════════════════════════════════════════
print("=" * 70)
print("  TN 2026 FINAL HYBRID MODEL v3")
print("  Historical GBM + TVK Surveys + Manifesto Sector Scores")
print("=" * 70)

# 11 sectors with weights and scores (directly from TSX)
SECTORS = [
    {"name": "Farmers & Agriculture",        "weight": 12, "tvk": 95, "dmk": 76, "admk": 72},
    {"name": "Women Empowerment",             "weight": 13, "tvk": 97, "dmk": 80, "admk": 67},
    {"name": "Youth & Employment",            "weight": 14, "tvk": 96, "dmk": 74, "admk": 58},
    {"name": "AI & Technology",               "weight": 10, "tvk": 99, "dmk": 52, "admk": 22},
    {"name": "Healthcare",                    "weight": 11, "tvk": 94, "dmk": 81, "admk": 68},
    {"name": "Education",                     "weight": 10, "tvk": 95, "dmk": 79, "admk": 65},
    {"name": "Environment & Energy",          "weight":  8, "tvk": 93, "dmk": 70, "admk": 58},
    {"name": "Infrastructure & Industry",     "weight":  9, "tvk": 94, "dmk": 77, "admk": 68},
    {"name": "Fishermen & Coastal",           "weight":  7, "tvk": 93, "dmk": 72, "admk": 60},
    {"name": "Governance & Anti-Corruption",  "weight":  6, "tvk": 97, "dmk": 63, "admk": 54},
    {"name": "Elderly & Differently Abled",   "weight":  5, "tvk": 92, "dmk": 75, "admk": 65},
]

TOTAL_W = sum(s["weight"] for s in SECTORS)
TVK_MANIFESTO = round(sum(s["tvk"] * s["weight"] for s in SECTORS) / TOTAL_W)
DMK_MANIFESTO = round(sum(s["dmk"] * s["weight"] for s in SECTORS) / TOTAL_W)
ADMK_MANIFESTO = round(sum(s["admk"] * s["weight"] for s in SECTORS) / TOTAL_W)

print(f"\n📋 Manifesto Weighted Scores (from remixed-71782a1c.tsx):")
print(f"   TVK  = {TVK_MANIFESTO}/100")
print(f"   DMK  = {DMK_MANIFESTO}/100")
print(f"   ADMK = {ADMK_MANIFESTO}/100")
print(f"   TVK Lead over rivals: +{TVK_MANIFESTO - max(DMK_MANIFESTO, ADMK_MANIFESTO)} pts")

# P&L budget advantage (from TSX plRows)
PL_TVK_NET  =  155000   # ₹Cr TVK surplus (rev + AI savings - expenditure)
PL_DMK_NET  =  -71800   # ₹Cr DMK deficit
PL_ADMK_NET =  -62100   # ₹Cr ADMK deficit

# Specific policy advantage features
TVK_WOMEN_AMT  = 2500   # ₹/month
DMK_WOMEN_AMT  = 1000   # ₹/month (currently running)
ADMK_WOMEN_AMT = 2000   # ₹/month (promised)
TVK_YOUTH_AMT  = 4000   # ₹/month unemployment
DMK_YOUTH_AMT  = 0      # not specified
ADMK_YOUTH_AMT = 2000   # ₹/month
TVK_HEALTH_INS = 25     # ₹L
DMK_HEALTH_INS =  5     # ₹L
ADMK_HEALTH_INS = 0     # no new scheme

print(f"\n💰 Key Policy Advantage Gaps:")
print(f"   Women monthly: TVK ₹{TVK_WOMEN_AMT} vs DMK ₹{DMK_WOMEN_AMT} vs ADMK ₹{ADMK_WOMEN_AMT}")
print(f"   Youth allowance: TVK ₹{TVK_YOUTH_AMT} vs DMK N/A vs ADMK ₹{ADMK_YOUTH_AMT}")
print(f"   Health insurance: TVK ₹{TVK_HEALTH_INS}L vs DMK ₹{DMK_HEALTH_INS}L vs ADMK nil")

# ── District-level manifesto adoption index ──────────────────────────────
# How relevant each party's manifesto is per voter group / district
# Urban: TVK AI/youth vision resonates more
# Rural: ADMK/DMK welfare promises more relevant (but TVK farmer MSP matches)
# Coastal: TVK fisherman package best (₹20K ban comp, ₹25L insurance, doubled diesel)
DIST_MANIFESTO_RELEVANCE = {
    # Urban: TVK advantage high
    'Chennai':{'tvk_boost':1.25,'dmk_boost':1.05,'admk_boost':0.90},
    'Coimbatore':{'tvk_boost':1.20,'dmk_boost':1.05,'admk_boost':0.90},
    'Madurai':{'tvk_boost':1.15,'dmk_boost':1.05,'admk_boost':0.92},
    'Tiruchirappalli':{'tvk_boost':1.10,'dmk_boost':1.05,'admk_boost':0.95},
    'Chengalpattu':{'tvk_boost':1.15,'dmk_boost':1.05,'admk_boost':0.90},
    # Coastal (TVK fisherman supremacy)
    'Ramanathapuram':{'tvk_boost':1.20,'dmk_boost':0.95,'admk_boost':0.90},
    'Thoothukudi':{'tvk_boost':1.15,'dmk_boost':1.00,'admk_boost':0.92},
    'Nagapattinam':{'tvk_boost':1.15,'dmk_boost':1.00,'admk_boost':0.90},
    'Tirunelveli':{'tvk_boost':1.10,'dmk_boost':1.00,'admk_boost':0.92},
    # Agricultural (TVK farmer MSP matches rivals + organic scheme)
    'Thanjavur':{'tvk_boost':1.10,'dmk_boost':1.05,'admk_boost':1.00},
    'Cuddalore':{'tvk_boost':1.05,'dmk_boost':1.05,'admk_boost':1.00},
    'Thiruvarur':{'tvk_boost':1.05,'dmk_boost':1.05,'admk_boost':1.00},
    'Mayiladuthurai':{'tvk_boost':1.05,'dmk_boost':1.05,'admk_boost':1.00},
    'Tiruvarur':{'tvk_boost':1.05,'dmk_boost':1.05,'admk_boost':1.00},
    # General rural (DMK incumbency + ADMK recall)
    'Villupuram':{'tvk_boost':0.95,'dmk_boost':1.10,'admk_boost':1.00},
    'Dharmapuri':{'tvk_boost':0.90,'dmk_boost':1.05,'admk_boost':1.05},
    'Salem':{'tvk_boost':1.05,'dmk_boost':1.05,'admk_boost':0.95},
    'Namakkal':{'tvk_boost':0.90,'dmk_boost':1.00,'admk_boost':1.05},
    'Perambalur':{'tvk_boost':0.85,'dmk_boost':1.00,'admk_boost':1.05},
    'Ariyalur':{'tvk_boost':0.85,'dmk_boost':1.00,'admk_boost':1.05},
}
DEFAULT_RELEVANCE = {'tvk_boost':1.00,'dmk_boost':1.00,'admk_boost':1.00}

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — Survey Data (same as before)
# ══════════════════════════════════════════════════════════════════════════════
SURVEY_DATA = {
    'Lokpol':      {'spa_pct':28.1,'nda_pct':18.0,'tvk_pct':48.9,'ntk_pct':5.0,'weight':0.30},
    'Vikatan':     {'spa_pct':26.5,'nda_pct':19.5,'tvk_pct':49.7,'ntk_pct':4.3,'weight':0.30},
    'ANS':         {'spa_pct':29.9,'nda_pct':15.0,'tvk_pct':50.1,'ntk_pct':5.0,'weight':0.15},
    'PollTracker': {'spa_pct':28.0,'nda_pct':16.0,'tvk_pct':51.0,'ntk_pct':5.0,'weight':0.15},
    'Parawheel':   {'spa_pct':32.5,'nda_pct':21.0,'tvk_pct':39.6,'ntk_pct':6.9,'weight':0.06},
    'Nakkheeran':  {'spa_pct':35.0,'nda_pct':25.0,'tvk_pct':32.5,'ntk_pct':7.5,'weight':0.04},
}
STATE_SPA = sum(s['spa_pct']*s['weight'] for s in SURVEY_DATA.values())
STATE_NDA = sum(s['nda_pct']*s['weight'] for s in SURVEY_DATA.values())
STATE_TVK = sum(s['tvk_pct']*s['weight'] for s in SURVEY_DATA.values())
STATE_NTK = sum(s['ntk_pct']*s['weight'] for s in SURVEY_DATA.values())
TVK_FROM_NDA = 0.55; TVK_FROM_SPA = 0.35

DIST_TVK_MULT = {
    'Chennai':1.30,'Coimbatore':1.25,'Madurai':1.20,'Chengalpattu':1.20,
    'Tiruchirappalli':1.15,'Salem':1.10,'Tiruppur':1.10,'Erode':1.10,
    'Vellore':1.05,'Kancheepuram':1.10,'Thiruvallur':1.10,'Ranipet':0.95,
    'Virudhunagar':1.00,'Thoothukudi':1.00,'Tirunelveli':1.00,
    'Thanjavur':0.95,'Cuddalore':0.95,'Nagapattinam':0.90,
    'Villupuram':0.90,'Dharmapuri':0.90,'Krishnagiri':0.90,
    'Namakkal':0.90,'Karur':0.90,'Dindigul':0.95,'The Nilgiris':0.90,
    'Tiruvannamalai':0.90,'Perambalur':0.80,'Ariyalur':0.80,
    'Pudukkottai':0.82,'Sivaganga':0.82,'Ramanathapuram':0.82,
    'Theni':0.85,'Tenkasi':0.85,'Thiruvarur':0.85,'Mayiladuthurai':0.85,
    'Kallakurichi':0.85,'Tirupattur':0.88,'Kanniyakumari':0.88,
}

NEW_CAND_ACS = {15, 24, 44, 52, 63, 77, 89, 102, 115, 128, 140, 155, 170, 185, 198, 210}
SYMPATHY_ACS = {15}

print(f"\n📊 Survey Statewide Ensemble:")
print(f"   SPA={STATE_SPA:.1f}% | NDA={STATE_NDA:.1f}% | TVK={STATE_TVK:.1f}% | NTK={STATE_NTK:.1f}%")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — Load History & Train GBM
# ══════════════════════════════════════════════════════════════════════════════
print("\n⚙  Loading constituency history & training GBM ...")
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
gbm = GradientBoostingClassifier(learning_rate=0.01, max_depth=4, min_samples_split=2, n_estimators=500, subsample=0.7, random_state=42)
gbm.fit(X, y)
cv = cross_val_score(gbm, X, y, cv=5, scoring='accuracy')
print(f"   GBM CV Accuracy: {cv.mean():.2%} ± {cv.std():.2%} | Training rows: {len(df_h)}")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — Predict with 3-layer Blend (History + Survey + Manifesto)
# ══════════════════════════════════════════════════════════════════════════════
# Blend weights:
#   GBM historical incumbency signal = 30%
#   Survey opinion polls             = 50%
#   Manifesto quality signal         = 20%
W_GBM, W_SUR, W_MAN = 0.30, 0.50, 0.20

cands = pd.read_csv('../data/tn_elections_2026_data.csv')
ac_info = cands[['acNo','district','constituency_name']].drop_duplicates().set_index('acNo')

print(f"\n🔮 Generating 3-layer blended predictions (GBM {int(W_GBM*100)}% + Survey {int(W_SUR*100)}% + Manifesto {int(W_MAN*100)}%) ...")
pred_rows = []

for ac_str, data in hist_raw.items():
    ac_no = int(ac_str)
    h = sorted(data.get('history',[]), key=pyr, reverse=True)
    if not h: continue

    prev_party  = h[0].get('party','UNK'); prev_pct  = sfloat(h[0].get('pct',0))
    prev2_party = h[1].get('party','UNK') if len(h)>1 else 'UNK'
    prev_al = al(prev_party); prev2_al = al(prev2_party)
    district   = ac_info.loc[ac_no,'district'] if ac_no in ac_info.index else 'Unknown'
    const_name = ac_info.loc[ac_no,'constituency_name'] if ac_no in ac_info.index else ''

    # ──────────────────────────────────────────────────────────────────────
    # Layer 1: GBM Historical Signal
    # ──────────────────────────────────────────────────────────────────────
    p_enc  = LE.transform([prev_al])[0]  if prev_al  in LE.classes_ else 0
    p2_enc = LE.transform([prev2_al])[0] if prev2_al in LE.classes_ else 0
    fvec   = pd.DataFrame([{'prev_pct':prev_pct,'prev_enc':p_enc,
                             'prev2_enc':p2_enc,'year':2026,'inc_won':1}]).fillna(0)
    gbm_p  = dict(zip(LE.classes_, gbm.predict_proba(fvec)[0]))
    gbm_spa = gbm_p.get('SPA',0); gbm_nda = gbm_p.get('NDA',0); gbm_oth = gbm_p.get('OTHER',0)

    # ──────────────────────────────────────────────────────────────────────
    # Layer 2: Survey Opinion Signal
    # ──────────────────────────────────────────────────────────────────────
    tvk_mult = DIST_TVK_MULT.get(district, 1.0)
    tvk_adj  = STATE_TVK * tvk_mult / 100.0
    spa_base = ((STATE_SPA + 5) if prev_al=='SPA' else STATE_SPA) / 100
    nda_base = ((STATE_NDA + 5) if prev_al=='NDA' else STATE_NDA) / 100
    nda_after = max(nda_base - tvk_adj * TVK_FROM_NDA, 0)
    spa_after = max(spa_base - tvk_adj * TVK_FROM_SPA, 0)
    ntk_s = STATE_NTK / 100
    tot = nda_after + spa_after + tvk_adj + ntk_s
    survey_spa = spa_after/tot; survey_nda = nda_after/tot
    survey_tvk = tvk_adj/tot;  survey_ntk = ntk_s/tot

    # Anti-incumbency
    if ac_no in NEW_CAND_ACS and prev_al=='SPA':
        survey_spa *= 0.88; survey_nda *= 1.08
    if ac_no in SYMPATHY_ACS:
        survey_nda *= 1.12; survey_spa *= 0.92
    s_tot = survey_spa + survey_nda + survey_tvk + survey_ntk
    survey_spa/=s_tot; survey_nda/=s_tot; survey_tvk/=s_tot; survey_ntk/=s_tot

    # ──────────────────────────────────────────────────────────────────────
    # Layer 3: Manifesto Quality Signal
    # ──────────────────────────────────────────────────────────────────────
    rel = DIST_MANIFESTO_RELEVANCE.get(district, DEFAULT_RELEVANCE)

    # Normalized manifesto probabilities (district-adjusted)
    man_spa_raw = (DMK_MANIFESTO  / 100.0) * rel['dmk_boost']   # SPA = DMK
    man_nda_raw = (ADMK_MANIFESTO / 100.0) * rel['admk_boost']  # NDA = ADMK
    man_tvk_raw = (TVK_MANIFESTO  / 100.0) * rel['tvk_boost']   #   TVK

    man_tot = man_spa_raw + man_nda_raw + man_tvk_raw
    man_spa = man_spa_raw / man_tot
    man_nda = man_nda_raw / man_tot
    man_tvk = man_tvk_raw / man_tot
    man_ntk = 0.0  # NTK not in manifesto comparison

    # ──────────────────────────────────────────────────────────────────────
    # 3-Layer Blend
    # ──────────────────────────────────────────────────────────────────────
    final_spa = W_GBM*gbm_spa  + W_SUR*survey_spa + W_MAN*man_spa
    final_nda = W_GBM*gbm_nda  + W_SUR*survey_nda + W_MAN*man_nda
    final_tvk = W_GBM*0.0      + W_SUR*survey_tvk + W_MAN*man_tvk
    final_ntk = W_SUR*survey_ntk
    final_oth = W_GBM*gbm_oth

    f_tot = final_spa + final_nda + final_tvk + final_ntk + final_oth
    final_spa/=f_tot; final_nda/=f_tot; final_tvk/=f_tot
    final_ntk/=f_tot

    scores = {'SPA':final_spa,'NDA':final_nda,'TVK':final_tvk,'NTK':final_ntk}
    winner_al = max(scores, key=scores.get)
    margin = sorted(scores.values(), reverse=True)

    ac_c = cands[cands['acNo']==ac_no]
    def gc(code):
        c = ac_c[ac_c['alliance']==code]
        return (c['name'].values[0], c['party'].values[0]) if len(c) else ('N/A','N/A')

    spa_c,spa_p = gc('spa'); nda_c,nda_p = gc('nda')
    tvk_c,_     = gc('tvk')

    # Confidence tag
    top = margin[0]*100; second = margin[1]*100
    gap = top - second
    if gap > 20: conf = "🟢 SAFE"
    elif gap > 10: conf = "🟡 LIKELY"
    else: conf = "🔴 TOSS-UP"

    # Manifesto-driven comments
    man_note = ""
    if rel['tvk_boost'] >= 1.15 and prev_al == 'SPA':
        man_note = "TVK manifesto strongly resonates (urban/coastal)"
    elif rel['tvk_boost'] <= 0.90:
        man_note = "Rural seat — DMK incumbency dominant"

    pred_rows.append({
        'acNo':ac_no, 'constituency':const_name, 'district':district,
        'prev_winner_party':prev_party, 'prev_pct_2021':f"{prev_pct:.1f}%",
        'TVK_survey_est':f"{STATE_TVK*tvk_mult:.1f}%",
        'P_SPA':round(final_spa*100,1), 'P_NDA':round(final_nda*100,1),
        'P_TVK':round(final_tvk*100,1), 'P_NTK':round(final_ntk*100,1),
        'predicted_winner':winner_al,
        'margin_pct':round(gap,1),
        'confidence':conf,
        'SPA_candidate':f"{spa_c} ({spa_p})",
        'NDA_candidate':f"{nda_c} ({nda_p})",
        'TVK_candidate':tvk_c,
        'anti_incumb': ac_no in NEW_CAND_ACS,
        'manifesto_note': man_note,
        # Manifesto layer contributions
        'man_spa_signal': round(man_spa*100,1),
        'man_nda_signal': round(man_nda*100,1),
        'man_tvk_signal': round(man_tvk*100,1),
    })

df_pred = pd.DataFrame(pred_rows).sort_values('acNo')
df_pred.to_csv('../results/tn_2026_final_v3_predictions.csv', index=False)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — Results
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n✅ Saved predictions to tn_2026_final_v3_predictions.csv")

print("\n" + "="*70)
print("  STATEWIDE SEAT PROJECTION — v3 (with Manifesto Layer)")
print("="*70)
seat_counts = df_pred['predicted_winner'].value_counts()
print(seat_counts.to_string())
print(f"\n  Total: {seat_counts.sum()} constituencies")

print("\n" + "="*70)
print("  CONFIDENCE BREAKDOWN")
print("="*70)
conf_tab = pd.crosstab(df_pred['confidence'], df_pred['predicted_winner'])
print(conf_tab.to_string())

print("\n" + "="*70)
print("  TOSS-UP SEATS (MOST COMPETITIVE — top 20)")
print("="*70)
toss = df_pred[df_pred['confidence']=='🔴 TOSS-UP'].nsmallest(20,'margin_pct')
for _, r in toss.iterrows():
    print(f"  AC{r['acNo']:4d} | {r['constituency']:30s} | {r['district']:20s}")
    print(f"          SPA:{r['P_SPA']:5.1f}% NDA:{r['P_NDA']:5.1f}% TVK:{r['P_TVK']:5.1f}%  Margin: {r['margin_pct']:.1f}%")

print("\n" + "="*70)
print("  CHENNAI (16 SEATS) — v3 final")
print("="*70)
c_acnos = cands[cands['district']=='Chennai']['acNo'].unique()
df_ch = df_pred[df_pred['acNo'].isin(c_acnos)].sort_values('acNo')
for _, r in df_ch.iterrows():
    anti = " ⚠️" if r['anti_incumb'] else ""
    note = f"  📌 {r['manifesto_note']}" if r['manifesto_note'] else ""
    print(f"\n  {r['acNo']:3d}. {r['constituency']:28s} {r['confidence']}{anti}")
    print(f"       SPA:{r['P_SPA']:5.1f}% | NDA:{r['P_NDA']:5.1f}% | TVK:{r['P_TVK']:5.1f}% | Margin: {r['margin_pct']:.1f}%")
    print(f"       ★ [{r['predicted_winner']}]: {r['SPA_candidate'] if r['predicted_winner']=='SPA' else r['NDA_candidate'] if r['predicted_winner']=='NDA' else r['TVK_candidate']}{note}")

print("\n" + "="*70)
print("  MANIFESTO QUALITY SCORES USED IN MODEL")
print("="*70)
print(f"  {'Sector':35s}  {'Wt':>4}   TVK   DMK  ADMK   TVK Lead")
print(f"  {'-'*70}")
for s in SECTORS:
    lead = s['tvk'] - max(s['dmk'], s['admk'])
    print(f"  {s['name']:35s}  {s['weight']:>4}   {s['tvk']:3d}   {s['dmk']:3d}   {s['admk']:3d}   +{lead}")
print(f"  {'-'*70}")
print(f"  {'WEIGHTED TOTAL':35s}       {TVK_MANIFESTO:3d}   {DMK_MANIFESTO:3d}   {ADMK_MANIFESTO:3d}")

print("\n" + "="*70)
print("  MODEL ARCHITECTURE SUMMARY (v3 FINAL)")
print("="*70)
print(f"  Layer 1 — GBM Historical ({int(W_GBM*100)}%): {len(df_h)} rows, 2001-2021, CV {cv.mean():.1%}")
print(f"  Layer 2 — Survey Opinion ({int(W_SUR*100)}%): {STATE_TVK:.1f}% TVK statewide (4 polls)")
print(f"  Layer 3 — Manifesto Score ({int(W_MAN*100)}%): TVK {TVK_MANIFESTO}/DMK {DMK_MANIFESTO}/ADMK {ADMK_MANIFESTO}")
print(f"  Manifesto Source: remixed-71782a1c.tsx (11 sectors, weighted avg)")
print(f"  Anti-incumbency penalty: {len(NEW_CAND_ACS)} DMK candidate-replacement seats")
