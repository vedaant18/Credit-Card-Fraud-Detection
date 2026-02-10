"""
Credit Card Fraud Detection Analysis - Standalone Script
Run this directly with: python fraud_analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve, f1_score, accuracy_score
import warnings
warnings.filterwarnings('ignore')

# We'll use class_weight='balanced' instead of SMOTE
# This is built into scikit-learn and handles imbalanced data well
print("ℹ️  Using class_weight='balanced' for handling imbalanced data\n")

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)

print("="*80)
print("CREDIT CARD FRAUD DETECTION ANALYSIS")
print("="*80)

# 1. LOAD DATA
print("\n1. Loading data...")
df = pd.read_csv('credit_card_fraud_10k.csv')
print(f"   ✓ Loaded {len(df):,} transactions")
print(f"   ✓ Features: {len(df.columns)}")

# 2. BASIC ANALYSIS
print("\n2. Dataset Overview:")
print("-"*80)
fraud_count = df['is_fraud'].sum()
legit_count = len(df) - fraud_count
fraud_rate = (fraud_count / len(df)) * 100

print(f"   Legitimate transactions: {legit_count:,} ({100-fraud_rate:.2f}%)")
print(f"   Fraudulent transactions: {fraud_count:,} ({fraud_rate:.2f}%)")
print(f"   Class imbalance ratio: 1:{legit_count/fraud_count:.1f}")

# 3. FEATURE ANALYSIS
print("\n3. Key Fraud Patterns:")
print("-"*80)

# Device trust score
fraud_device = df[df['is_fraud']==1]['device_trust_score'].mean()
legit_device = df[df['is_fraud']==0]['device_trust_score'].mean()
print(f"   Device Trust Score:")
print(f"     - Fraud avg: {fraud_device:.2f}")
print(f"     - Legit avg: {legit_device:.2f}")
print(f"     - Difference: {abs(fraud_device-legit_device):.2f} points lower for fraud")

# Foreign transactions
foreign_fraud_rate = df[df['foreign_transaction']==1]['is_fraud'].mean() * 100
domestic_fraud_rate = df[df['foreign_transaction']==0]['is_fraud'].mean() * 100
print(f"\n   Foreign Transactions:")
print(f"     - Foreign fraud rate: {foreign_fraud_rate:.2f}%")
print(f"     - Domestic fraud rate: {domestic_fraud_rate:.2f}%")
if foreign_fraud_rate > domestic_fraud_rate:
    print(f"     - Foreign transactions {foreign_fraud_rate/domestic_fraud_rate:.1f}x more likely to be fraud")

# Location mismatch
mismatch_fraud_rate = df[df['location_mismatch']==1]['is_fraud'].mean() * 100
match_fraud_rate = df[df['location_mismatch']==0]['is_fraud'].mean() * 100
print(f"\n   Location Mismatch:")
print(f"     - With mismatch: {mismatch_fraud_rate:.2f}% fraud rate")
print(f"     - Without mismatch: {match_fraud_rate:.2f}% fraud rate")

# 4. DATA PREPROCESSING
print("\n4. Preprocessing data...")
X = df.drop(['transaction_id', 'is_fraud'], axis=1)
y = df['is_fraud']

# Encode categorical variable
le = LabelEncoder()
X['merchant_category'] = le.fit_transform(X['merchant_category'])

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"   ✓ Training set: {X_train.shape[0]:,} samples")
print(f"   ✓ Test set: {X_test.shape[0]:,} samples")
print("   ✓ Will use class_weight='balanced' in models")

# 5. TRAIN MODELS
print("\n5. Training Machine Learning Models...")
print("-"*80)

models = {
    'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced'),
    'Decision Tree': DecisionTreeClassifier(random_state=42, max_depth=10, class_weight='balanced'),
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, max_depth=15, class_weight='balanced'),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42, max_depth=5)
}

results = {}

for name, model in models.items():
    print(f"\n   Training {name}...")
    
    # Train
    model.fit(X_train_scaled, y_train)
    
    # Predict
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    # Metrics
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    results[name] = {
        'model': model,
        'accuracy': accuracy,
        'f1_score': f1,
        'roc_auc': roc_auc,
        'y_pred': y_pred
    }
    
    print(f"     Accuracy:  {accuracy:.4f}")
    print(f"     F1-Score:  {f1:.4f}")
    print(f"     ROC-AUC:   {roc_auc:.4f}")

# 6. MODEL COMPARISON
print("\n" + "="*80)
print("6. MODEL PERFORMANCE COMPARISON")
print("="*80)

comparison_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Accuracy': [results[m]['accuracy'] for m in results.keys()],
    'F1-Score': [results[m]['f1_score'] for m in results.keys()],
    'ROC-AUC': [results[m]['roc_auc'] for m in results.keys()]
})

comparison_df = comparison_df.sort_values('F1-Score', ascending=False)
print("\n" + comparison_df.to_string(index=False))

# 7. BEST MODEL
best_model_name = max(results.keys(), key=lambda x: results[x]['f1_score'])
print(f"\n🏆 BEST MODEL: {best_model_name}")
print(f"   F1-Score: {results[best_model_name]['f1_score']:.4f}")

# Confusion matrix for best model
cm = confusion_matrix(y_test, results[best_model_name]['y_pred'])
print(f"\n   Confusion Matrix:")
print(f"     True Negatives:  {cm[0][0]:,}")
print(f"     False Positives: {cm[0][1]:,}")
print(f"     False Negatives: {cm[1][0]:,}")
print(f"     True Positives:  {cm[1][1]:,}")

# 8. FEATURE IMPORTANCE
print("\n" + "="*80)
print("7. FEATURE IMPORTANCE (Random Forest)")
print("="*80)

if 'Random Forest' in results:
    rf_model = results['Random Forest']['model']
    feature_importance = pd.DataFrame({
        'Feature': X.columns,
        'Importance': rf_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print("\n" + feature_importance.to_string(index=False))

# 9. RECOMMENDATIONS
print("\n" + "="*80)
print("8. KEY RECOMMENDATIONS")
print("="*80)

print("\n📊 HIGH-RISK INDICATORS:")
print("   • Low device trust scores (< 40)")
print("   • Foreign transactions")
print("   • Location mismatches")
print("   • High transaction velocity (> 5 in 24h)")

print("\n🤖 DEPLOYMENT:")
print(f"   • Deploy {best_model_name} for real-time fraud detection")
print(f"   • Expected performance: {results[best_model_name]['f1_score']:.1%} F1-Score")

print("\n🔄 CONTINUOUS IMPROVEMENT:")
print("   • Retrain models monthly with new data")
print("   • Monitor false positive/negative rates")
print("   • Update risk thresholds based on business needs")

print("\n" + "="*80)
print("✅ ANALYSIS COMPLETE!")
print("="*80)

# Save results
print("\nSaving results to fraud_analysis_results.txt...")
with open('fraud_analysis_results.txt', 'w') as f:
    f.write("CREDIT CARD FRAUD DETECTION - ANALYSIS RESULTS\n")
    f.write("="*80 + "\n\n")
    f.write(f"Dataset: {len(df):,} transactions\n")
    f.write(f"Fraud Rate: {fraud_rate:.2f}%\n\n")
    f.write("MODEL PERFORMANCE:\n")
    f.write(comparison_df.to_string(index=False))
    f.write(f"\n\nBest Model: {best_model_name}\n")
    f.write(f"F1-Score: {results[best_model_name]['f1_score']:.4f}\n")

print("✓ Results saved to fraud_analysis_results.txt")
print("\nDone! 🎉")
