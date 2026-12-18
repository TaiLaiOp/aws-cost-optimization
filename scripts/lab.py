"""Run from repo root in CloudShell or with temporary Learner Lab credentials."""
import argparse
import io
import json
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

import boto3
from botocore.exceptions import ClientError

RULE = json.loads(Path("infra/s3/demo.json").read_text())
FUNCTION = "cost-opt-resource-scanner"


def package():
    data = io.BytesIO()
    with ZipFile(data, "w") as archive:
        for path in Path("src/resource_scanner").glob("*.py"):
            archive.write(path, path.name)
    return data.getvalue()


def lifecycle(s3, bucket):
    prefix = RULE["Filter"]["Prefix"]
    try:
        rules = s3.get_bucket_lifecycle_configuration(Bucket=bucket)["Rules"]
    except ClientError as error:
        if error.response["Error"]["Code"] != "NoSuchLifecycleConfiguration":
            raise
        rules = []
    if not rules:
        if s3.list_objects_v2(Bucket=bucket, Prefix=prefix, MaxKeys=1).get("Contents"):
            raise ValueError("Demo prefix already in use")
        s3.put_bucket_lifecycle_configuration(Bucket=bucket, LifecycleConfiguration={"Rules": [RULE]})
        rules = s3.get_bucket_lifecycle_configuration(Bucket=bucket)["Rules"]
    if RULE not in rules:
        raise ValueError("Existing rules preserved. Review manually before merging.")
    token = uuid4().hex + ".txt"
    for key in (prefix + token, "demo-control/" + token):
        s3.put_object(Bucket=bucket, Key=key, Body=b"week 2 lifecycle test")
        meta = s3.head_object(Bucket=bucket, Key=key)
        print(key, meta["LastModified"], meta.get("Expiration", "no expiry reported"))


def deploy(client, bucket):
    args = dict(FunctionName=FUNCTION)
    config = client.get_function_configuration(**args)
    if config["Runtime"] != "python3.12" or not config["Role"].endswith("/LabRole"):
        raise ValueError("Unexpected runtime or role")
    env = config.get("Environment", {})
    if "Error" in env:
        raise ValueError("Cannot read existing environment")
    variables = dict(env.get("Variables", {}), REPORT_BUCKET=bucket)
    waiter = client.get_waiter("function_updated_v2")
    change = client.update_function_code(**args, ZipFile=package(), RevisionId=config["RevisionId"])
    waiter.wait(**args)
    client.update_function_configuration(**args, RevisionId=change["RevisionId"],
        Handler="lambda_function.lambda_handler", Timeout=60, MemorySize=256,
        Environment={"Variables": variables})
    waiter.wait(**args)
    response = client.invoke(**args, Payload=b"{}")
    result = json.load(response["Payload"])
    if "FunctionError" in response:
        raise RuntimeError(result.get("errorType", "Lambda failed"))
    print(json.dumps(result, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["package", "check", "deploy", "lifecycle"])
    parser.add_argument("--bucket", default="cost-opt-report-25110271")
    args = parser.parse_args()
    if args.action == "package":
        Path("scanner.zip").write_bytes(package())
        return
    session = boto3.Session(region_name="us-east-1")
    s3 = session.client("s3")
    client = session.client("lambda")
    account = session.client("sts").get_caller_identity()["Account"]
    s3.head_bucket(Bucket=args.bucket, ExpectedBucketOwner=account)
    if args.action == "check":
        config = client.get_function_configuration(FunctionName=FUNCTION)
        print({key: config[key] for key in ("Runtime", "Timeout", "Handler", "MemorySize")})
    elif args.action == "lifecycle":
        lifecycle(s3, args.bucket)
    else:
        result = deploy(client, args.bucket)
        data = json.load(s3.get_object(Bucket=args.bucket, Key=result["key"])["Body"])
        if data["counts"] != result["counts"]:
            raise ValueError("Unexpected S3 report")
        print("Verified S3 JSON", data["status"])


if __name__ == "__main__":
    main()
