import io, json, zipfile
import boto3

NAME = "cpi-arah"
lam = boto3.client("lambda")

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    z.write("lambda/handler.py", "handler.py")

try:
    lam.delete_function(FunctionName=NAME)
except lam.exceptions.ResourceNotFoundException:
    pass

lam.create_function(
    FunctionName=NAME,
    Runtime="python3.12",
    Role="arn:aws:iam::000000000000:role/lambda-role",
    Handler="handler.handler",
    Code={"ZipFile": buf.getvalue()},
)
lam.get_waiter("function_active_v2").wait(FunctionName=NAME)
print("Lambda sedia:", NAME)

for ev in [{"index": 144.7, "index_lepas": 144.5}, {"index": 141.6, "index_lepas": 141.7}]:
    r = lam.invoke(FunctionName=NAME, Payload=json.dumps(ev))
    print(ev, "->", json.loads(r["Payload"].read()))
