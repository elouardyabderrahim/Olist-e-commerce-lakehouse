
## 1. Shell and Git
 
### Create folders with `mkdir -p`
 
```bash
mkdir -p data/raw sql/init ingestion dbt infrastructure tests docs
```
 
- `-p` creates parent folders too (`data`, then `data/raw`).
- It doesn't complain if a folder already exists.
 
### Keep an empty folder in Git with `.gitkeep`
 
Git doesn't track empty folders. An empty `.gitkeep` file inside a folder makes Git keep it.
 
```bash
touch data/raw/.gitkeep
```
 
### Ignore a folder's content but keep the folder
 
In `.gitignore`:
 
```gitignore
data/raw/*
!data/raw/.gitkeep
```
 
- `data/raw/*` ignores everything in `data/raw`.
- `!data/raw/.gitkeep` makes one exception, so the folder still exists on GitHub.
 
## 2. PostgreSQL init scripts in Docker
 
### How they run
 
The PostgreSQL image runs every `.sql` file in `/docker-entrypoint-initdb.d/` when it starts with an empty database. The project's `sql/init` folder is bind-mounted there:
 
```yaml
- ./sql/init:/docker-entrypoint-initdb.d:ro
```
 
- They run **only the first time**, when the data volume is empty.
- After editing a script, `docker compose down -v` is needed to rerun it. This deletes all data.
 
### Why the `01_` in the filename
 
The image runs the files in **alphabetical order**. Numbering them controls the order when more files are added:
 
```text
01_schemas.sql    schemas first
02_roles.sql      then users and permissions, which need the schemas
```
 
### Why `IF NOT EXISTS`
 
It makes the script **idempotent**: running it once or ten times gives the same result, with no "already exists" error.
 
## 3. Database layers
 
```text
olist (database)
├── raw       ← the 9 CSVs, loaded as-is          (= bronze)
├── staging   ← cleaned data                       (= silver)
└── marts     ← fact_orders, dim_customer…         (= gold)
```
 
PostgreSQL hierarchy: database → schema → table.
 
## 4. dbt layers and the name "marts"
 
### Why the schema is called `marts`
 
It's a dbt naming convention. A standard dbt project has three layers:
 
```text
models/
├── staging/       ← cleaned copies of the sources
├── intermediate/  ← reusable joins and logic
└── marts/         ← final, business-facing models
```
 
dbt uses "marts" in the original sense: final models grouped by business area. In bigger projects:
 
```text
marts/
├── sales/       fact_orders, dim_customer…
├── finance/     fact_payments…
└── marketing/   …
```
 
### Data mart vs star schema
 
They are not the same thing:
 
| | Data mart | Star schema |
| --- | --- | --- |
| Answers | What data, for whom | How the data is arranged |
| It is | A scope: data for one business area | A modeling technique: facts + dimensions |
| Example | The sales mart | fact_orders + dim_customer + dim_date |
 
A data mart is usually **built as** one or more star schemas. In this project, the `marts` schema holds one data mart (sales and orders), modeled as a star schema.
 