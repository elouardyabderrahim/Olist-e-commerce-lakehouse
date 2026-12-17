# Olist raw data dictionary

The 9 source tables of the [Olist Brazilian e-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), loaded as-is into the `raw` schema. About 100,000 orders placed between 2016 and 2018.

Column names are kept exactly as in the source files, including the source's misspellings (`lenght`). They are renamed in the `staging` layer.

## Relationships

```mermaid
erDiagram
  CUSTOMERS ||--o{ ORDERS : places
  ORDERS ||--o{ ORDER_ITEMS : contains
  ORDERS ||--o{ ORDER_PAYMENTS : "paid by"
  ORDERS ||--o{ ORDER_REVIEWS : "reviewed in"
  PRODUCTS ||--o{ ORDER_ITEMS : "sold as"
  SELLERS ||--o{ ORDER_ITEMS : sells
  CATEGORY_TRANSLATION ||--o{ PRODUCTS : names
  GEOLOCATION }o--o{ CUSTOMERS : "zip prefix"
  GEOLOCATION }o--o{ SELLERS : "zip prefix"
  CUSTOMERS {
    string customer_id PK
    string customer_unique_id
    string customer_zip_code_prefix
    string customer_city
    string customer_state
  }
  ORDERS {
    string order_id PK
    string customer_id FK
    string order_status
    timestamp order_purchase_timestamp
    timestamp order_approved_at
    timestamp order_delivered_carrier_date
    timestamp order_delivered_customer_date
    timestamp order_estimated_delivery_date
  }
  ORDER_ITEMS {
    string order_id PK
    int order_item_id PK
    string product_id FK
    string seller_id FK
    timestamp shipping_limit_date
    decimal price
    decimal freight_value
  }
  ORDER_PAYMENTS {
    string order_id PK
    int payment_sequential PK
    string payment_type
    int payment_installments
    decimal payment_value
  }
  ORDER_REVIEWS {
    string review_id
    string order_id FK
    int review_score
    string review_comment_title
    string review_comment_message
    timestamp review_creation_date
    timestamp review_answer_timestamp
  }
  PRODUCTS {
    string product_id PK
    string product_category_name FK
    int product_name_lenght
    int product_description_lenght
    int product_photos_qty
    int product_weight_g
    int product_length_cm
    int product_height_cm
    int product_width_cm
  }
  SELLERS {
    string seller_id PK
    string seller_zip_code_prefix
    string seller_city
    string seller_state
  }
  GEOLOCATION {
    string geolocation_zip_code_prefix
    float geolocation_lat
    float geolocation_lng
    string geolocation_city
    string geolocation_state
  }
  CATEGORY_TRANSLATION {
    string product_category_name PK
    string product_category_name_english
  }
```

| Join | Keys | Cardinality |
| --- | --- | --- |
| customers → orders | `customer_id` | 1 to many in theory; in practice 1 to 1, because each order gets a new `customer_id` |
| orders → order_items | `order_id` | 1 to many (an order can have no items, e.g. canceled) |
| orders → order_payments | `order_id` | 1 to many |
| orders → order_reviews | `order_id` | 1 to many |
| products → order_items | `product_id` | 1 to many |
| sellers → order_items | `seller_id` | 1 to many |
| category_translation → products | `product_category_name` | 1 to many |
| geolocation → customers / sellers | zip code prefix | Many to many: deduplicate geolocation first |

Types in the diagram are the target types for the `staging` layer. In `raw`, columns can be loaded as text.

## Tables

### customers

File: `olist_customers_dataset.csv` · One row = one customer **per order** · Key: `customer_id`

| Column | Type | Description |
| --- | --- | --- |
| customer_id | string | Customer key in the orders table. A new one is created for each order |
| customer_unique_id | string | The actual person. Use it to find repeat customers |
| customer_zip_code_prefix | string | First 5 digits of the zip code. Keep as text: leading zeros matter |
| customer_city | string | City name |
| customer_state | string | Brazilian state code, e.g. SP, RJ |

### orders

File: `olist_orders_dataset.csv` · One row = one order · Key: `order_id`

