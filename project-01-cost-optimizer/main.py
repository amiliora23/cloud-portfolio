import boto3

import scanners

PROFILE = "myaws"
REGION = "us-east-2"


def main():
    session = boto3.Session(profile_name=PROFILE, region_name=REGION)
    ec2 = session.client("ec2")

    findings = []
    findings += scanners.find_idle_volumes(ec2)
    findings += scanners.find_idle_eips(ec2)
    findings.sort(key=lambda f: f.monthly_cost, reverse=True)

    print(f"Cost optimizer report for {REGION}\n")
    for f in findings:
        print(
            f"{f.resource_type:<11} {f.resource_id:<24} {f.name:<20} "
            f"{f.detail:<14} ${f.monthly_cost:>6.2f}/mo  {f.recommendation}"
        )

    total = sum(f.monthly_cost for f in findings)
    print(f"\n{len(findings)} findings")
    print(f"Estimated waste: ${total:.2f}/month, ${total * 12:.2f}/year")


if __name__ == "__main__":
    main()
