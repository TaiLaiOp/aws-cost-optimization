import json
import os
from datetime import datetime, timezone

import boto3

from inventory import SCOPE, inventory
from rightsizing import analyze


def lambda_handler(event, context):
    now = datetime.now(timezone.utc)
    request_id = context.aws_request_id
    key = f"resource-inventory/{now:%Y/%m/%d}/{request_id}.json"
    log = dict(request_id=request_id, timestamp=now.isoformat(), key=key,
               status="failed", export_status="not_attempted")
    errors = {}
    try:
        return scan_and_export(event, context, now, log, errors)
    except Exception as exc:
        log.update(status="failed", error_type=type(exc).__name__)
        raise
    finally:
        # Metric error labels can contain instance IDs. Log only the operation.
        log["error_groups"] = sorted({label.split("/")[-1] for label in errors})
        print(json.dumps(log))


def scan_and_export(event, context, now, log, errors):
    region = os.getenv("AWS_REGION", "us-east-1")
    bucket = os.getenv("REPORT_BUCKET", "cost-opt-report-25110271")
    resources = inventory(boto3.client("ec2", region_name=region), errors)
    cw = boto3.client("cloudwatch", region_name=region)
    for instance in resources["ec2"]:
        instance["rightsizing"] = analyze(cw, instance, now, errors)
    counts = {kind: len(rows) for kind, rows in resources.items()}
    counts.update(
        unused_ebs=sum(v["unused"] for v in resources["ebs"]),
        unassociated_eip=sum(a["unassociated"] for a in resources["eip"]),
        # Keep the week-2 field. Scoped queries cannot confirm a missing source.
        review_snapshots=sum(s["status"] == "review_missing_source"
                             for s in resources["snapshots"]),
        unknown_snapshots=sum(s["status"] == "unknown" for s in resources["snapshots"]))
    key = log["key"]
    summary = dict(timestamp=log["timestamp"], request_id=log["request_id"],
                   region=region, scope=SCOPE, key=key,
                   counts=counts, errors=errors, status="partial" if errors else "ok")
    log.update(scan_status=summary["status"], counts=counts)
    body = json.dumps(dict(summary, resources=resources), indent=2).encode()
    owner = {}
    if isinstance(context.invoked_function_arn, str):
        owner["ExpectedBucketOwner"] = context.invoked_function_arn.split(":")[4]
    log["export_status"] = "failed"
    boto3.client("s3", region_name=region).put_object(
        Bucket=bucket, Key=key, Body=body, ContentType="application/json",
        ServerSideEncryption="AES256", **owner)
    log.update(status=summary["status"], export_status="ok")
    if isinstance(event, dict) and event.get("details") is True:
        return dict(summary, resources=resources)
    return summary
