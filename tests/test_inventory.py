import unittest
from unittest.mock import Mock

from inventory import SCOPE, inventory, snapshot_status


class Inventory(unittest.TestCase):
    def test_scope_and_attachments(self):
        ec2 = Mock()
        ec2.can_paginate.return_value = False
        tags = [dict(Key=k, Value=v) for k, v in SCOPE.items()]
        ec2.describe_instances.return_value = {}
        ec2.describe_snapshots.return_value = {}
        volume = dict(VolumeId="v", Tags=tags, Size=1, VolumeType="gp3",
                      State="available", Attachments=[])
        ec2.describe_volumes.return_value = dict(Volumes=[
            volume, dict(volume, Tags=[]), dict(volume, Attachments=[{}]),
            dict(volume, State="in-use")])
        ip = dict(AllocationId="ip", Tags=tags)
        ec2.describe_addresses.return_value = dict(Addresses=[
            ip, dict(ip, NetworkInterfaceId="eni"), dict(ip, AssociationId="a")])
        data = inventory(ec2, {})
        self.assertEqual([v["unused"] for v in data["ebs"]], [True, False, False])
        self.assertEqual([a["unassociated"] for a in data["eip"]], [True, False, False])

    def test_snapshot_dependencies(self):
        s = dict(SnapshotId="s", VolumeId="v", State="completed")
        ami = dict(BlockDeviceMappings=[dict(Ebs=dict(SnapshotId="s"))])
        self.assertEqual(snapshot_status(s, [], [ami]), "ami_dependency")
        self.assertEqual(snapshot_status(s, [], None), "unknown")
        self.assertEqual(snapshot_status(s, [dict(VolumeId="v")], []), "source_present")
        self.assertEqual(snapshot_status(s, [], []), "unknown")

    def test_all_queries_scoped_and_dependencies_filtered(self):
        ec2 = Mock()
        ec2.can_paginate.return_value = False
        tags = [dict(Key=k, Value=v) for k, v in SCOPE.items()]
        ec2.describe_instances.return_value = {"Reservations": [
            {"Instances": [{"Tags": tags[:1]}]}]}
        ec2.describe_volumes.return_value = {"Volumes": [
            dict(VolumeId="v", Tags=tags[1:])]}
        ec2.describe_addresses.return_value = {"Addresses": [{"Tags": []}]}
        ec2.describe_snapshots.return_value = {"Snapshots": [
            dict(SnapshotId="s", VolumeId="v", State="completed", Tags=tags),
            dict(Tags=tags[:1])]}
        ec2.describe_images.return_value = {"Images": [
            dict(Tags=tags[:1], BlockDeviceMappings=[dict(Ebs=dict(SnapshotId="s"))])]}
        result = inventory(ec2, {})
        for kind in ("instances", "volumes", "addresses", "snapshots", "images"):
            args = getattr(ec2, "describe_" + kind).call_args.kwargs
            self.assertEqual(args["Filters"], [
                {"Name": "tag:Project", "Values": ["CostOptimization"]},
                {"Name": "tag:Owner", "Values": ["25110271"]}])
        for kind in ("ec2", "ebs", "eip"):
            self.assertEqual(result[kind], [])
        self.assertEqual([s["status"] for s in result["snapshots"]], ["unknown"])
