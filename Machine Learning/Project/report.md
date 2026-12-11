## INTRODUCTION

Diabetes. 768 women: number of pregnancies,
glucose, blood pressure, BMI, age, and whether they
got diabetes.
Question: Can we predict whether a patient has or is at high risk of diabetes 
based on routine biometric measurements? 

The goal is to discover any hidden correlations between the recorded biometrics 
and occurence of diabetes. In this case we assume that the occurence of 
diabetes (Outcome) is a function of some, or all measurements provided in
diabetes.csv (y = F(x1, x2, x3,...)). The task is binary classification.

When the model has low accuracy, it can produce false positives or false negatives. 
Determining which is worse depends on the error rate and operational context:
- False positives lead to unnecessary follow-up testing. At a low rate, this is acceptable, but a high rate creates unsustainable costs,forcing the clinic to cap testing or abandon preemptive screening altogether.
- False negatives carry an immediate, severe risk for the individual patient whose condition goes undiagnosed, though the broader public health impact depends on how frequently they occur.Overall, because this model is meant for early screening rather than final diagnosis, false negatives are the more critical error at the individual level, provided the false-positive rate stays within the clinic's testing capacity.

## METHOD
1. There are no NaN values, however, every column has some 0 measurements, but only two of the columns (pregnancies and outcome) can have a zero as a reasonable value. So the first step would be to decide what to do with all the zeros that signify a lack of a recoded value.
2. Next step is determining what to do with the columns that have significant amounts of missing values. In this case the skin_thickness and insulin columns vere dropped completely.

## DISCUSSION

The data consists of nine columns (pregnancies, glucose, blood_pressure, skin_thickness,
insulin, bmi, diabetes_pedigree, age, outcome), and 768 rows, each containing the biometrics
of one person. 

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
min       |     0.00  |  44.00     |      24.00     |       7.00 |   14.00 | 18.20  |     0.08 | 21.00  |   0.00
max       |    17.00  | 199.00     |     122.00     |      99.00 |  846.00 | 67.10  |     2.42 | 81.00  |   1.00
mean      |     3.85  | 121.69     |      72.41     |      29.15 |  155.55 | 32.46  |     0.47 | 33.24  |   0.35
median    |     3.00  | 117.00     |      72.00     |      29.00 |  125.00 | 32.30  |     0.37 | 29.00  |   0.00
std       |     3.37  |  30.54     |      12.38     |      10.48 |  118.78 |  6.92  |     0.33 | 11.76  |   0.48

Looking at the statistics, the missing values in glucose comumn can be imputed. Only 5 values
are missing and the distribution is symmetrical. 
Blood pressure column has some values that are extremely low, however they are not impossible
and the values taper off smoothly, without any large jumps, so there is no clear indication
that the readings are false. The missing 35 values can also be imputed. 
The max value in skin_thickness (99.00) appears to be a false reading, as the BMI sits at 34.7,
meanwhile the next largest measurement is 63.0 and is coupled with a BMI of 59.4, which is
much more reasonable. The lowest value at 7mm coupled with a BMI of 27.6, followed by 7mm
coupled with a BMI of 19.6 seems suspicious. However that column is missing nearly a third 
of its values and is generally not the most reliable measurement, as it's done manually
with calipers. 
![Triceps Skin Thickness vs. BMI](Figure_1.png)
![Missing Triceps Skin Thickness vs. BMI](Figure_2.png)
*Takeaway: Skin thickness scales linearly with BMI (r = 0.67), and diabetic cases cluster toward higher values on both axes.*
- skin_thickness (~30% missing) — Low marginal value: Manual caliper measurements show visible noise, and the valid data correlates strongly with bmi (r = 0.67). Imputing it would spend effort reconstructing a noisy proxy for information bmi already captures cleanly.

![Insulin vs. glucose and outcome](insulin_glucose_outcome.png)
*Observable correlation between the insulin and the glucose measurements.*
- insulin (~49% missing) — High distortion risk: Because 2-hour insulin is biologically central to diabetes and heavily right-skewed (14 to 846 µU/mL), filling nearly half the column with a single constant or synthetic estimates risks skewing feature weights and distance calculations—especially when glucose (rho = 0.659) already carries much of that metabolic signal.

The cleanest solution is to drop the skin thickness and insulin columns all together.