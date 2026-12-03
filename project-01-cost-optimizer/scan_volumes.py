import boto3

PROFILE = "myaws"
REGION = "us-east-2"

# Approximate list prices in USD per GB per month.
# We will replace these with live prices from AWS later.
PRICE_PER_GB_MONTH = {
    "gp3": 0.08,
    "gp2": 0.10,
    "io1": 0.125,
    "io2": 0.125,
    "st1": 0.045,
    "sc1": 0.015,
}

session = boto3.Session(profile_name=PROFILE, region_name=REGION)
ec2 = session.client("ec2")

paginator = ec2.get_paginator("describe_volumes")
pages = paginator.paginate(
    Filters=[{"Name": "status", "Values": ["available"]}]
)

total_monthly = 0.0
count = 0

print(f"Unattached EBS volumes in {REGION}:\n")

for page in pages:
    for vol in page["Volumes"]:
        tags = {t["Key"]: t["Value"] for t in vol.get("Tags", [])}
        name = tags.get("Name", "(no name)")
        price = PRICE_PER_GB_MONTH.get(vol["VolumeType"], 0.10)
        monthly = vol["Size"] * price
        total_monthly += monthly
        count += 1
        print(
            f"{vol['VolumeId']}  {name:<22} "
            f"{vol['Size']:>4} GB  {vol['VolumeType']:<4} "
            f"${monthly:>6.2f}/month"
        )

print(f"\nFound {count} volumes.")
print(f"Estimated waste: ${total_monthly:.2f}/month, ${total_monthly * 12:.2f}/year")
