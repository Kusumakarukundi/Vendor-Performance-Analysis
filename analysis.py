#Importing Libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import sqlite3
from scipy.stats import ttest_ind
import scipy.stats as stats
warnings.filterwarnings('ignore')

#Loading the dataset
#creating database connection
conn = sqlite3.connect('inventory.db')
#fetching vendor summary data
df = pd.read_sql_query("select * from vendor_sales_summary",conn)
print(df.head())
print(df.describe().T)


# Distribution Plots for Numerical Columns
numerical_cols = df.select_dtypes (include=np.number).columns
plt.figure(figsize=(15, 10))
for i, col in enumerate(numerical_cols):

     plt.subplot(4, 4, i+1) # Adjust grid layout as needed
     sns.histplot(df [col], kde=True, bins=30)
     plt.title(col)
plt.tight_layout()
plt.show()

# Outlier Detection with Boxplots
plt.figure(figsize=(15, 10))
for i, col in enumerate (numerical_cols):
   plt.subplot(4, 4, i+1)
   sns.boxplot(y=df [col])
   plt.title(col)
plt.tight_layout()
plt.show()


#let's filter the data by removing inconsistencies
# Let's filter the data by removing inconsistencies
df = pd.read_sql_query("""
    SELECT *
    FROM vendor_sales_summary
    WHERE GrossProfit > 0
      AND ProfitMargin > 0
      AND TotalSalesQuantity > 0
""", conn)

# Show first 5 rows of cleaned data
print(df.head())


# Count Plots for Categorical Columns
categorical_cols = ["VendorName", "Description"]

plt.figure(figsize=(12,5))

for i, col in enumerate(categorical_cols):
    plt.subplot(1, 2, i+1)
    sns.countplot(
        y=df[col],
        order=df[col].value_counts().index[:10]  # Top 10 categories
    )
    plt.title(f"Count Plot of {col}")

plt.tight_layout()
plt.show()

# Show first 5 rows of these categorical columns
print(df[categorical_cols].head())

#correlation heatmap

plt.figure(figsize=(12, 8))
correlation_matrix = df[numerical_cols].corr()
sns.heatmap(correlation_matrix, annot=True, fmt=".2f", cmap="coolwarm", linewidths=0.5)
plt.title("Correlation Heatmap")
plt.show()

brand_performance=df.groupby('Description').agg({
       'TotalSalesDollars': 'sum',
      'ProfitMargin': 'mean'}).reset_index()
print(brand_performance.head())

# Calculate thresholds
low_sales_threshold = brand_performance['TotalSalesDollars'].quantile(0.15)
high_margin_threshold = brand_performance['ProfitMargin'].quantile(0.85)

# Print them
print("Low Sales Threshold (15th percentile):", low_sales_threshold)
print("High Margin Threshold (85th percentile):", high_margin_threshold)

# Filter brands with low sales but high profit margins
target_brands = brand_performance[
      (brand_performance ['TotalSalesDollars'] <= low_sales_threshold)
]
print("Brands with Low Sales but High Profit Margins:")
print(target_brands.sort_values('TotalSalesDollars'))

# Scatter Plot to visualize these brands
plt.figure(figsize=(10, 6))
sns.scatterplot(data=brand_performance, x='TotalSalesDollars', y='ProfitMargin', color="blue", label="All Brands", alpha=0.7)
sns.scatterplot(data=target_brands, x='TotalSalesDollars', y='ProfitMargin', color="red", label="Target Brands")
plt.axhline(high_margin_threshold, linestyle='-', color='black', label="High Margin Threshold")
plt.axvline(low_sales_threshold, linestyle='-', color='black', label="Low Sales Threshold")
plt.xlabel("Total Sales ($)")
plt.ylabel("Profit Margin (%)")
plt.title("Brands for Promotional or Pricing Adjustments")
plt.legend()
plt.grid(True)
plt.show()

