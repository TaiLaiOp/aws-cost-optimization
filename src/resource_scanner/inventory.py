import os

from botocore.exceptions import BotoCoreError, ClientError

SCOPE = {"Project": "CostOptimization", "Owner": os.environ.get("OWNER", "25110271")}
FILTERS = [{"Name": "tag:" + k, "Values": [v]} for k, v in SCOPE.items()]


def read(errors, label, action):
    try:
        return action()
    except ClientError as exc:
        errors[label] = exc.response["Error"]["Code"]
    except BotoCoreError as exc:
        errors[label] = type(exc).__name__
    return None


def collect(ec2, method, field, **kwargs):
    if ec2.can_paginate(method):
        pages = ec2.get_paginator(method).paginate(**kwargs)
    else:
        pages = [getattr(ec2, method)(**kwargs)]
    return [item for page in pages for item in page.get(field, [])]


def scoped(item):
    tags = {t["Key"]: t["Value"] for t in item.get("Tags", [])}
    return SCOPE.items() <= tags.items()


def snapshot_status(snap, volumes, images):
    if snap["State"] != "completed":
        return "pending_or_error"
    if images is None:
        return "unknown"
    if any(d.get("Ebs", {}).get("SnapshotId") == snap["SnapshotId"]
           for image in images for d in image.get("BlockDeviceMappings", [])):
        return "ami_dependency"
    source = snap.get("VolumeId")
    if volumes is None or not source or source == "vol-ffffffff":
        return "unknown"
    if any(v["VolumeId"] == source for v in volumes):
        return "source_present"
    # A source outside the tag scope is indistinguishable from a deleted one.
    return "unknown"


def inventory(ec2, errors):
    def query(method, field, **args):
        return read(errors, method, lambda: collect(ec2, method, field, Filters=FILTERS, **args))

    def tagged(method, field, **args):
        rows = query(method, field, **args)
        return None if rows is None else [row for row in rows if scoped(row)]

    reservations = query("describe_instances", "Reservations")
    instances = [i for r in reservations or [] for i in r["Instances"] if scoped(i)]
    volumes = tagged("describe_volumes", "Volumes")
    addresses = tagged("describe_addresses", "Addresses")
    snaps = tagged("describe_snapshots", "Snapshots", OwnerIds=["self"])
    images = tagged("describe_images", "Images", Owners=["self"], IncludeDisabled=True,
                    IncludeDeprecated=True) if snaps else []
    return {
        "ec2": [dict(id=i["InstanceId"], type=i["InstanceType"], state=i["State"]["Name"])
                for i in instances],
        "ebs": [dict(id=v["VolumeId"], gib=v["Size"], type=v["VolumeType"], state=v["State"],
                     unused=v["State"] == "available" and v.get("Attachments") == [])
                for v in volumes or []],
        "eip": [dict(id=a["AllocationId"], unassociated=not any(a.get(k) for k in
                      ("AssociationId", "NetworkInterfaceId", "InstanceId", "PrivateIpAddress")))
                for a in addresses or []],
        "snapshots": [dict(id=s["SnapshotId"], source=s.get("VolumeId"), state=s["State"],
                           status=snapshot_status(s, volumes, images),
                           backup_sharing_retention="unknown")
                      for s in snaps or []],
    }
