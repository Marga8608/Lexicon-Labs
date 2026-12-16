from pathlib import Path
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from sklearn.inspection import permutation_importance
from sklearn.ensemble import RandomForestClassifier

DATA = Path(__file__).parent
train_df = pd.read_csv(DATA / "train.csv")
test_df = pd.read_csv(DATA / "test.csv")

x_train = train_df.drop(columns="outcome")
y_train = train_df["outcome"]
x_test = test_df.drop(columns="outcome")
y_test = test_df["outcome"]

models = {
    "Dummy (Most Frequent)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": make_pipeline(
        StandardScaler(), 
        LogisticRegression(random_state=42)),
    "Logistic Regression (balanced)": make_pipeline(
        StandardScaler(), 
        LogisticRegression(random_state=42, class_weight="balanced")),
    "k-NN (k=7)": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
    "Decision Tree (depth=4)": DecisionTreeClassifier(max_depth=4, random_state=42),
    "Neural Net (MLP)": make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(8), max_iter=1000, random_state=42),
    ),
    "Random Forest (100 trees, depth=3)": RandomForestClassifier(
        n_estimators=100,
        max_depth=3,
        random_state=42,
        max_features=0.8,
        class_weight="balanced",
        min_samples_leaf=5,     
    ),
}

# --- Results ---
results = []
for name, model in models.items():
    model.fit(x_train, y_train)
    train_pred = model.predict(x_train)
    test_pred = model.predict(x_test)

    tn, fp, fn, tp = confusion_matrix(y_test, test_pred).ravel()

    results.append({
        "Model": name,
        "Train Acc": accuracy_score(y_train, train_pred),
        "Test Acc": accuracy_score(y_test, test_pred),
        "Recall (Class 1)": recall_score(y_test, test_pred, zero_division=0),
        "TN (0->0)": tn,
        "FP (0->1)": fp,
        "FN (1->0)": fn,
        "TP (1->1)": tp,
    })

results_df = pd.DataFrame(results).round(3)
print(results_df.to_string(index=False))

# --- Statistics ---
lr = models["Logistic Regression"].named_steps["logisticregression"]
print("\nLogistic Regression Coefficients:")
print(pd.Series(lr.coef_[0], index=x_train.columns).sort_values(ascending=False).round(3))

print("\nDecision Tree Rules:")
print(export_text(models["Decision Tree (depth=4)"], feature_names=list(x_train.columns), max_depth=2))

for name in ["k-NN (k=7)", "Neural Net (MLP)"]:
    perm = permutation_importance(
        models[name], x_test, y_test, n_repeats=10, random_state=42
    )
    imp = pd.Series(perm.importances_mean, index=x_train.columns).sort_values(ascending=False)
    print(f"\nPermutation Importance ({name}):")
    print(imp.round(3))

rf = models["Random Forest (100 trees, depth=3)"]
rf_imp = pd.Series(rf.feature_importances_, index=x_train.columns).sort_values(ascending=False)
print("\nRandom Forest Feature Importances:")
print(rf_imp.round(3))

error_profiles = []
for name, model in models.items():
    preds = model.predict(x_test)
    for err_label, mask in [
        ("False Positive", (y_test == 0) & (preds == 1)),
        ("False Negative", (y_test == 1) & (preds == 0)),
    ]:
        subset = x_test[mask]
        if len(subset) > 0:
            row = {"Model": name, "Error Type": err_label, "Count": len(subset)}
            row.update(subset.mean().round(1).to_dict())
            error_profiles.append(row)

error_summary_df = pd.DataFrame(error_profiles)
print(error_summary_df.to_string(index=False))

all_errors = []

for name, model in models.items():
    if isinstance(model, DummyClassifier):
        continue
    preds = model.predict(x_test)
    errors = x_test[preds != y_test].copy()
    errors["patient_id"] = errors.index
    errors["model"] = name
    errors["actual"] = y_test[preds != y_test]
    errors["predicted"] = preds[preds != y_test]
    errors["error_type"] = errors["predicted"].map({1: "False Positive", 0: "False Negative"})
    errors = errors.sort_values(by="glucose", ascending=False)
    all_errors.append(errors)

errors_df = pd.concat(all_errors, ignore_index=True)

# Put identifying columns first
meta_cols = ["patient_id", "model", "error_type", "actual", "predicted"]
feature_cols = [c for c in x_test.columns]
errors_df = errors_df[ feature_cols + meta_cols]


errors_df.to_csv("model_errors.csv", index=False)
print(f"Saved {len(errors_df)} error rows to model_errors.csv")