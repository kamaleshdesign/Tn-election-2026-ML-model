import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Load data
df_ml = pd.read_csv('../data/tn_elections_2026_data.csv')

# Handle missing values
df_ml['age'] = df_ml['age'].fillna(df_ml['age'].median())
df_ml['criminal'] = df_ml['criminal'].fillna(0)
df_ml['incumbent'] = df_ml['incumbent'].fillna(False).astype(int)

# Create Proxy Target
df_ml['is_proxy_winner'] = (df_ml['party'] == df_ml['prevWinner']).astype(int)

# Categorical mapping & Feature engineering
le = LabelEncoder()
cat_cols = ['alliance', 'party', 'gender', 'category', 'district']
for col in cat_cols:
    df_ml[col] = df_ml[col].fillna('Unknown')
    df_ml[f'{col}_encoded'] = le.fit_transform(df_ml[col])
    
df_ml['electors'] = df_ml['electors'].fillna(0)

# Extract Features
features = ['age', 'criminal', 'incumbent', 'electors', 'alliance_encoded', 'party_encoded', 'gender_encoded', 'category_encoded']
X = df_ml[features]
y = df_ml['is_proxy_winner']

# Train Random Forest Model
model = RandomForestClassifier(n_estimators=200, class_weight='balanced', max_depth=10, min_samples_split=5, random_state=42)
model.fit(X, y)

# Predict Probability
df_ml['win_probability'] = model.predict_proba(X)[:, 1]

# Sort all candidates by win_probability per constituency
df_predictions = df_ml.sort_values(by=['acNo', 'win_probability'], ascending=[True, False])

# Export all probabilities to CSV
df_predictions[['acNo', 'constituency_name', 'name', 'party', 'alliance', 'win_probability']].to_csv('../results/tn_elections_2026_predictions.csv', index=False)
print("Complete predictions saved to ../results/tn_elections_2026_predictions.csv")

# Get Top Candidates
top_candidates = df_predictions.groupby('acNo').first().reset_index()

# For artifact preview, let's just dump top 20 constituencies to a markdown file
with open('../results/predictions_preview.md', 'w') as f:
    f.write("| Constituency | Candidate | Party | Win Probability |\n")
    f.write("|---|---|---|---|\n")
    for _, row in top_candidates.head(20).iterrows():
        name = row['name']
        party = row['party']
        const = row['constituency_name']
        prob = row['win_probability']
        f.write(f"| {const} | {name} | {party} | {prob:.2%} |\n")
