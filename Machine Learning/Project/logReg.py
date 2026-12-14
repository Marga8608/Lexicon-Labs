from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
)

DATA = Path(__file__).parent 
train_df = pd.read_csv(DATA / "train.csv") 
test_df = pd.read_csv(DATA / "test.csv")
x_train = train_df.drop(columns="outcome")
y_train = train_df["outcome"]
x_test = test_df.drop(columns="outcome")
y_test = test_df["outcome"]

scaler = StandardScaler().set_output(transform="pandas")
X_train_scaled = scaler.fit_transform(x_train)
X_test_scaled = scaler.transform(x_test)

model = LogisticRegression()

# LogisticRegression training phase
model.fit(X_train_scaled, y_train)

# Testing phase
y_pred = model.predict(X_test_scaled)

# Predicted probability of class 1 (diabetes) for each test patient
y_prob = model.predict_proba(X_test_scaled)[:, 1]

tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()
print(f"Correct no: {tn} | False alarms: {fp} | Missed diabetes: {fn} | Caught diabetes: {tp}")

print(f"Accuracy : {accuracy_score(y_test, y_pred):.3f}")
print(f"Recall   : {recall_score(y_test, y_pred):.3f}")
print(f"Precision: {precision_score(y_test, y_pred):.3f}")

weights = pd.Series(model.coef_[0], index=X_train_scaled.columns).sort_values(ascending=False)
print("\nFeature weights:")
print(weights.round(3))