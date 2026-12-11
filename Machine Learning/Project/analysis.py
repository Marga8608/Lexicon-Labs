from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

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
plt.show()
