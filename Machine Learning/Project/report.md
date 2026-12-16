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
4. Imputation parameters (medians) were fit on train.csv and applied to test.csv to prevent data leakage. The data was saved in two separate files train.csv and test.csv.
5. A logistic regression model was trained on the train data and the outcomes were predicted for the test data. This will be used as the baseline for comparing the results of other models.
6. A total of five additional models were chosen for comparison: Dummy Classification, k-NN (k=7), Decision Tree (depth=4) , Neural Network (1 hidden layer, 8 neurons, ReLu) and Random Forest (100 trees, depth=3).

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

## RESULTS

I chose a total of six models to train and compare: Dummy Classification, Logistic Regression, k-NN (k=7), Decision Tree (depth=4) , Neural Network (1 hidden layer, 8 neurons, ReLU) and Random Forest (100 trees, depth=3) .
The results were as follows:

|         Model |    Train Acc | Test Acc | Recall (1) | TN (0->0) | FP (0->1) | FN (1->0) | TP (1->1) |
| --------------| -------------| ---------| -----------| ----------| ----------| ----------| ----------|
| Dummy (Most Frequent)  |   0.651  |    0.649  |  0.000  |   100    |    0     |     54   |     0 | 
| Logistic Regression    |   0.793  |    0.701  |  0.481  |    82    |   18     |     28   |    26 | 
| LogReg (balanced)      |   0.765  |    0.734  |  0.704  |    75    |   25     |     16   |    38 |
| k-NN                   |   0.818  |    0.747  |  0.574  |    84    |   16     |     23   |    31 | 
| Decision Tree          |   0.792  |    0.792  |  0.704  |    84    |   16     |     16   |    38 | 
| Neural Net             |   0.787  |    0.740  |  0.667  |    78    |   22     |     18   |    36 | 
| Random Forest          |   0.805  |    0.760  |  0.778  |    75    |   25     |     12   |    42 | 

- As expected, the Dummy had the accuracy of approimately 0.65 which amounts to the portion of rows with negative outcome and recall 0, since it always guessed the outcome was negative.
- Logistic regression had seemingly a decent accuracy, but overfitted (0.092 gap between training and testing accuracy) and could pick out less than half of the rows with a positive outcome. This happens partially due to the 2:1 ratio between the negative and positive outcome rows, which can be fixed by setting class weight to balanced. 
- k-NN had the highest training accuracy and a decent test accuracy, but low recall. It did a decent job with False Positives, but missed 23/54 rows with a positive outcome.
- Decision Tree had best test accuracy, with zero overfitting and did second best at picking out positive rows, alongside balanced LogReg. It sorted rows by glucose first, followed by BMI, which is in agreement with how the other models made their predictions (apart from MLP).
- MLP did okay on test accuracy, but subpar on recall. Interestingly it was the only network that didn't rely on BMI as the second most important feature. Experimenting with different set ups for the hidden layers occasionally made it rely more on BMI, but the accuracy and recall plummeted every time.
- Random forest had the highest training accuracy and the highest recall, and only missed 12 positive outcomes out of 54.

## CONCLUSION

The goal of this Data Analysis is to find the model best suited for finding patients at risk of diabetes, so they can be tested early. However, finding high risk patients is not synonymous with finding diabetic patients, for one simple reason: there is no clear transition line between healthy and diabetic. So two people can have virtually identical biometrics, while technically having a different outcome (0/1). 
The more effective way of finding patients at risk of diabetes would be to split the data into three groups: healthy, diabetic and "the grey zone" where the profiles are on the border between diabetic and healthy, regardless of whether the diagnosis has been established or not.
Looking at the data, the random forest seems to have done the best job of sorting the first two groups, while the rows it misclassified tell a very compelling story when ranked by glucose levels:

