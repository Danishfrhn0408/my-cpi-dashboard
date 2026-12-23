import io
import boto3
import pandas as pd
from botocore.config import Config

s3 = boto3.client(
    "s3",
    config=Config(s3={"addressing_style": "path"}),
)

obj = s3.get_object(Bucket="cpi-data", Key="raw/cpi.parquet")
df = pd.read_parquet(io.BytesIO(obj["Body"].read()))
df["date"] = pd.to_datetime(df["date"])

print("Baris dari S3:", len(df))
print("Bulan terkini:", df["date"].max())
print(df[df["division"] == "overall"].nlargest(3, "date")[["date", "state", "index"]])
