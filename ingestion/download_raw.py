import os

RAW_DATA_PATH: str = "../Olist e-commerce lakehouse/data/raw"

EXPECTED_FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

if not os.path.isdir(RAW_DATA_PATH): # not false
    raise FileNotFoundError(f"{RAW_DATA_PATH} : the dir does not exist make sure to create it first")

files : list =[]
for (dirpath,dirname,filenames) in os.walk(RAW_DATA_PATH):
    files.extend(filenames)

print("FILES======>",files)

# the diff between the append and extend : 
messing=[name for name in EXPECTED_FILES if name not in files] # name by name in the list of the expected files check   them if they are in the files 

if messing :
    print("download")
else : print("no need")


print(messing)