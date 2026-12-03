import boto3

session = boto3.Session(profile_name="myaws", region_name="us-east-2")
sts = session.client("sts")
identity = sts.get_caller_identity()

print("Account:", identity["Account"])
print("Arn:", identity["Arn"])
