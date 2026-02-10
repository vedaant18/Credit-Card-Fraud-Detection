# Credit Card Fraud Detection Analysis - Simple Script
# This version works WITHOUT imbalanced-learn library

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, f1_score, accuracy_score
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("CREDIT CARD FRAUD DETECTION - QUICK ANALYSIS")
print("="*80)

# Load data
print("\n📊 Loading data...")
df = pd.read_csv('credit_card_fraud_10k.csv')
print(f"✓ Loaded {len(df):,} transactions")

# Basic stats
fraud_rate = df['is_fraud'].mean() * 100
print(f"✓ Fraud rate: {fraud_rate:.2f}%")

# Prepare data
print("\n🔧 Preprocessing...")
X = df.drop(['transaction_id', 'is_fraud'], axis=1)
y = df['is_fraud']

# Encode categorical
le = LabelEncoder()
X['merchant_category'] = le.fit_transform(X['merchant_category'])

# Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Scale
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"✓ Training set: {len(X_train):,} samples")
print(f"✓ Test set: {len(X_test):,} samples")

# Train models with class_weight='balanced'
print("\n🤖 Training models...")
models = {
    'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced'),
    'Decision Tree': DecisionTreeClassifier(random_state=42, max_depth=10, class_weight='balanced'),
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, max_depth=15, class_weight='balanced'),
}

results = {}
for name, model in models.items():
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    results[name] = {
        'accuracy': accuracy_score(y_test, y_pred),
        'f1_score': f1_score(y_test, y_pred),
        'roc_auc': roc_auc_score(y_test, y_pred_proba)
    }
    print(f"  ✓ {name}: F1={results[name]['f1_score']:.3f}, AUC={results[name]['roc_auc']:.3f}")

# Best model
best_model = max(results, key=lambda x: results[x]['f1_score'])
print(f"\n🏆 Best Model: {best_model}")
print(f"   F1-Score: {results[best_model]['f1_score']:.4f}")
print(f"   ROC-AUC: {results[best_model]['roc_auc']:.4f}")

print("\n" + "="*80)
print("✅ ANALYSIS COMPLETE!")
print("="*80)
print("\nFor full analysis with visualizations, open fraud_detection_analysis.ipynb")
print("(Make sure to select Python 3.14.2 kernel in Jupyter/VS Code)")
