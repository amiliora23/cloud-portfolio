import boto3

PROFILE = "myaws"
REGION = "us-east-2"
HOURLY_PRICE = 0.005
HOURS_PER_MONTH = 730

session = boto3.Session(profile_name=PROFILE, region_name=REGION)
ec2 = session.client("ec2")

addresses = ec2.describe_addresses()["Addresses"]
idle = [a for a in addresses if "AssociationId" not in a]

monthly_each = HOURLY_PRICE * HOURS_PER_MONTH
total_monthly = monthly_each * len(idle)

print(f"Idle Elastic IPs in {REGION}:\n")

for addr in idle:
    tags = {t["Key"]: t["Value"] for t in addr.get("Tags", [])}
    name = tags.get("Name", "(no name)")
    print(f"{addr['AllocationId']}  {addr['PublicIp']:<15} {name:<14} ${monthly_each:.2f}/month")

print(f"\nFound {len(idle)} idle addresses.")
print(f"Estimated waste: ${total_monthly:.2f}/month, ${total_monthly * 12:.2f}/year")
