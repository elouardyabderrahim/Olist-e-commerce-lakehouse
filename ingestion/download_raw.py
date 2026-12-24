from pathlib import Path

import kagglehub

RAW_DIR: Path = (
    Path(__file__).resolve().parent.parent / "data" / "raw"
)  # path is a type too
DATASET = "olistbr/brazilian-ecommerce"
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


def find_missing_files() -> list[str]:
    return [name for name in EXPECTED_FILES if not (RAW_DIR / name).is_file()]


def ensure_raw_files() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    missing = find_missing_files()

    if not missing:
        print(f"All the {len(EXPECTED_FILES)} are existed in the {RAW_DIR} ")
        return

    print(f"Missing {len(missing)} file(s): {missing}")

    for name in missing:
        print(f"Downloading {name} ...")
        kagglehub.dataset_download(DATASET, path=name, output_dir=str(RAW_DIR))

    still_missing = find_missing_files()

    if still_missing:
        raise FileNotFoundError(
            f"Download finished but these files are still missing: {still_missing}"
        )

    print("Download complete ")


if __name__ == "__main__":
    ensure_raw_files()