| pregnancies| glucose| blood_pressure| bmi| diabetes_pedigree |age|patient_id | error_type|
|------------|--------|---------------|----|-------------------|---|-----------|----------|	
|	8	|	194	|	80	|	26.1	|	0.551	|	67	|	108	|	False Positive	|
|	1	|	193	|	50	|	25.9	|	0.655	|	24	|	123	|	False Positive	|
|	3	|	191	|	68	|	30.9	|	0.299	|	34	|	18	|	False Positive	|
|	7	|	179	|	95	|	34.2	|	0.164	|	60	|	134	|	False Positive	|
|	0	|	165	|	76	|	47.9	|	0.259	|	26	|	9	|	False Positive	|
|	0	|	165	|	90	|	52.3	|	0.427	|	23	|	120	|	False Positive	|
|	10	|	162	|	84	|	27.7	|	0.182	|	54	|	16	|	False Positive	|
|	7	|	159	|	64	|	27.4	|	0.294	|	40	|	0	|	False Positive	|
|	6	|	154	|	78	|	46.1	|	0.571	|	27	|	34	|	False Positive	|
|	4	|	154	|	62	|	32.8	|	0.237	|	23	|	110	|	False Positive	|
|	1	|	153	|	82	|	40.6	|	0.687	|	23	|	33	|	False Positive	|
|	5	|	147	|	75	|	29.9	|	0.434	|	28	|	32	|	False Positive	|
|	2	|	146	|	76	|	38.2	|	0.329	|	29	|	131	|	False Positive	|
|	12	|	140	|	85	|	37.4	|	0.244	|	41	|	97	|	False Positive	|
|	1	|	139	|	62	|	40.7	|	0.536	|	21	|	96	|	False Positive	|
|	0	|	137	|	70	|	33.2	|	0.17	|	22	|	10	|	False Positive	|
|	7	|	137	|	90	|	32	    |	0.391	|	39	|	54	|	False Positive	|
|	4	|	137	|	84	|	31.2	|	0.252	|	30	|	72	|	False Positive	|
|	0	|	135	|	94	|	40.6	|	0.284	|	26	|	52	|	False Positive	|
|	3	|	129	|	64	|	26.4	|	0.219	|	28	|	70	|	False Negative	|
|	4	|	127	|	88	|	34.5	|	0.598	|	28	|	81	|	False Positive	|
|	8	|	126	|	88	|	38.5	|	0.349	|	49	|	39	|	False Positive	|
|	7	|	125	|	86	|	37.6	|	0.304	|	51	|	24	|	False Positive	|
|	6	|	124	|	72	|	27.6	|	0.368	|	29	|	93	|	False Negative	|
|	3	|	121	|	52	|	36	    |	0.127	|	25	|	14	|	False Negative	|
|	6	|	119	|	50	|	27.1	|	1.318	|	33	|	75	|	False Negative	|
|	7	|	114	|	64	|	27.4	|	0.732	|	34	|	3	|	False Negative	|
|	0	|	113	|	76	|	33.3	|	0.278	|	23	|	35	|	False Negative	|
|	1	|	111	|	94	|	32.8	|	0.265	|	45	|	65	|	False Positive	|
|	4	|	109	|	64	|	34.8	|	0.905	|	26	|	124	|	False Negative	|
|	7	|	107	|	74	|	29.6	|	0.254	|	31	|	22	|	False Negative	|
|	7	|	106	|	60	|	26.5	|	0.296	|	29	|	46	|	False Negative	|
|	13	|	104	|	72	|	31.2	|	0.465	|	38	|	141	|	False Negative	|
|	11	|	103	|	68	|	46.2	|	0.126	|	42	|	50	|	False Positive	|
|	12	|	100	|	84	|	30	    |	0.488	|	46	|	40	|	False Positive	|
|	2	|	90	|	68	|	38.2	|	0.503	|	27	|	145	|	False Negative	|
|	3	|	78	|	50	|	31  	|	0.248	|	26	|	121	|	False Negative	|

The rows transition neatly between high glucose non-diabetic rows to low glucose diabetic, with only a few exceptions. The false positive rows got flagged as positive because the data they contain is practically indistinguishable from the data of actual diabetic patients. 
Because the dataset lacks a column for whether a patient was already diagnosed and taking glucose-lowering medication at the exam, well-managed diabetic patients with low glucose (78–114) appear healthy and create unavoidable False Negatives.
The full data with all the misclassified rows from all the models can be found in model_errors.csv, with varying degrees of success when it comes to picking out the "right" False Positives and Negatives.
Furthermore, the dataset contains only women of Pima Indian heritage aged 21+, so men, younger patients, and other ethnic populations are completely missing, meaning thresholds likely won't generalize directly without retraining.

My final recommendation would be to have a model that can differentiate between three different groups (or two, if the high risk patients are reclassified as positive outcome). To further increase accuracy, it would also make sense to differentiate between type 1 and type 2 diabetes, as those can have somewhat different profiles, with type 1 often having an earlier onset, while type 2 developing with age.

## Optional:

To be continued...

=== 1. Clinical Profile: Overlapping Twins vs. Clear Healthy & All Diabetic ===
Values shown as: Median (25th-75th percentile)

|  feature  |  Clear Healthy (n=306) | Overlap Healthy (n=94) | Matched Diabetic (n=94)  | All Diabetic (n=214) |
|-----------|------------------------|------------------------|--------------------------|----------------------|
|  pregnancies    |              2 (1-5)  |              3 (1-5) |                3 (1-5)   |            4 (1-7.75)  |
|      glucose    |      105 (91-121.75)  |  119 (105.25-129.75)  |      117 (108.25-133)   |   141 (118.25-167.75)  |
| blood_pressure   |          70 (62-79.5) |             72 (66-76) |            72 (64-78) |        74 (68.5-82)    |
|          bmi    |      29.4 (25-34.55) |     33.2 (29.6-35.65) |   32.4 (30.875-34.575)   | 34.3 (31.125-39.075)   |
| diabetes_pedigree | 0.3535 (0.23525-0.60075) |  0.3 (0.23375-0.5085) |  0.3385 (0.233-0.5405) | 0.461 (0.26425-0.7205) |
|  age  |       26 (22.25-35.75)  |           28 (24-37)                |        29 (24-37.75)  |        36 (28-44.75)   |