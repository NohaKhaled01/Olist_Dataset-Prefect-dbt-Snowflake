from prefect_snowflake import SnowflakeCredentials, SnowflakeConnector

# Read private key generated in the file 'private_key.pem':
with open("private_key.pem", "r") as f:
    private_key_string = f.read()

# Edit the credentials to take the private key instead of a password:
credentials = SnowflakeCredentials (
    account = "xxxxxx-xxxxxxx", #hidden for security
    user = "PIPELINE_USER",
    private_key = private_key_string,
    authenticator = 'snowflake_jwt' #authenticator to use key pair instead of normal  password
)

credentials.save("snowflake-creds", overwrite = True)

print("Credentials block 'snowflake-creds' saves successfully!")


connector = SnowflakeConnector (
    credentials = credentials,
    database = "OLIST_DB",
    warehouse = "PIPELINE_OLIST_WH",
    schema = "RAW"    
)

connector.save("olist-connector", overwrite = True)

print("Connector block 'olist-connector' saves successfully!")