## INTRODUCTION

Diabetes. 768 women: number of pregnancies, glucose, blood pressure BMI, age, and whether they got diabetes.

Question: Can we predict whether a patient has or is at high risk of diabetes based on routine biometric measurements? 

The goal is to discover any hidden correlations between the recorded biometrics and occurrence of diabetes. In this case we assume that the occurence of diabetes (Outcome) is a function of some, or all measurements provided in diabetes.csv (y = F(x1, x2, x3,...)). The task is binary classification (0-healthy, 1-diabetic).

When the model has low accuracy, it can produce false positives or false negatives. Determining which is worse depends on the error rate and operational context:
- False positives lead to unnecessary follow-up testing. At a low rate, this is acceptable, but a high rate creates unsustainable costs, forcing the clinic to cap testing or abandon preemptive screening altogether.
- False negatives carry an immediate, severe risk for the individual patient whose condition goes undiagnosed, though the broader public health impact depends on how frequently they occur.Overall, because this model is meant for early screening rather than final diagnosis, false negatives are the more critical error at the individual level, provided the false-positive rate stays within the clinic's testing capacity.

## METHOD
1. There are no NaN values, however, most columns have some 0 measurements, but only two of the columns (pregnancies and outcome) can have a zero as a reasonable value. Glucose, blood_pressure and BMI have only a few missing values, which can be imputed.
2. Next step is determining what to do with the columns that have significant amounts of missing values. In this case the skin_thickness and insulin columns were dropped completely.
3. The data was split into 80% training data and 20% testing data (20 % test, random_state=42, and stratify=y for classification).
4. The missing values in glucose, blood_pressure and BMI columns were imputed and the data was saved in two separate files train.csv and test.csv.
5. A logistic regression model was trained on the train data and the outcomes were predicted for the test data. This will be used as the baseline for comparing the results of other models.

## DISCUSSION

The data consists of nine columns (pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, diabetes_pedigree, age, outcome), and 768 rows, each containing the biometrics of one person. 

- The outcome column has two unique values, 0 and 1, so no action is necessary.
- Number of zeros in glucose: 5
- Number of zeros in blood_pressure: 35
- Number of zeros in skin_thickness: 227
- Number of zeros in insulin: 374
- Number of zeros in bmi: 11
- Number of zeros in diabetes_pedigree: 0
- Number of zeros in age: 0

| statistic | pregnancies | glucose | blood_pressure | skin_thickness | insulin  |  bmi | diabetes_pedigree  |  age | outcome |
|-------------|-------------|---------|----------------|----------------|----------|------|--------------------|------|---------|
| min       |     0.00  |  44.00     |      24.00     |       7.00 |   14.00 | 18.20  |     0.08 | 21.00  |   0.00
| max       |    17.00  | 199.00     |     122.00     |      99.00 |  846.00 | 67.10  |     2.42 | 81.00  |   1.00
| mean      |     3.85  | 121.69     |      72.41     |      29.15 |  155.55 | 32.46  |     0.47 | 33.24  |   0.35
| median    |     3.00  | 117.00     |      72.00     |      29.00 |  125.00 | 32.30  |     0.37 | 29.00  |   0.00
| std       |     3.37  |  30.54     |      12.38     |      10.48 |  118.78 |  6.92  |     0.33 | 11.76  |   0.48

Looking at the statistics, the missing values in glucose column can be imputed. Only 5 values are missing and the distribution is symmetrical. Blood pressure column has some values that are extremely low, however they are not impossible and the values taper off smoothly, without any large jumps, so there is no clear indication that the readings are false. The missing 35 values can also be imputed. The max value in skin_thickness (99.00) appears to be a false reading, as the BMI sits at 34.7, meanwhile the next largest measurement is 63.0 and is coupled with a BMI of 59.4, which is much more reasonable. The lowest value at 7mm coupled with a BMI of 27.6, followed by 7mm coupled with a BMI of 19.6 seems suspicious. However that column is missing nearly a third of its values and is generally not the most reliable measurement, as it's done manually with calipers. 

![Triceps Skin Thickness vs. BMI](Figure_1.png)
*Takeaway: Triceps skin thickness increases roughly linearly with BMI (r = 0.67) with widening spread at higher weights, and diabetic patients (Outcome = 1) shift toward higher values on both axes while still overlapping heavily with non-diabetic patients.*

![Missing Triceps Skin Thickness vs. BMI](Figure_2.png)
*Takeaway: Rows missing skin thickness overlap closely with recorded rows across most of the BMI range (~18–50 kg/m²), with a slightly lower median (~31 vs. ~33 kg/m²) and fewer extreme high-BMI outliers, suggesting missing caliper readings are not caused by high body mass.*

- skin_thickness (~30% missing) — Low marginal value: Manual caliper measurements show visible noise, and the valid data correlates strongly with bmi (r = 0.67). Imputing it would spend effort reconstructing a noisy proxy for information bmi already captures cleanly.

![Insulin vs. glucose and outcome](insulin_glucose_outcome.png)
*Takeaway: Among tested patients, 2-hour serum insulin rises with plasma glucose (Pearson r = 0.581, Spearman rho = 0.659), and diabetic patients (Outcome = 1, n = 130) show a higher median insulin level (169.5 µU/mL) than non-diabetic patients (Outcome = 0, n = 264, median 102.5 µU/mL).*
- insulin (~49% missing) — High distortion risk: Because 2-hour insulin is biologically central to diabetes and heavily right-skewed (14 to 846 µU/mL), filling nearly half the column with a single constant or synthetic estimates risks skewing feature weights and distance calculations—especially when glucose (rho = 0.659) already carries much of that metabolic signal.

The cleanest solution is to drop the skin thickness and insulin columns altogether, which leaves us with 768 rows x 7 columns. After splitting the data into training and testing sets, the shape is as follows:
Train shape: (614, 6) | Positive rate: 0.349
Test shape:  (154, 6) | Positive rate: 0.351

On the 154 test patients, logistic regression reached an accuracy of 0.701 (108 correct out of 154), catching 26 of the 54 diabetic cases (recall 0.481) and flagging 18 healthy patients as false alarms (precision 0.591). Because missing diabetic patients is the main concern for early screening, 28 false negatives is still fairly high at the default 0.50 cutoff. The model relied most heavily on glucose (1.155) and bmi (0.694), while blood_pressure (-0.042) had almost no effect.