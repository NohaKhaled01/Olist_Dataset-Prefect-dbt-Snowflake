from prefect import task, flow, get_run_logger
from prefect_dbt import PrefectDbtRunner, PrefectDbtSettings
from pathlib import Path

# %% Running the dbt layer
@task(retries = 3, retry_delay_seconds = 10)
def run_dbt_transformations():
    logger = get_run_logger()
    logger.info("Starting dbt transformations...")

    PrefectDbtRunner(
        settings=PrefectDbtSettings(
            project_dir="olist_dbt",
            profiles_dir="."
        )
    ).invoke(["build"])

    logger.info("dbt run completed successfully!")

@flow
def olist_transformation_flow():
    logger = get_run_logger()
    logger.info('Starting olist transformation flow')

    run_dbt_transformations()
    
    logger.info("dbt transformations complete!")
    
    logger.info("Full ETL pipeline complete!")

    