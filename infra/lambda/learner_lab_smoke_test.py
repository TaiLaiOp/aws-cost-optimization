import boto3

def lambda_handler(event, context):
    ec2 = boto3.client("ec2", region_name="us-east-1")

    response = ec2.describe_instances(
        Filters=[
            {
                "Name": "tag:Project",
                "Values": ["CostOptimization"]
            }
        ]
    )

    instances = []

    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instances.append({
                "InstanceId": instance["InstanceId"],
                "InstanceType": instance["InstanceType"],
                "State": instance["State"]["Name"]
            })

    return {
        "statusCode": 200,
        "message": "Lambda setup successful",
        "total_instances": len(instances),
        "instances": instances
    }