# Top Vendors & Brands by Sales Performance
top_vendors = df.groupby("VendorName") ["TotalSalesDollars"].sum().nlargest (10)
top_brands= df.groupby("Description") ["TotalSalesDollars"].sum().nlargest(10)
print(top_vendors)
print(top_brands)

print(top_brands.apply(lambda x: f"${x:,.2f}"))

plt.figure(figsize=(15, 5))

# Plot for Top Vendors
plt.subplot(1, 2, 1)
ax1 = sns.barplot(y=top_vendors.index, x=top_vendors.values, palette="Blues_r")
plt.title("Top 10 Vendors by Sales")

# Add text labels
for bar in ax1.patches:
    ax1.text(
        bar.get_width() + (bar.get_width() * 0.02),
        bar.get_y() + bar.get_height() / 2,
        f"${bar.get_width():,.2f}",  # formatted dollars
        ha='left', va='center', fontsize=10, color='black'
    )

# Plot for Top Brands
plt.subplot(1, 2, 2)
ax2 = sns.barplot(y=top_brands.index.astype(str), x=top_brands.values, palette="Reds_r")
plt.title("Top 10 Brands by Sales")

# Add text labels
for bar in ax2.patches:
    ax2.text(
        bar.get_width() + (bar.get_width() * 0.02),
        bar.get_y() + bar.get_height() / 2,
        f"${bar.get_width():,.2f}",  # formatted dollars
        ha='left', va='center', fontsize=10, color='black'
    )

plt.tight_layout()
plt.show()

print(df.columns)

# Ensure calculations are based on the full dataset, not just top_vendors
result = df.groupby("VendorName").agg({
    "TotalSalesDollars": "sum",
    "GrossProfit": "sum",
    "TotalPurchaseDollars": "sum"
}).reset_index()

# Purchase contribution % (correct denominator = all vendors)
result["PurchaseContribution%"] = (
    result["TotalPurchaseDollars"] / result["TotalPurchaseDollars"].sum()
)

# Sort vendors by purchase contribution
top_vendors = result.sort_values("PurchaseContribution%", ascending=False).head(10)

# Format in Millions
def format_millions(x):
    return f"{x/1e6:.2f}M"

top_vendors["TotalPurchaseDollars"] = top_vendors["TotalPurchaseDollars"].apply(format_millions)
top_vendors["GrossProfit"] = top_vendors["GrossProfit"].apply(format_millions)
top_vendors["TotalSalesDollars"] = top_vendors["TotalSalesDollars"].apply(format_millions)

print(top_vendors)
print("Sum of PurchaseContribution%:", top_vendors["PurchaseContribution%"].sum())

# Add cumulative contribution %
top_vendors["Cumulative_Contribution%"] = top_vendors["PurchaseContribution%"].cumsum()

print(top_vendors)



# Create figure
fig, ax1 = plt.subplots(figsize=(12, 6))

# --- Bar Plot for Purchase Contribution ---
sns.barplot(
    x="VendorName", 
    y="PurchaseContribution%", 
    data=top_vendors, 
    palette="mako", 
    ax=ax1
)

# Add value labels on bars
for i, value in enumerate(top_vendors["PurchaseContribution%"]):
    ax1.text(i, value + 0.2, f"{value:.2f}%", ha="center", fontsize=9, color="black")

# --- Line Plot for Cumulative Contribution ---
ax2 = ax1.twinx()
ax2.plot(
    top_vendors["VendorName"], 
    top_vendors["Cumulative_Contribution%"], 
    color="red", 
    marker="o", 
    linestyle="dashed", 
    label="Cumulative Contribution"
)

# Rotate x-axis labels
ax1.set_xticklabels(top_vendors["VendorName"], rotation=75)

# Labels
ax1.set_ylabel("Purchase Contribution %", color="blue")
ax2.set_ylabel("Cumulative Contribution %", color="red")
ax1.set_xlabel("Vendors")
ax1.set_title("Pareto Chart: Vendor Contribution to Total Purchases")

