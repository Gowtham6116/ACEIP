import pandas as pd

# Load datasets
purchase = pd.read_excel("data/purchase_data_5000.xlsx")
returns = pd.read_excel("data/return_data_5000.xlsx")
complaints = pd.read_excel("data/complaint_data_5000.xlsx")
ratings = pd.read_excel("data/rating_data_5000.xlsx")

# Merge all datasets
master = purchase.merge(
    returns,
    on="Customer_ID",
    how="left"
)

master = master.merge(
    complaints,
    on="Customer_ID",
    how="left"
)

master = master.merge(
    ratings,
    on="Customer_ID",
    how="left"
)

# Save final dataset
master.to_excel(
    "data/master_customer_data.xlsx",
    index=False
)

print("Master Dataset Created Successfully!")
print(master.shape)
import os

print(os.getcwd())
