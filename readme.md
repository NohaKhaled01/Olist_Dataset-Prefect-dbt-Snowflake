# Olist E-Commerce Orchestrated ELT Pipeline

An ELT orchestrated data pipeline built on the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) using Prefect, dbt and Snowflake. Final analytics tables are to be consumed by BI tools.

This project is built on top of an earlier dbt implementation done on the same Olist dataset. The goal was to continue learning the modern analytics-engineering workflow; orchestrating and automating the data processing from when the data lands to the BI report/dashboard. I borrowed the dbt project from the previous project, connected it to Snowflake and ran it with Prefect.

> **Companion project:** [Olist Dataset - dbt Project](https://github.com/NohaKhaled01/Olist_Dataset-dbtProject) — the dbt work where I built the dbt transformation layer, creating an analytical star schema to be consumed by BI tools.

## Architecture

```text
[Local CSVs]
     │
     ▼
[Python (Pandas) + Prefect] ──(Ingestion)──► [Snowflake (RAW Schema)]
                                                        │
                                                        ▼
[Prefect Automations] ◄──(Triggers)── [dbt + Prefect] ──(Transformation)──► [Snowflake (ANALYTICS Schema)]
                                                                                   │
                                                                                   ▼
                                                                             [BI Dashboard]
```

## Tech Stack

- **Orchestration:** Prefect (Self-Hosted Server + Dockerized Worker)
- **Ingestion:** Python, Pandas, `snowflake-connector-python`
- **Data Warehouse:** Snowflake
- **Transformation:** dbt (Data Build Tool)
- **Infrastructure:** Docker, `prefect.yaml` (Infrastructure as Code)
- **Visualization:** Power BI
- **Security:** RSA Key Pair Authentication, Prefect Blocks

## Key Features

- **Event-Driven Orchestration:** Utilizes Prefect Automations to automatically trigger the dbt transformation flow the moment the Python ingestion flow successfully completes.
- **Granular Observability:** Uses the `prefect-dbt` integration to map every single dbt model and data test to a native Prefect task run, allowing for real-time, model-level debugging in the Prefect UI.
- **Containerized Execution:** The Prefect Worker is packaged in a custom Docker image containing all system dependencies, Python libraries, and dbt configurations, ensuring reproducible execution environments.
- **Secure by Design:**
  - Zero hardcoded credentials. Snowflake connections use RSA Key Pair authentication to bypass MFA for automated pipelines.
  - Credentials are securely managed using Prefect Blocks.
- **Infrastructure as Code (IaC):** Deployments, schedules, and work pool assignments are version-controlled using a `prefect.yaml` file, moving orchestration away from Python scripts and into a declarative configuration.
- **Modular dbt Project:** Follows dbt best practices with distinct staging, intermediate, and marts layers, utilizing a custom `generate_schema_name` macro for clean schema separation in Snowflake.

## Repository Structure

```text
├── Docker/                         # Docker files directory
│   ├── Dockerfile                  # Recipe for building the Prefect Worker image
│   ├── .dockerignore               # Files excluded from the Docker build
├── olist_dbt/                      # dbt project directory
│   ├── models/
│   │   ├── staging/                # Cleansed and casted raw data
│   │   ├── intermediate/           # Joins and business logic
│   │   └── marts/                  # Final Fact and Dimension tables
│   ├── macros/                     # Custom dbt macros (schema routing)
│   ├── seeds/                      # Static reference data
│   └── dbt_project.yml             # dbt configuration
├── PowerBI/                        # PowerBI Snapshots
│   ├── olist-snowflake-powerbi.png # Sample dashboard in PowerBI
│   └── olist-snowflake-powerbi-tables.png       # Relationships between imported tables in PowerBI
├── olist_ingestion_map.py          # Prefect flow for loading CSVs to Snowflake
├── olist_transformation.py         # Prefect flow for orchestrating dbt
├── PublicPrivatekey.py             # Private-Public key generator for Snowflake's MFA
├── prefect_snowflake_connection_keys.py         # Prefect Blocks configuration to Snowflake
├── snowflake_connection_test.py    # Testing snowflake connection
├── prefect.yaml                    # Infrastructure as Code for deployments
├── requirements.txt                # Python dependencies
```

## The Pipeline Breakdown

### 1. Ingestion (`olist_ingestion.py`)

- Dynamically scans the `OlistRawTables` directory for `.csv` files.
- Uses Pandas to read the data and `write_pandas` to bulk-load the data into Snowflake's `RAW` schema.
- Utilizes `.map()` for concurrent file processing (where applicable) and includes robust error handling and retry logic for network blips.

### 2. Transformation (`olist_transformation.py`)

- Uses `PrefectDbtRunner` to execute `dbt build`.
- dbt compiles the SQL models and runs data quality tests (e.g., `unique`, `not_null`).
- Data flows through `STAGING` → `INTERMEDIATE` → `ANALYTICS` schemas.
- The final `ANALYTICS` schema contains a Star Schema (Fact and Dimension tables) ready for BI consumption.

### 3. Deployment & Execution

- The Prefect Server runs locally (or can be hosted on a cloud VM).
- A Dockerized Prefect Worker polls the `olist-etl-pool` for work.
- Deployments are managed entirely via `prefect.yaml`.

## How to Run Locally

> **Note:** This project requires active Snowflake and Prefect environments.

1. **Clone the repository:**

   ```bash
   git clone https://github.com/your-username/olist-prefect-pipeline.git
   cd olist-prefect-pipeline
   ```

2. **Start the Prefect Server & Worker:**

   ```bash
   # Start the local Prefect Server
   prefect server start

   # In a new terminal, build and start the Dockerized Worker
   docker build -t olist-prefect-worker .
   docker run -it -v /var/run/docker.sock:/var/run/docker.sock -e PREFECT_API_URL=http://host.docker.internal:4200/api olist-prefect-worker prefect worker start --pool olist-docker-pool --type docker
   ```

3. **Deploy the Flows:**

   ```bash
   prefect deploy --all
   ```

4. **Run the Pipeline:**

   Navigate to <http://127.0.0.1:4200> in your browser, go to the **Deployments** tab, and trigger the `olist-ingestion-deployment`.

## Future Enhancements (Roadmap)

- Break down the transformation script into multiple scripts, and add more specific error messages where possible, to make debugging easier.
- Add custom caching policies to the ingestion script to avoid re-uploading unchanged CSVs.
- Migrate the entire stack to Azure (Prefect Server on Azure Container Apps, Worker pulling from Azure Container Registry).
- Implement CI/CD via GitHub Actions to automatically run `prefect deploy --all` on merge to `main`.

---

*Built as a comprehensive deep-dive into modern data engineering, orchestration, and analytics engineering practices.*