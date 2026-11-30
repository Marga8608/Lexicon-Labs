from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn as sk
from sklearn.linear_model import LinearRegression

DATA = Path(__file__).parent # the folder this .py file is in
df = pd.read_csv(DATA / "apartments.csv")
"""
#Exercise 1
print(pd.__version__)
print(sk.__version__)

#Exercise 2
print(df.head())
print(df.shape)

#Exercise 3
print(df['price_kr'].describe())

#Exercise 4
avg_price_by_district = (
    df.groupby("district")["price_kr"]
    .mean()
    .sort_values(ascending=False)
)
print(avg_price_by_district)
"""
#Exercise 5
# It's hard to say exatly which columns would be best for this without analysing the data,
#but if I have to guess, I'd say area, age and district would affect the price the most, 
#so those would be X, while the price would be Y.
#It's regression, because there are no categories, just continuous numerical values.

#Exercise 6
#a) Supervised regression
#b) Supervised classification
#c) Unsupervised clustering
#d) Supervised regression
#e) Supervised classiffication
#f) Unsupervised anomaly detection
"""
#Exercise 7
plt.scatter(df["area_m2"], df["price_kr"], alpha=0.6)
plt.ylim(bottom=0)
plt.ylabel('Area, m^2')
plt.ylabel('Price, kr')
plt.grid(True)
plt.show()

#Exercise 8
X = df[["area_m2"]]
y = df["price_kr"]

model = LinearRegression()
model.fit(X, y)

print("Coefficient (slope):", model.coef_[0])
print("Intercept:", model.intercept_)

#Exercise 9
print("Predicted price for 70m^2:", model.predict([[70]]))

#Exercise 10
print("Predicted prices for 30m^2, 70m^2, and 120m^2:", model.predict([[30], [70], [120]]))
#Yes, the difference in price between them matches the coefficient times the size difference
"""
#Exercise 11
X = df[["area_m2", 'distance_center_km']]
y = df["price_kr"]

model = LinearRegression()
model.fit(X, y)

print("Coefficient (slope):", model.coef_)
print("Intercept:", model.intercept_)

print("Predicted prices for 70m^2, 1 and 8 km from centre:", model.predict([[70, 1], [70, 8]]))