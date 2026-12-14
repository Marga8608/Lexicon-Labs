from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

DATA = Path(__file__).parent # the folder this .py file is in
df = pd.read_csv(DATA / "diabetes.csv") 

print("-------------------------Data Analysis:-------------------------")
print(f"Unique values in outcome: {df['outcome'].nunique()}")
print("-------------------------Number of zeros in each column:-------------------------")
print((df == 0).sum())

cols_with_invalid_zeros = [
    "glucose",
    "blood_pressure",
    "skin_thickness",
    "insulin",
    "bmi",
]

df[cols_with_invalid_zeros] = df[cols_with_invalid_zeros].replace(0, np.nan)

print("-------------------------Number of NaN in each column:-------------------------")
print(df.isna().sum())
print("-------------------------Statistics per column:-------------------------")
print(df.agg(["min", "max", "mean", "median", "std"]).round(2))
print("-------------------------Extreme values (blood_pressure):-------------------------")
print(df[df["blood_pressure"] < 50].sort_values("blood_pressure"))
print("-------------------------Extreme values (skin_thickness):-------------------------")
print(df[df["skin_thickness"] < 15].sort_values("skin_thickness"))
print(df[df["skin_thickness"] > 50].sort_values("skin_thickness"))
print("-------------------------Extreme values (insulin):-------------------------")
print(df[df["insulin"] > 500].sort_values("insulin"))
print("-------------------------Extreme values (bmi):-------------------------")
print(df[df["bmi"] > 50].sort_values("bmi"))
print("-------------------------Extreme values (pregnancies):-------------------------")
print(df[df["pregnancies"] > 12].sort_values("pregnancies"))

df["skin_thickness"] = df["skin_thickness"].replace(99.0, np.nan)

valid = df[["bmi", "skin_thickness", "outcome"]].dropna()

slope, intercept, r_value, p_value, std_err = stats.linregress(
    valid["bmi"], valid["skin_thickness"]
)
print(f"Slope: {slope:.2f} mm per BMI unit | Intercept: {intercept:.2f}")
print(f"Pearson r: {r_value:.3f} | R²: {r_value**2:.3f} | p-value: {p_value:.2e}")

# Check which rows deviate furthest from the line
valid["predicted_skin"] = intercept + slope * valid["bmi"]
valid["residual"] = valid["skin_thickness"] - valid["predicted_skin"]
print("\nLargest deviations from the regression line:")
print(valid.reindex(valid["residual"].abs().nlargest(5).index))

# Scatter plot with regression line (usable directly in Step 3)
fig, ax = plt.subplots(figsize=(7, 5))
for label, group in valid.groupby("outcome"):
    ax.scatter(
        group["bmi"],
        group["skin_thickness"],
        alpha=0.6,
        label=f"Outcome = {label}",
    )

x_vals = np.linspace(valid["bmi"].min(), valid["bmi"].max(), 100)
ax.plot(x_vals, intercept + slope * x_vals, color="black", linestyle="--", label=f"Fit (r = {r_value:.2f})")
ax.set_title("Triceps Skin Thickness vs. BMI by Diabetes Outcome")
ax.set_xlabel("BMI (kg/m²)")
ax.set_ylabel("Triceps Skin Thickness (mm)")
ax.legend()
plt.tight_layout()


bmi_by_missing = df.groupby(df["skin_thickness"].isna())["bmi"].agg(
    ["count", "mean", "median", "std", "min", "max"]
).round(2)
bmi_by_missing.index = ["Recorded (not NaN)", "Missing (NaN)"]
print(bmi_by_missing)

# 2. Compare the distribution shapes visually
recorded_bmi = df.loc[df["skin_thickness"].notna(), "bmi"].dropna()
missing_bmi = df.loc[df["skin_thickness"].isna(), "bmi"].dropna()

fig, axes = plt.subplots(1, 2, figsize=(11, 4))