| Column | Type | Description |
| --- | --- | --- |
| order_id | string | Unique order identifier |
| customer_id | string | Links to customers |
| order_status | string | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| order_purchase_timestamp | timestamp | When the customer placed the order |
| order_approved_at | timestamp | When the payment was approved |
| order_delivered_carrier_date | timestamp | When the order was handed to the logistics partner |
| order_delivered_customer_date | timestamp | When the customer actually received it |
| order_estimated_delivery_date | timestamp | Delivery date promised to the customer at purchase |

### order_items

File: `olist_order_items_dataset.csv` · One row = one item line in an order · Key: `order_id` + `order_item_id`

| Column | Type | Description |
| --- | --- | --- |
| order_id | string | Links to orders |
| order_item_id | int | Sequence number of the item within the order (1, 2, 3…). Three units of one product = three rows |
| product_id | string | Links to products |
| seller_id | string | Links to sellers |
| shipping_limit_date | timestamp | Deadline for the seller to hand the item to the logistics partner |
| price | decimal | Item price |
| freight_value | decimal | Shipping cost for this item; an order's freight is split across its items |

### order_payments

File: `olist_order_payments_dataset.csv` · One row = one payment of an order · Key: `order_id` + `payment_sequential`

| Column | Type | Description |
| --- | --- | --- |
| order_id | string | Links to orders |
| payment_sequential | int | Sequence number when an order is paid with several methods |
| payment_type | string | credit_card, boleto, voucher, debit_card, not_defined |
| payment_installments | int | Number of installments chosen |
| payment_value | decimal | Amount of this payment |

### order_reviews

File: `olist_order_reviews_dataset.csv` · One row = one review · Key: to verify (`review_id` may not be unique)

| Column | Type | Description |
| --- | --- | --- |
| review_id | string | Review identifier |
| order_id | string | Links to orders. Some orders have several reviews |
| review_score | int | Customer rating from 1 to 5 |
| review_comment_title | string | Comment title, in Portuguese; often empty |
| review_comment_message | string | Comment text, in Portuguese; often empty |
| review_creation_date | timestamp | When the satisfaction survey was sent to the customer |
| review_answer_timestamp | timestamp | When the customer answered the survey |

### products

File: `olist_products_dataset.csv` · One row = one product · Key: `product_id`

| Column | Type | Description |
| --- | --- | --- |
| product_id | string | Unique product identifier |
| product_category_name | string | Category in Portuguese; links to category_translation; can be null |
| product_name_lenght | int | Number of characters in the product name (misspelled in the source) |
| product_description_lenght | int | Number of characters in the description (misspelled in the source) |
| product_photos_qty | int | Number of product photos |
| product_weight_g | int | Weight in grams |
| product_length_cm | int | Length in centimetres |
| product_height_cm | int | Height in centimetres |
| product_width_cm | int | Width in centimetres |

### sellers

File: `olist_sellers_dataset.csv` · One row = one seller · Key: `seller_id`

| Column | Type | Description |
| --- | --- | --- |
| seller_id | string | Unique seller identifier |
| seller_zip_code_prefix | string | First 5 digits of the zip code |
| seller_city | string | City name |
| seller_state | string | Brazilian state code |

### geolocation

File: `olist_geolocation_dataset.csv` · One row = one coordinate point · Key: none

| Column | Type | Description |
| --- | --- | --- |
| geolocation_zip_code_prefix | string | First 5 digits of the zip code; repeated many times |
| geolocation_lat | float | Latitude |
| geolocation_lng | float | Longitude |
| geolocation_city | string | City name; spelling varies |
| geolocation_state | string | Brazilian state code |

### category_translation

File: `product_category_name_translation.csv` · One row = one category · Key: `product_category_name`

| Column | Type | Description |
| --- | --- | --- |
| product_category_name | string | Category name in Portuguese |
| product_category_name_english | string | Category name in English |

## Known issues to check

- `customer_id` identifies an order's customer record, not a person; use `customer_unique_id` for people.
- `geolocation` has many rows per zip prefix: deduplicate before joining or customers multiply.
- `review_id` may repeat, and some orders have several reviews.
- Some orders have no items or null delivery dates (canceled, unavailable).
- Some products have a null category, and a few categories have no English translation.