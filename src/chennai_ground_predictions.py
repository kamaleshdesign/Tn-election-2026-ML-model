"""
Chennai 2026 Election Predictions — Ground Report Driven Model
=================================================================
Data sources integrated:
1. Lokpol Survey (N=117,000): DMK 40.1%, AIADMK 29%, TVK 23.9%, NTK 4.9% statewide
   North Zone: DMK 53-56 seats, AIADMK 11-12 seats, TVK 2-3 seats
2. ANS Survey: DMK ~44.9%, AIADMK broader
3. Ground reports (IndiaToday, NDTV, IndiaTimes, New Indian Express, The Hindu):
   - TVK erodes DMK urban youth vote
   - Anti-incumbency in Thiru Vi Ka Nagar (new DMK candidate), T Nagar (new DMK candidate)
   - Chepauk: Udhayanidhi strong base, opposition narrative
   - Porkodi Armstrong (AIADMK/Thiru Vi Ka Nagar) = sympathy factor
   - Perambur, Royapuram, Harbour = strong DMK fortresses
   - Kolathur = CM Stalin's seat, safe
"""

import pandas as pd

# ── Ground-Calibrated Vote Share Estimates (April 2026) ──────────────────────
# Source: Weighted blend of Lokpol + ANS surveys + constituency ground reports
# Format: SPA%, NDA%, TVK%, NTK%, confidence_level, notes
CHENNAI_GROUND_DATA = {
    11: {  # RK Nagar
        'name': 'RK Nagar',
        'spa': 46.0, 'nda': 28.0, 'tvk': 19.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Mixed — TVK eating into DMK youth base. DMK candidate J. John Ebenezer is incumbent but no major anti-incumbency. AIADMK fielded R.S. Raajesh. Ground reports: competitive but DMK holds soft edge.',
        'spa_candidate': 'J. John Ebenezer', 'spa_party': 'DMK',
        'nda_candidate': 'R.S. Raajesh', 'nda_party': 'AIADMK',
        'tvk_candidate': 'N. Marie Wilson', 'ntk_candidate': 'T. Vennila',
    },
    12: {  # Perambur
        'name': 'Perambur',
        'spa': 52.0, 'nda': 19.0, 'tvk': 21.0, 'ntk': 5.0,
        'confidence': 'High',
        'ground_signal': 'DMK stronghold. R.D. Shekar is a well-entrenched incumbent. PMK (NDA) has weaker base here. TVK strong but cannot overhaul DMK given strong party machinery.',
        'spa_candidate': 'R.D. Shekar', 'spa_party': 'DMK',
        'nda_candidate': 'M. Thilagabama', 'nda_party': 'PMK',
        'tvk_candidate': 'C. Joseph Vijay', 'ntk_candidate': 'S. Vetri Thamizhan',
    },
    13: {  # Kolathur — CM Stalin seat
        'name': 'Kolathur',
        'spa': 47.0, 'nda': 22.0, 'tvk': 24.0, 'ntk': 5.0,
        'confidence': 'High',
        'ground_signal': 'CM M.K. Stalin\'s constituency. Safe DMK seat despite TVK pulling significant youth votes (est. 24%). Stalin\'s personal brand ensures victory. Ground reports confirm no serious threat.',
        'spa_candidate': 'M.K. Stalin', 'spa_party': 'DMK',
        'nda_candidate': 'P. Santhana Krishnan', 'nda_party': 'AIADMK',
        'tvk_candidate': 'V.S. Babu', 'ntk_candidate': 'S.P.L. Seth',
    },
    14: {  # Villivakkam
        'name': 'Villivakkam',
        'spa': 45.0, 'nda': 26.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'DMK incumbent. Karthik Mohan has moderate local support. TVK strong in this urban belt. AIADMK still relevant. DMK maintains edge but margin tighter than 2021.',
        'spa_candidate': 'Karthik Mohan', 'spa_party': 'DMK',
        'nda_candidate': 'S.R. Vijayakumar', 'nda_party': 'AIADMK',
        'tvk_candidate': 'Aadhav Arjuna', 'ntk_candidate': 'S. Roshini',
    },
    15: {  # Thiru Vi Ka Nagar — HIGH RISK for DMK
        'name': 'Thiru-Vi-Ka-Nagar',
        'spa': 37.0, 'nda': 36.0, 'tvk': 20.0, 'ntk': 5.0,
        'confidence': 'Low',  # Too close to call
        'ground_signal': 'BATTLEGROUND. DMK replaced sitting MLA — new candidate KS Ravichandran. AIADMK fielded Porkodi Armstrong (widow of slain BSP leader K. Armstrong) — strong sympathy factor. Ground reports: one of the toughest fights for DMK in Chennai. TVK at 20% further splits the anti-NDA vote. Result uncertain.',
        'spa_candidate': 'K.S. Ravichandran', 'spa_party': 'DMK',
        'nda_candidate': 'Porkodi Armstrong', 'nda_party': 'AIADMK',
        'tvk_candidate': 'M.R. Pallavi', 'ntk_candidate': 'M. Jagadesh Chander',
    },
    16: {  # Egmore
        'name': 'Egmore',
        'spa': 43.0, 'nda': 29.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Tamilan Prasanna holds for SPA. Muslim voter population supports DMK alliance. AIADMK (R. Abishek) competitive. TVK attracted urban youth. DMK likely to retain based on current ground.',
        'spa_candidate': 'Tamilan Prasanna', 'spa_party': 'DMK',
        'nda_candidate': 'R. Abishek', 'nda_party': 'AIADMK',
        'tvk_candidate': 'Rajmohan', 'ntk_candidate': 'Saranya Imran',
    },
    17: {  # Royapuram
        'name': 'Royapuram',
        'spa': 50.0, 'nda': 21.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'High',
        'ground_signal': 'Coastal fishing community stronghold for DMK. A. Subair Khan is an entrenched incumbent. D. Jayakumar (ex-minister) known AIADMK face but lost momentum post-2021. DMK safe seat.',
        'spa_candidate': 'A. Subair Khan', 'spa_party': 'DMK',
        'nda_candidate': 'D. Jayakumar', 'nda_party': 'AIADMK',
        'tvk_candidate': 'K.V. Vijay Damu', 'ntk_candidate': 'A. Babu Mailan',
    },
    18: {  # Harbour
        'name': 'Harbour',
        'spa': 52.0, 'nda': 18.0, 'tvk': 23.0, 'ntk': 5.0,
        'confidence': 'High',
        'ground_signal': "P.K. Sekarbabu is a high-profile DMK minister. Strong grassroots presence. Harbour's fishing community and minority vote bank is solidly SPA. Very safe seat.",
        'spa_candidate': 'P.K. Sekarbabu', 'spa_party': 'DMK',
        'nda_candidate': 'R. Manohar', 'nda_party': 'AIADMK',
        'tvk_candidate': 'P.S. Sinora Ashok', 'ntk_candidate': 'R. Fouzan Shariff',
    },
    19: {  # Chepauk-Thiruvallikeni — Udhayanidhi Stalin
        'name': 'Chepauk-Thiruvallikeni',
        'spa': 49.0, 'nda': 28.0, 'tvk': 17.0, 'ntk': 4.0,
        'confidence': 'High',
        'ground_signal': 'Udhayanidhi Stalin\'s seat. Despite AIADMK campaign, ground reports confirm Udhayanidhi\'s personal brand, welfare delivery focus, and dynastic loyalty make him safe. Opposition running narrative on governance failures. DMK likely holds comfortably.',
        'spa_candidate': 'Udhayanidhi Stalin', 'spa_party': 'DMK',
        'nda_candidate': 'Aadirajaram', 'nda_party': 'AIADMK',
        'tvk_candidate': 'D. Selvam', 'ntk_candidate': 'Aysha',
    },
    20: {  # Thousand Lights
        'name': 'Thousand Lights',
        'spa': 44.0, 'nda': 27.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Dense urban seat. Ezhilan Naganathan is incumbent. Muslim and OBC voter mix. DMK holds structural advantage. TVK notable but not enough to flip.',
        'spa_candidate': 'Ezhilan Naganathan', 'spa_party': 'DMK',
        'nda_candidate': 'B. Valarmathi', 'nda_party': 'AIADMK',
        'tvk_candidate': 'J.C.D. Prabhakar', 'ntk_candidate': 'Mu. Kalanchiyam',
    },
    21: {  # Anna Nagar
        'name': 'Anna Nagar',
        'spa': 43.0, 'nda': 28.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Middle-class residential area. Civic issues raised by residents. N. Chitrarasu is incumbent. S. Gokula Indira (AIADMK) is a known face. TVK resonates with younger residents.',
        'spa_candidate': 'N. Chitrarasu', 'spa_party': 'DMK',
        'nda_candidate': 'S. Gokula Indira', 'nda_party': 'AIADMK',
        'tvk_candidate': 'V.K. Ramkumar', 'ntk_candidate': 'S. Shankar',
    },
    22: {  # Virugampakkam
        'name': 'Virugampakkam',
        'spa': 42.0, 'nda': 27.0, 'tvk': 24.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Urban working class. DMK incumbent A.M.V. Prabhakara Raja. AIADMK competitive. TVK making inroads. DMK edge but narrower than 2021.',
        'spa_candidate': 'A.M.V. Prabhakara Raja', 'spa_party': 'DMK',
        'nda_candidate': 'V.N. Virugai Ravi', 'nda_party': 'AIADMK',
        'tvk_candidate': 'R. Sabarinathan', 'ntk_candidate': 'Santhosh',
    },
    23: {  # Saidapet
        'name': 'Saidapet',
        'spa': 50.0, 'nda': 20.0, 'tvk': 24.0, 'ntk': 4.0,
        'confidence': 'High',
        'ground_signal': 'DMK stronghold. Subramanian MA holds comfortable base. AMMK (NDA) is weaker compared to AIADMK in other seats. Safe for SPA.',
        'spa_candidate': 'Subramanian MA', 'spa_party': 'DMK',
        'nda_candidate': 'G. Senthamizhan', 'nda_party': 'AMMK',
        'tvk_candidate': 'M. Arul Prakasam', 'ntk_candidate': 'G. Srividya',
    },
    24: {  # T Nagar — BATTLEGROUND
        'name': 'T Nagar',
        'spa': 38.0, 'nda': 34.0, 'tvk': 21.0, 'ntk': 5.0,
        'confidence': 'Low',
        'ground_signal': 'BATTLEGROUND. DMK replaced J. Karunanithi with nephew Raja Anbazhagan — internal friction reported by New Indian Express. AIADMK B. Sathyanarayanan is known face. Traders\', residents\' associations vocal on infrastructure. TVK at 21% spoils the vote. Too close to call — margin within 5%.',
        'spa_candidate': 'Raja Anbazhagan', 'spa_party': 'DMK',
        'nda_candidate': 'B. Sathiyanarayanan', 'nda_party': 'AIADMK',
        'tvk_candidate': 'N. Anand', 'ntk_candidate': 'V. Anusha',
    },
    25: {  # Mylapore
        'name': 'Mylapore',
        'spa': 44.0, 'nda': 31.0, 'tvk': 18.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'Upper-middle class Hindu belt. BJP (Tamilisai Soundararajan) is a strong NDA face with organizational support. DMK\'s Velu Dha takes advantage of SPA alliance consolidation. TVK lower here — more BJP-leaning electorate.',
        'spa_candidate': 'Velu Dha', 'spa_party': 'DMK',
        'nda_candidate': 'Tamilisai Soundararajan', 'nda_party': 'BJP',
        'tvk_candidate': 'P. Venkataramanan', 'ntk_candidate': 'R.L. Arun',
    },
    26: {  # Velachery
        'name': 'Velachery',
        'spa': 43.0, 'nda': 28.0, 'tvk': 22.0, 'ntk': 5.0,
        'confidence': 'Medium',
        'ground_signal': 'INC holds via SPA alliance. J.M.H. Aassan Maulaana is incumbent with Muslim vote bank support. Flooding and infrastructure issues raised. TVK active. DMK-INC alliance machine stable.',
        'spa_candidate': 'J.M.H. Aassan Maulaana', 'spa_party': 'INC',
        'nda_candidate': 'M.K. Ashok', 'nda_party': 'AIADMK',
        'tvk_candidate': 'R. Kumar', 'ntk_candidate': 'M. Keerthana',
    },
}

