import json
import unittest
from unittest.mock import Mock, patch

import boto3
from botocore.stub import Stubber

from lambda_function import lambda_handler


@patch.dict("os.environ", REPORT_BUCKET="test-bucket", AWS_REGION="us-east-1")
class Lambda(unittest.TestCase):
    @patch("builtins.print")
    def test_scan_failure_before_export(self, output):
        def fail_scan(ec2, errors):
            errors["i-private/CPUUtilization"] = "AccessDenied"
            raise RuntimeError("private diagnostic")

        with patch("lambda_function.boto3.client") as client, \
             patch("lambda_function.inventory", side_effect=fail_scan):
            with self.assertRaises(RuntimeError):
                lambda_handler({}, Mock(aws_request_id="test"))
            client.assert_called_once_with("ec2", region_name="us-east-1")
        raw = output.call_args.args[0]
        log = json.loads(raw)
        self.assertEqual(log["status"], "failed")
        self.assertEqual(log["export_status"], "not_attempted")
        self.assertEqual(log["error_groups"], ["CPUUtilization"])
        self.assertNotIn("private", raw)

    @patch("builtins.print")
    def test_success_log_and_details(self, output):
        resources = dict(ec2=[], ebs=[], eip=[], snapshots=[])
        ctx = Mock(aws_request_id="req", invoked_function_arn="arn:aws:lambda:us-east-1:123456789012:function:test")
        for details in (False, True):
            s3 = Mock()
            with patch("lambda_function.boto3.client", side_effect=[Mock(), Mock(), s3]), \
                 patch("lambda_function.inventory", return_value=resources):
                result = lambda_handler({"details": details, "token": "secret"}, ctx)
            output.assert_called_once()
            raw = output.call_args.args[0]
            log = json.loads(raw)
            args = s3.put_object.call_args.kwargs
            data = json.loads(args["Body"])
            self.assertEqual(args["ExpectedBucketOwner"], "123456789012")
            self.assertEqual(args["ServerSideEncryption"], "AES256")
            for record in (log, result, data):
                self.assertEqual(record["request_id"], "req")
                self.assertEqual(record["key"], args["Key"])
                self.assertEqual(record["status"], "ok")
            self.assertEqual("resources" in result, details)
            self.assertEqual(log["export_status"], "ok")
            self.assertNotIn("secret", raw)
            self.assertNotIn("123456789012", raw)
            output.reset_mock()

    @patch("builtins.print")
    def test_pagination_partial_and_json(self, output):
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
        log = json.loads(output.call_args.args[0])
        self.assertEqual(log["status"], "partial")
        self.assertEqual(log["export_status"], "ok")
        self.assertEqual(log["error_groups"], ["describe_volumes"])
        self.assertEqual(log["counts"]["unknown_snapshots"], 1)
        args = s3.put_object.call_args.kwargs
        self.assertEqual(args["Bucket"], "test-bucket")
        self.assertTrue(args["Key"].endswith("/test.json"))
        data = json.loads(args["Body"])
        self.assertEqual(data["resources"]["snapshots"][0]["status"], "unknown")

    @patch("builtins.print")
    def test_upload_failure_propagates(self, output):
        s3 = Mock()
        s3.put_object.side_effect = RuntimeError("upload failed")
        with patch("lambda_function.boto3.client", side_effect=[Mock(), Mock(), s3]), \
             patch("lambda_function.inventory", return_value=dict(ec2=[], ebs=[], eip=[], snapshots=[])):
            with self.assertRaises(RuntimeError):
                lambda_handler({}, Mock(aws_request_id="test"))
        log = json.loads(output.call_args.args[0])
        self.assertEqual(log["status"], "failed")
        self.assertEqual(log["export_status"], "failed")
        self.assertEqual(log["scan_status"], "ok")
        self.assertEqual(log["error_type"], "RuntimeError")
        self.assertNotIn("upload failed", output.call_args.args[0])