# Reference line at 100%
ax2.axhline(y=100, color="gray", linestyle="dashed", alpha=0.7)

# Legend
ax2.legend(loc="upper right")

plt.tight_layout()
plt.show()

print(top_vendors.columns)


print(f"Total Purchase Contribution of top 10 vendors is {round(top_vendors['PurchaseContribution%'].sum(), 2)}")


import matplotlib.pyplot as plt

# Assuming 'top_vendors' is a DataFrame with 'VendorName' and 'PurchaseContribution%' columns
vendors = list(top_vendors['VendorName'].values)
purchase_contributions = list(top_vendors['PurchaseContribution%'].values * 100)  # convert fraction to %

# Calculate total and remaining contribution
total_contribution = sum(purchase_contributions)
remaining_contribution = 100 - total_contribution

# Append "Other Vendors" category
vendors.append("Other Vendors")
purchase_contributions.append(remaining_contribution)

# Create Donut Chart
fig, ax = plt.subplots(figsize=(8, 8))
wedges, texts, autotexts = ax.pie(
    purchase_contributions,
    labels=vendors,
    autopct='%1.1f%%',
    startangle=140,
    pctdistance=0.85,
    colors=plt.cm.Paired.colors
)

# Draw white circle in the center to create a "donut" effect
centre_circle = plt.Circle((0, 0), 0.70, fc='white')
fig.gca().add_artist(centre_circle)

# Add Total Contribution annotation in the center
plt.text(
    0, 0, 
    f"Top 10 Total:\n{total_contribution:.2f}%", 
    fontsize=14, 
    fontweight='bold', 
    ha='center', 
    va='center'
)

# Add title
plt.title("Top 10 Vendor's Purchase Contribution (%)")

# Show the chart
plt.show()






# Calculate Unit Purchase Price
df["UnitPurchasePrice"] = df["TotalPurchaseDollars"] / df["TotalPurchaseQuantity"]

# Categorize Order Size into 3 groups: Small, Medium, Large
df["OrderSize"] = pd.qcut(df["TotalPurchaseQuantity"], q=3, labels=["Small", "Medium", "Large"])

print(df["OrderSize"])

xm=df.groupby("OrderSize")[['UnitPurchasePrice']].mean()
print(xm)

plt.figure(figsize=(10, 6))
sns.boxplot(data=df, x="OrderSize", y="UnitPurchasePrice", palette="Set2")
plt.title("Impact of Bulk Purchasing on Unit Price")
plt.xlabel("Order Size")
plt.ylabel("Average Unit Purchase Price")
plt.show()


lm=df[df['StockTurnover'] < 1].groupby('VendorName')[['StockTurnover']].mean().sort_values('StockTurnover', ascending=True).head(10)
print(lm)

def format_dollars(amount):
    return "${:,.2f}".format(amount)

df["UnsoldInventoryValue"] = (df["TotalPurchaseQuantity"] - df["TotalSalesQuantity"]) * df["PurchasePrice"]

print("Total Unsold Capital:", format_dollars(df["UnsoldInventoryValue"].sum()))

# Aggregate Capital Locked per Vendor
inventory_value_per_vendor = df.groupby("VendorName")[["UnsoldInventoryValue"]].sum().reset_index()

# Sort Vendors with the Highest Locked Capital
inventory_value_per_vendor = inventory_value_per_vendor.sort_values(by="UnsoldInventoryValue", ascending=False)

# Format the Unsold Inventory Value as dollars
def format_dollars(amount):
    return "${:,.2f}".format(amount)

inventory_value_per_vendor['UnsoldInventoryValueFormatted'] = inventory_value_per_vendor['UnsoldInventoryValue'].apply(format_dollars)

# Display top 10 vendors
print(inventory_value_per_vendor.head(10))

# Define thresholds
top_threshold = df["TotalSalesDollars"].quantile(0.75)
low_threshold = df["TotalSalesDollars"].quantile(0.25)