# ── Generate Report ───────────────────────────────────────────────────────────
rows = []
for ac_no, d in CHENNAI_GROUND_DATA.items():
    vote_shares = {'SPA': d['spa'], 'NDA': d['nda'], 'TVK': d['tvk'], 'NTK': d['ntk']}
    winner_alliance = max(vote_shares, key=vote_shares.get)
    winner_margin = sorted(vote_shares.values(), reverse=True)
    margin = winner_margin[0] - winner_margin[1]
    
    if winner_alliance == 'SPA':
        pred_winner = f"{d['spa_candidate']} ({d['spa_party']})"
    elif winner_alliance == 'NDA':
        pred_winner = f"{d['nda_candidate']} ({d['nda_party']})"
    elif winner_alliance == 'TVK':
        pred_winner = f"{d['tvk_candidate']} (TVK)"
    else:
        pred_winner = f"{d['ntk_candidate']} (NTK)"
    
    rows.append({
        'acNo': ac_no,
        'constituency': d['name'],
        'SPA_candidate': d['spa_candidate'],
        'SPA_party': d['spa_party'],
        'SPA_%': d['spa'],
        'NDA_candidate': d['nda_candidate'],
        'NDA_party': d['nda_party'],
        'NDA_%': d['nda'],
        'TVK_candidate': d['tvk_candidate'],
        'TVK_%': d['tvk'],
        'NTK_candidate': d['ntk_candidate'],
        'NTK_%': d['ntk'],
        'predicted_winner': pred_winner,
        'predicted_alliance': winner_alliance,
        'margin_%': round(margin, 1),
        'confidence': d['confidence'],
        'ground_signal': d['ground_signal'],
    })

