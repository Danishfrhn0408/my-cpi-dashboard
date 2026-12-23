import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

ENDPOINT = "http://localhost:4566"   # Floci. Buang baris endpoint_url untuk AWS sebenar.
BUCKET = "cpi-data"
REGION = "ap-southeast-1"            # Singapura, region AWS terdekat dengan Malaysia

s3 = boto3.client(
    "s3",
    endpoint_url=ENDPOINT,
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name=REGION,
    config=Config(s3={"addressing_style": "path"}),
)

try:
    s3.create_bucket(Bucket=BUCKET, CreateBucketConfiguration={"LocationConstraint": REGION})
    print("Bucket dicipta:", BUCKET)
except ClientError as e:
    if e.response["Error"]["Code"] in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
        print("Bucket dah wujud:", BUCKET)
    else:
        raise

s3.upload_file("cpi.parquet", BUCKET, "raw/cpi.parquet")
print("Dimuat naik: raw/cpi.parquet")

for obj in s3.list_objects_v2(Bucket=BUCKET).get("Contents", []):
    print(" -", obj["Key"], obj["Size"], "bytes")
