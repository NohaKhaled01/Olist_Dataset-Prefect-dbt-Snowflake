# %%
from prefect import task, flow, get_run_logger
import pandas as pd
from prefect_snowflake import SnowflakeConnector
from snowflake.connector.pandas_tools import write_pandas
import os
from pathlib import Path

# %% current directory
@task()
def get_dir():
    logger = get_run_logger()
    logger.info('Getting files directory')
    
    curr_dir = os.getcwd()
    olist_raw_folder = 'OlistRawTables' #Easily change-able
    olist_raw_dir = os.path.join(curr_dir, olist_raw_folder)
    
    logger.info(f'Directory fetching successful. Directory: {olist_raw_dir}')

    return olist_raw_dir

# %% read the csvs
@task()
def read_file(olist_raw_dir):
    logger = get_run_logger()
    logger.info('reading files')

    csv_files = []
    for file in os.listdir(olist_raw_dir):
        file_dir = os.path.join(olist_raw_dir, file)
        if os.path.isfile(file_dir) and file.lower().endswith('.csv'):
            csv_files.append(file_dir)
        else:
            logger.info('File not a csv, skipping')
    return csv_files

# %% push csvs to snowflake
@task(retries = 3, retry_delay_seconds = 5)
def push_to_snowflake(file_path):
    logger = get_run_logger()

    file_name = os.path.basename(file_path)
    table_name = file_name.replace('.csv', '').replace('.CSV', '').upper()
    
    logger.info(f"Pushing file {file_name} as table {table_name} into snowflake")

    df = pd.read_csv(file_path)
    
    connector = SnowflakeConnector.load("olist-connector")

    with connector.get_connection() as conn:
        success, num_chunks, num_rows, output = write_pandas(
            conn=conn,
            df=df,
            table_name=table_name,
            auto_create_table=True,
            quote_identifiers=False,
            overwrite=True # Drops and recreates the table each time 
        )
        
        if not success:
            raise Exception(f"Failed to write {file_name} to Snowflake.")
            
    logger.info(f"Successfully loaded {num_rows} rows into {table_name}.")

# %% ingestion flow
@flow()
def olist_ingestion_flow():
    logger = get_run_logger()
    logger.info('Starting olist ingestion flow')

    olist_raw_dir = get_dir()
    csv_files = read_file(olist_raw_dir)

    # Crash the flow in case of any ingestion failes:
    push_to_snowflake.map(csv_files).result()

    logger.info("Ingestion Flow Complete!")

