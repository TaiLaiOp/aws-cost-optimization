import json
import unittest
from unittest.mock import Mock, patch

import boto3
from botocore.stub import Stubber

from lambda_function import lambda_handler


@patch.dict("os.environ", REPORT_BUCKET="test-bucket", AWS_REGION="us-east-1")
class Lambda(unittest.TestCase):
    def test_pagination_partial_and_json(self):
        ec2 = boto3.client("ec2", region_name="us-east-1",
                           aws_access_key_id="test", aws_secret_access_key="test")
        s3 = Mock()
        with Stubber(ec2) as stub, patch("lambda_function.boto3.client",
                                         side_effect=[ec2, Mock(), s3]):
            stub.add_response("describe_instances", {"NextToken": "page2"})
            stub.add_response("describe_instances", {})
            stub.add_client_error("describe_volumes", "UnauthorizedOperation")
            stub.add_response("describe_addresses", {})
            stub.add_response("describe_snapshots", {"Snapshots": [
                dict(SnapshotId="snap-test", VolumeId="vol-test", State="completed",
                     Tags=[dict(Key="Project", Value="CostOptimization"),
                           dict(Key="Owner", Value="25110271")])]})
            stub.add_response("describe_images", {})
            result = lambda_handler({}, Mock(aws_request_id="test"))
            stub.assert_no_pending_responses()
        self.assertEqual(result["status"], "partial")
        args = s3.put_object.call_args.kwargs
        self.assertEqual(args["Bucket"], "test-bucket")
        self.assertTrue(args["Key"].endswith("/test.json"))
        data = json.loads(args["Body"])
        self.assertEqual(data["resources"]["snapshots"][0]["status"], "unknown")

    def test_upload_failure_propagates(self):
        s3 = Mock()
        s3.put_object.side_effect = RuntimeError("upload failed")
        with patch("lambda_function.boto3.client", side_effect=[Mock(), Mock(), s3]), \
             patch("lambda_function.inventory", return_value=dict(ec2=[], ebs=[], eip=[], snapshots=[])):
            with self.assertRaises(RuntimeError):
                lambda_handler({}, Mock(aws_request_id="test"))
