from dataclasses import dataclass


@dataclass
class Finding:
    region: str
    resource_type: str
    resource_id: str
    name: str
    detail: str
    monthly_cost: float
    recommendation: str


def _tags_to_dict(tag_list):
    return {t["Key"]: t["Value"] for t in tag_list or []}


def find_idle_volumes(ec2, region, prices):
    findings = []
    paginator = ec2.get_paginator("describe_volumes")
    pages = paginator.paginate(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    for page in pages:
        for vol in page["Volumes"]:
            tags = _tags_to_dict(vol.get("Tags"))
            findings.append(
                Finding(
                    region=region,
                    resource_type="EBS volume",
                    resource_id=vol["VolumeId"],
                    name=tags.get("Name", "(no name)"),
                    detail=f"{vol['Size']} GB {vol['VolumeType']}",
                    monthly_cost=prices.ebs_monthly_cost(
                        region, vol["VolumeType"], vol["Size"]
                    ),
                    recommendation="Snapshot if needed, then delete",
                )
            )
    return findings


def find_idle_eips(ec2, region, prices):
    findings = []
    for addr in ec2.describe_addresses()["Addresses"]:
        if "AssociationId" in addr:
            continue
        tags = _tags_to_dict(addr.get("Tags"))
        findings.append(
            Finding(
                region=region,
                resource_type="Elastic IP",
                resource_id=addr["AllocationId"],
                name=tags.get("Name", "(no name)"),
                detail=addr["PublicIp"],
                monthly_cost=prices.eip_monthly_cost(region),
                recommendation="Release the address",
            )
        )
    return findings
