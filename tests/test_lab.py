import io
import unittest
from unittest.mock import Mock
from zipfile import ZipFile

from botocore.exceptions import ClientError
from scripts.lab import lifecycle, package, RULE


class Lab(unittest.TestCase):
    def test_zip_root(self):
        with ZipFile(io.BytesIO(package())) as archive:
            self.assertEqual(set(archive.namelist()),
                             {"lambda_function.py", "inventory.py", "rightsizing.py"})

    def test_existing_rules_preserved(self):
        client = Mock()
        client.get_bucket_lifecycle_configuration.return_value = {"Rules": [{"ID": "other"}]}
        with self.assertRaises(ValueError):
            lifecycle(client, "test")
        client.put_bucket_lifecycle_configuration.assert_not_called()

    def test_demo_and_control(self):
        client = Mock()
        missing = ClientError({"Error": {"Code": "NoSuchLifecycleConfiguration"}}, "get")
        client.get_bucket_lifecycle_configuration.side_effect = [missing, {"Rules": [RULE]}]
        client.list_objects_v2.return_value = {}
        client.head_object.return_value = {"LastModified": "mock"}
        lifecycle(client, "test")
        keys = [call.kwargs["Key"] for call in client.put_object.call_args_list]
        self.assertTrue(keys[0].startswith("demo-expire/week-2/"))
        self.assertTrue(keys[1].startswith("demo-control/"))
        self.assertEqual(RULE["Expiration"]["Days"], 1)
