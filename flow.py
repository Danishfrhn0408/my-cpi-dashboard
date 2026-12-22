from prefect import flow, task
from prefect.schedules import Cron
import etl

@task(retries=3, retry_delay_seconds=10)
def extract():
    return etl.extract()

@task(retries=3, retry_delay_seconds=10)
def extract_lookup():
    return etl.extract_lookup()

@task
def transform(df):
    return etl.transform(df)

@task
def load(df, lookup):
    etl.load(df, lookup)

@flow(name="cpi-etl", log_prints=True)
def cpi_etl():
    raw = extract.submit()
    lookup = extract_lookup.submit()
    load(transform(raw), lookup)

if __name__ == "__main__":
    cpi_etl.serve(name="harian", schedules=[Cron("0 6 * * *", timezone="Asia/Kuala_Lumpur")])
