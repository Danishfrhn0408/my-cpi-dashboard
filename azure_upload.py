import os
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceExistsError

CONTAINER = "cpi-data"
svc = BlobServiceClient.from_connection_string(os.environ["AZURE_STORAGE_CONNECTION_STRING"])

try:
    svc.create_container(CONTAINER)
    print("Container dicipta:", CONTAINER)
except ResourceExistsError:
    print("Container dah wujud:", CONTAINER)

blob = svc.get_blob_client(CONTAINER, "raw/cpi.parquet")
with open("cpi.parquet", "rb") as f:
    blob.upload_blob(f, overwrite=True)
print("Dimuat naik: raw/cpi.parquet")

for b in svc.get_container_client(CONTAINER).list_blobs():
    print(" -", b.name, b.size, "bytes")
