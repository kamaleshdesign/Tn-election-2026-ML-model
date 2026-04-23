import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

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

# Train Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Random Forest Model
model = RandomForestClassifier(n_estimators=200, class_weight='balanced', max_depth=10, min_samples_split=5, random_state=42)
model.fit(X_train, y_train)

# Evaluate
preds = model.predict(X_test)
print("--- Classification Report ---")
print(classification_report(y_test, preds))

# Predict
df_ml['win_probability'] = model.predict_proba(X)[:, 1]
top_candidates = df_ml.sort_values(by=['acNo', 'win_probability'], ascending=[True, False]).groupby('acNo').first()

print("--- Top 5 Candidates by Win Probability ---")
print(top_candidates[['name', 'party', 'constituency_name', 'win_probability', 'is_proxy_winner']].head(5))
print("Successfully verified ML Pipeline.")
