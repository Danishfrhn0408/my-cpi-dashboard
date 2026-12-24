import os
from google.auth.credentials import AnonymousCredentials
from google.api_core.exceptions import Conflict
from google.cloud import storage

BUCKET = "cpi-data"
client = storage.Client(
    credentials=AnonymousCredentials(),
    project="cpi-demo",
    client_options={"api_endpoint": os.environ["STORAGE_EMULATOR_HOST"]},
)

try:
    client.create_bucket(BUCKET)
    print("Bucket dicipta:", BUCKET)
except Conflict:
    print("Bucket dah wujud:", BUCKET)

bucket = client.bucket(BUCKET)
bucket.blob("raw/cpi.parquet").upload_from_filename("cpi.parquet")
print("Dimuat naik: raw/cpi.parquet")

for b in client.list_blobs(BUCKET):
    print(" -", b.name, b.size, "bytes")