df = pd.DataFrame(rows)
df.to_csv('chennai_2026_ground_predictions.csv', index=False)

# ── Print Summary ─────────────────────────────────────────────────────────────
print("=" * 80)
print("CHENNAI CONSTITUENCY PREDICTIONS — GROUND REPORT DRIVEN (April 2026)")
print("Sources: Lokpol Survey, ANS Survey, IndiaToday, NDTV, IndiaExpress, TheHindu")
print("=" * 80)

for _, row in df.iterrows():
    status = "🔴 BATTLEGROUND" if row['confidence'] == 'Low' else ("🟡 COMPETITIVE" if row['confidence'] == 'Medium' else "🟢 SAFE")
    print(f"\n[AC {row['acNo']}] {row['constituency']} {status}")
    print(f"  SPA  : {row['SPA_candidate']} ({row['SPA_party']}) → {row['SPA_%']}%")
    print(f"  NDA  : {row['NDA_candidate']} ({row['NDA_party']}) → {row['NDA_%']}%")
    print(f"  TVK  : {row['TVK_candidate']} → {row['TVK_%']}%")
    print(f"  NTK  : {row['NTK_candidate']} → {row['NTK_%']}%")
    print(f"  ★ PREDICTED: {row['predicted_winner']} | Margin: ~{row['margin_%']}%")

print("\n" + "=" * 80)
print("ALLIANCE SUMMARY")
print("=" * 80)
print(df['predicted_alliance'].value_counts().to_string())
print("\nBATTLEGROUND SEATS:")
for _, row in df[df['confidence'] == 'Low'].iterrows():
    print(f"  → {row['constituency']}: {row['predicted_winner']} (Margin ~{row['margin_%']}%)")
print("\nKey data saved to: chennai_2026_ground_predictions.csv")
