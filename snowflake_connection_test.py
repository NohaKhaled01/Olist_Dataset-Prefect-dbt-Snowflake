# Testing the connection to Snowflake after setting the public/private key pair

from prefect_snowflake import SnowflakeConnector

# Load your updated block
connector = SnowflakeConnector.load("olist-connector")

# Try to connect
with connector.get_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT CURRENT_USER(), CURRENT_ROLE()")
    print(cursor.fetchone())