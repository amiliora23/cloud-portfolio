import boto3

import pricing
import report
import scanners

PROFILE = "myaws"
HOME_REGION = "us-east-2"


def get_regions(session):
    ec2 = session.client("ec2", region_name=HOME_REGION)
    response = ec2.describe_regions()
    return sorted(r["RegionName"] for r in response["Regions"])


def collect(session, prices, regions):
    findings = []
    for region in regions:
        ec2 = session.client("ec2", region_name=region)
        findings += scanners.find_idle_volumes(ec2, region, prices)
        findings += scanners.find_idle_eips(ec2, region, prices)
    findings.sort(key=lambda f: f.monthly_cost, reverse=True)
    return findings


def print_summary(findings):
    for f in findings:
        print(
            f"{f.region:<10} {f.resource_type:<11} {f.resource_id:<24} "
            f"{f.name:<20} {f.detail:<14} ${f.monthly_cost:>6.2f}/mo  "
            f"{f.recommendation}"
        )
    total = sum(f.monthly_cost for f in findings)
    print(f"\n{len(findings)} findings")
    print(f"Estimated waste: ${total:.2f}/month, ${total * 12:.2f}/year")


def main():
    session = boto3.Session(profile_name=PROFILE)
    prices = pricing.PriceBook(session)
    regions = get_regions(session)
    print(f"Scanning {len(regions)} regions...\n")

    findings = collect(session, prices, regions)
    print_summary(findings)

    path = report.write_html(findings, prices.sources, regions)
    print(f"\nHTML report written to {path}")


if __name__ == "__main__":
    main()
