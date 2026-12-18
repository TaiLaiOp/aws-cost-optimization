import json
import os
from datetime import datetime, timezone

import boto3

from inventory import SCOPE, inventory
from rightsizing import analyze


def lambda_handler(event, context):
    now = datetime.now(timezone.utc)
    region = os.getenv("AWS_REGION", "us-east-1")
    bucket = os.getenv("REPORT_BUCKET", "cost-opt-report-25110271")
    errors = {}
    resources = inventory(boto3.client("ec2", region_name=region), errors)
    cw = boto3.client("cloudwatch", region_name=region)
    for instance in resources["ec2"]:
        instance["rightsizing"] = analyze(cw, instance, now, errors)
    counts = {kind: len(rows) for kind, rows in resources.items()}
    counts.update(
        unused_ebs=sum(v["unused"] for v in resources["ebs"]),
        unassociated_eip=sum(a["unassociated"] for a in resources["eip"]),
        review_snapshots=sum(s["status"] == "review_missing_source"
                             for s in resources["snapshots"]))
    key = f"resource-inventory/{now:%Y/%m/%d}/{context.aws_request_id}.json"
    summary = dict(timestamp=now.isoformat(), region=region, scope=SCOPE, key=key,
                   counts=counts, errors=errors, status="partial" if errors else "ok")
    body = json.dumps(dict(summary, resources=resources), indent=2).encode()
    owner = {}
    if isinstance(context.invoked_function_arn, str):
        owner["ExpectedBucketOwner"] = context.invoked_function_arn.split(":")[4]
    boto3.client("s3", region_name=region).put_object(
        Bucket=bucket, Key=key, Body=body, ContentType="application/json",
        ServerSideEncryption="AES256", **owner)
    print(json.dumps(summary))
    if isinstance(event, dict) and event.get("details") is True:
        return dict(summary, resources=resources)
    return summary
