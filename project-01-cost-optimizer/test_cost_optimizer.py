import json

import pricing
import scanners


# --- Fakes: stand-ins for AWS so tests need no network or credentials ---

class FakePrices:
    def ebs_monthly_cost(self, region, volume_type, size_gb):
        return size_gb * 0.08

    def eip_monthly_cost(self, region):
        return 3.65


class FakePaginator:
    def __init__(self, pages):
        self.pages = pages

    def paginate(self, **kwargs):
        return self.pages


class FakeEC2:
    def __init__(self, volumes=None, addresses=None):
        self.volumes = volumes or []
        self.addresses = addresses or []

    def get_paginator(self, name):
        return FakePaginator([{"Volumes": self.volumes}])

    def describe_addresses(self):
        return {"Addresses": self.addresses}


def fake_price_product(usage, price, unit="GB-Mo"):
    return json.dumps({
        "product": {"attributes": {"usagetype": usage}},
        "terms": {"OnDemand": {"t1": {"priceDimensions": {"d1": {
            "unit": unit,
            "pricePerUnit": {"USD": str(price)},
        }}}}},
    })


class FakePricingClient:
    def __init__(self, items):
        self.items = items

    def get_products(self, **kwargs):
        return {"PriceList": self.items}


class FakeSession:
    def __init__(self, items):
        self.pricing_client = FakePricingClient(items)

    def client(self, name, region_name=None):
        return self.pricing_client


# --- Scanner tests ---

def test_idle_volume_is_found_and_priced():
    ec2 = FakeEC2(volumes=[{
        "VolumeId": "vol-1",
        "Size": 20,
        "VolumeType": "gp3",
        "Tags": [{"Key": "Name", "Value": "big-disk"}],
    }])
    findings = scanners.find_idle_volumes(ec2, "us-east-2", FakePrices())
    assert len(findings) == 1
    assert findings[0].name == "big-disk"
    assert findings[0].monthly_cost == 20 * 0.08


def test_untagged_volume_gets_placeholder_name():
    ec2 = FakeEC2(volumes=[{"VolumeId": "vol-2", "Size": 5, "VolumeType": "gp3"}])
    findings = scanners.find_idle_volumes(ec2, "us-east-2", FakePrices())
    assert findings[0].name == "(no name)"


def test_attached_elastic_ip_is_not_reported():
    ec2 = FakeEC2(addresses=[
        {"AllocationId": "eipalloc-a", "PublicIp": "1.1.1.1", "AssociationId": "eipassoc-1"},
        {"AllocationId": "eipalloc-b", "PublicIp": "2.2.2.2"},
    ])
    findings = scanners.find_idle_eips(ec2, "us-east-2", FakePrices())
    assert [f.resource_id for f in findings] == ["eipalloc-b"]


# --- Pricing tests ---

def test_multi_az_price_is_ignored():
    items = [
        fake_price_product("USE2-EBS:VolumeUsage.MULTI_AZ_1.gp3", 0.16),
        fake_price_product("USE2-EBS:VolumeUsage.gp3", 0.08),
    ]
    book = pricing.PriceBook(FakeSession(items))
    assert book.ebs_price_per_gb("us-east-2", "gp3") == 0.08
    assert book.sources["EBS gp3 in us-east-2"] == "live"


def test_ambiguous_price_falls_back_to_labeled_estimate():
    items = [
        fake_price_product("USE2-EBS:VolumeUsage.gp3", 0.08),
        fake_price_product("USE2-EBS:VolumeUsage.gp3.other", 0.09),
    ]
    book = pricing.PriceBook(FakeSession(items))
    price = book.ebs_price_per_gb("us-east-2", "gp3")
    assert price == pricing.FALLBACK_EBS_PER_GB_MONTH["gp3"]
    assert book.sources["EBS gp3 in us-east-2"] == "estimate"