# Select top and low vendors
top_vendors = df[df["TotalSalesDollars"] >= top_threshold]["ProfitMargin"].dropna()
low_vendors = df[df["TotalSalesDollars"] <= low_threshold]["ProfitMargin"].dropna()

# Show top vendors
print(top_vendors)


def confidence_interval(data, confidence=0.95):
    mean_val = np.mean(data)
    std_err = np.std(data, ddof=1) / np.sqrt(len(data))  # Standard error
    t_critical = stats.t.ppf((1 + confidence) / 2, df=len(data) - 1)  # t critical value
    margin_of_error = t_critical * std_err
    return mean_val, mean_val - margin_of_error, mean_val + margin_of_error

# Calculate confidence intervals
top_mean, top_lower, top_upper = confidence_interval(top_vendors)
low_mean, low_lower, low_upper = confidence_interval(low_vendors)

# Print results
print(f"Top Vendors 95% CI: ({top_lower:.2f}, {top_upper:.2f}), Mean: {top_mean:.2f}")
print(f"Low Vendors 95% CI: ({low_lower:.2f}, {low_upper:.2f}), Mean: {low_mean:.2f}")

# Plot
plt.figure(figsize=(12, 6))

# Top Vendors Plot
sns.histplot(top_vendors, kde=True, color="blue", bins=30, alpha=0.5, label="Top Vendors")
plt.axvline(top_lower, color="blue", linestyle="--", label=f"Top Lower: {top_lower:.2f}")
plt.axvline(top_upper, color="blue", linestyle="--", label=f"Top Upper: {top_upper:.2f}")
plt.axvline(top_mean, color="blue", linestyle="-", label=f"Top Mean: {top_mean:.2f}")

# Low Vendors Plot
sns.histplot(low_vendors, kde=True, color="red", bins=30, alpha=0.5, label="Low Vendors")
plt.axvline(low_lower, color="red", linestyle="--", label=f"Low Lower: {low_lower:.2f}")
plt.axvline(low_upper, color="red", linestyle="--", label=f"Low Upper: {low_upper:.2f}")
plt.axvline(low_mean, color="red", linestyle="-", label=f"Low Mean: {low_mean:.2f}")

# Finalize Plot
plt.title("Confidence Interval Comparison: Top vs. Low Vendors (Profit Margin)")
plt.xlabel("Profit Margin (%)")
plt.ylabel("Frequency")
plt.legend()
plt.grid(True)
plt.show()


from scipy.stats import ttest_ind

# Define thresholds
top_threshold = df["TotalSalesDollars"].quantile(0.75)
low_threshold = df["TotalSalesDollars"].quantile(0.25)

# Select top and low vendors
top_vendors = df[df["TotalSalesDollars"] >= top_threshold]["ProfitMargin"].dropna()
low_vendors = df[df["TotalSalesDollars"] <= low_threshold]["ProfitMargin"].dropna()

# Perform Two-Sample T-Test (Welch’s t-test)
t_stat, p_value = ttest_ind(top_vendors, low_vendors, equal_var=False)

# Print results
print(f"T-Statistic: {t_stat:.4f}, P-Value: {p_value:.4f}")

if p_value < 0.05:
    print("Reject H₀: There is a significant difference in profit margins between top and low-performing vendors.")
else:
    print("Fail to Reject H₀: No significant difference in profit margins.")

df.to_csv(r"C:\Users\kusum\OneDrive\Desktop\final_data.csv", index=False)
brand_performance.to_csv(r"C:\Users\kusum\OneDrive\Desktop\brand_performance.csv", index=False)
result.to_csv(r"C:\Users\kusum\OneDrive\Desktop\purchase_contribution.csv", index=False)
inventory_value_per_vendor.to_csv(r"C:\Users\kusum\OneDrive\Desktop\low_turnover_vendor.csv", index=False)
df.to_csv(r"C:\Users\kusum\OneDrive\Desktop\vendor_sales_summary.csv", index=False)

print("CSV saved successfully!")



