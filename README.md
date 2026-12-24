# Olist e-commerce lakehouse

An end-to-end data pipeline that turns the raw [Olist Brazilian e-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into a tested star schema, so analysts can answer questions about revenue, delivery delays and customer reviews by region and product category.

The project is built in three versions:

| Version | Scope | Status |
| --- | --- | --- |
| v1 | Star schema on PostgreSQL, transformed and tested with dbt | In progress |
| v2 | Lakehouse on Azure: ADLS Gen2, Data Factory, Azure Databricks, Unity Catalog, Terraform | Planned |
| v3 | Real-time delivery events with Azure Event Hubs and Spark Structured Streaming | Planned |

## Architecture (v1)

```text
Olist CSV files (9)
        │  Python load script
        ▼
┌──────────────────────── PostgreSQL (olist) ────────────────────────┐
│  raw       the 9 source tables, loaded as-is           (bronze)    │
│     │  dbt                                                          │
│     ▼                                                               │
│  staging   cleaned, typed and renamed data             (silver)    │
│     │  dbt                                                          │
│     ▼                                                               │
│  marts     star schema: facts and dimensions           (gold)      │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
SQL analysis
```

The three schemas follow the dbt layer convention and map to the bronze, silver and gold layers used in v2.

## Tech stack (v1)

| Tool | Role |
| --- | --- |
| PostgreSQL 16 | Database, run with Docker Compose |
| Python 3.12 and uv | Downloads the raw files and loads them into the `raw` schema |
| dbt | Transformations, tests and documentation |
| Git and GitHub | Version control |

## Project structure

```text
.
├── data/raw/          Olist CSV files (downloaded, not committed)
├── sql/init/          SQL run when the database is first created
├── ingestion/         Scripts that download the raw files and load them into PostgreSQL
├── dbt/               dbt project: staging and marts models
├── infrastructure/    Terraform for Azure (v2)
├── tests/             Python unit tests
├── docs/              Exploration notes, data model, data issues, images
├── docker-compose.yaml
├── .env.example       Template for the database credentials
└── README.md
```

## How to run

**Requirements:** Docker (Docker Desktop or OrbStack), Git, [uv](https://docs.astral.sh/uv/)

uv installs the right Python version (3.12) automatically.

**1. Clone the repo and set the credentials**

```bash
git clone https://github.com/elouardyabderrahim/Olist-e-commerce-lakehouse.git
cd Olist-e-commerce-lakehouse
cp .env.example .env    # then set your own password in .env
```

**2. Download the data**

```bash
uv sync                                   # installs Python 3.12 and the dependencies
uv run python ingestion/download_raw.py   # downloads only the files missing from data/raw/
```

No Kaggle account is needed. The script checks `data/raw/` for the 9 expected files, downloads only the missing ones, then checks again. Expected output when one file is missing:


![Output of download_raw.py when one file is missing](docs/images/messing_file.png)

**3. Start PostgreSQL**

```bash
docker compose up -d
docker ps               # wait until olis-db shows (healthy)
```

On first start, the script in `sql/init/` creates the `raw`, `staging` and `marts` schemas.

**4. Check the database**

```bash
docker compose exec postgres psql -U olist -d olist -c "\dn"
```

## Data

About 100,000 orders placed on the Olist marketplace in Brazil between 2016 and 2018, in 9 related tables:

| File | Content |
| --- | --- |
| olist_orders_dataset.csv | One row per order: status and timestamps |
| olist_order_items_dataset.csv | Items in each order: product, seller, price, freight |
| olist_order_payments_dataset.csv | Payments per order (an order can have several) |
| olist_order_reviews_dataset.csv | Customer review scores and comments |
| olist_customers_dataset.csv | Customers and their location |
| olist_sellers_dataset.csv | Sellers and their location |
| olist_products_dataset.csv | Products and their category |
| product_category_name_translation.csv | Category names, Portuguese to English |
| olist_geolocation_dataset.csv | Zip codes with latitude and longitude |

## Design decisions

- **Three schemas, one per layer.** `raw` keeps the source data unchanged so any later layer can be rebuilt from it.
- **`marts` as the final layer.** dbt convention for business-facing models; here it holds the sales data mart, modeled as a star schema.
- **Secrets stay out of Git.** Credentials live in `.env`, which is ignored; `.env.example` documents the variables.
- **Download only what is missing.** The download script is idempotent: a second run downloads nothing, and it fails loudly if a file is still missing after the download.

Data model details: to be written in `docs/data_model.md`.

## Results

To be written: row counts per table, dbt test results, example queries.