# Normalized histograms (density=True adjusts for the different group sizes)
axes[0].hist(recorded_bmi, bins=20, density=True, alpha=0.6, label="Skin thickness recorded")
axes[0].hist(missing_bmi, bins=20, density=True, alpha=0.6, label="Skin thickness missing")
axes[0].set_title("BMI Density: Recorded vs. Missing Skin Thickness")
axes[0].set_xlabel("BMI (kg/m²)")
axes[0].set_ylabel("Density")
axes[0].legend()

# Side-by-side boxplots for medians and interquartile ranges
axes[1].boxplot([recorded_bmi, missing_bmi], tick_labels=["Recorded", "Missing"])
axes[1].set_title("BMI Spread by Skin Thickness Availability")
axes[1].set_ylabel("BMI (kg/m²)")

plt.tight_layout()

cols = ["insulin", "glucose", "outcome"]

# 1. Pairwise correlations (pandas automatically ignores NaNs per pair)
print("--- Pearson Correlation (linear) ---")
print(df[cols].corr(method="pearson").round(3))

print("\n--- Spearman Correlation (rank-based, less sensitive to insulin outliers) ---")
print(df[cols].corr(method="spearman").round(3))

# 2. Compare insulin stats between non-diabetic (0) and diabetic (1) groups
print("\n--- Insulin Summary by Outcome ---")
print(df.groupby("outcome")["insulin"].agg(["count", "mean", "median", "std"]).round(2))

# 3. Check if missingness in insulin relates to glucose levels or diabetes rate
print("\n--- Recorded vs. Missing Insulin ---")
missing_check = (
    df.groupby(df["insulin"].isna())[["glucose", "outcome"]]
    .agg(["count", "mean", "median"])
    .round(3)
)
missing_check.index = ["Insulin recorded", "Insulin missing"]
print(missing_check)

# 4. Plot both relationships and save to disk for your report
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

valid = df[cols].dropna()
for label, group in valid.groupby("outcome"):
    axes[0].scatter(
        group["glucose"],
        group["insulin"],
        alpha=0.6,
        label=f"Outcome = {label}",
    )
axes[0].set_title("2-Hour Serum Insulin vs. Glucose by Outcome")
axes[0].set_xlabel("Plasma Glucose (mg/dL)")
axes[0].set_ylabel("2-Hour Serum Insulin (µU/mL)")
axes[0].legend()

ins_0 = df.loc[df["outcome"] == 0, "insulin"].dropna()
ins_1 = df.loc[df["outcome"] == 1, "insulin"].dropna()
axes[1].boxplot([ins_0, ins_1], tick_labels=["Outcome = 0 (No)", "Outcome = 1 (Yes)"])
axes[1].set_title("Insulin Distribution by Diabetes Outcome")
axes[1].set_ylabel("2-Hour Serum Insulin (µU/mL)")

fig.tight_layout()
fig.savefig("insulin_glucose_outcome.png", dpi=150)
# plt.show()

df_clean = df.drop(columns=["skin_thickness", "insulin"])

X = df_clean.drop(columns=["outcome"])
y = df_clean["outcome"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

print("-------------------------Data Split:-------------------------")
print("Train shape:", X_train.shape, "| Positive rate:", round(y_train.mean(), 3))
print("Test shape: ", X_test.shape, "| Positive rate:", round(y_test.mean(), 3))

imputer = SimpleImputer(strategy="median").set_output(transform="pandas")
scaler = StandardScaler().set_output(transform="pandas")

# Imputes the missing values and scales the columns
X_train_filled = imputer.fit_transform(X_train)


X_test_filled = imputer.transform(X_test)


train_df = X_train_filled.assign(outcome=y_train)
test_df = X_test_filled.assign(outcome=y_test)

train_df.to_csv("train.csv", index=False)
test_df.to_csv("test.csv", index=False)


check_train = pd.read_csv("train.csv")
check_test = pd.read_csv("test.csv")
print("-------------------------Saved File Check:-------------------------")
print("train.csv:", check_train.shape, "| NaNs:", check_train.isna().sum().to_dict())
print("test.csv: ", check_test.shape, "| NaNs:", check_test.isna().sum().to_dict())