import json

HOURS_PER_MONTH = 730

FALLBACK_EBS_PER_GB_MONTH = {
    "gp3": 0.08,
    "gp2": 0.10,
    "io1": 0.125,
    "io2": 0.125,
    "st1": 0.045,
    "sc1": 0.015,
}
FALLBACK_EBS_DEFAULT = 0.10
FALLBACK_EIP_PER_HOUR = 0.005

# AWS labels each price with a usage type that starts with a short region code.
USAGE_PREFIX = {
    "us-east-1": "",
    "us-east-2": "USE2",
    "us-west-1": "USW1",
    "us-west-2": "USW2",
    "ca-central-1": "CAN1",
    "sa-east-1": "SAE1",
    "eu-west-1": "EU",
    "eu-west-2": "EUW2",
    "eu-west-3": "EUW3",
    "eu-central-1": "EUC1",
    "eu-north-1": "EUN1",
    "ap-south-1": "APS3",
    "ap-southeast-1": "APS1",
    "ap-southeast-2": "APS2",
    "ap-northeast-1": "APN1",
    "ap-northeast-2": "APN2",
    "ap-northeast-3": "APN3",
}


class PriceBook:
    def __init__(self, session):
        self.client = session.client("pricing", region_name="us-east-1")
        self.cache = {}
        self.sources = {}

    def _search(self, service_code, filters):
        response = self.client.get_products(
            ServiceCode=service_code,
            Filters=[
                {"Type": "TERM_MATCH", "Field": field, "Value": value}
                for field, value in filters.items()
            ],
            MaxResults=100,
        )
        return [json.loads(item) for item in response["PriceList"]]

    @staticmethod
    def _on_demand_usd(product, unit):
        for term in product["terms"]["OnDemand"].values():
            for dim in term["priceDimensions"].values():
                price = float(dim["pricePerUnit"]["USD"])
                if dim["unit"] == unit and price > 0:
                    return price
        return None

    def _remember(self, key, label, live_price, fallback_price):
        if live_price is not None:
            self.cache[key] = live_price
            self.sources[label] = "live"
        else:
            self.cache[key] = fallback_price
            self.sources[label] = "estimate"
        return self.cache[key]

    def ebs_price_per_gb(self, region, volume_type):
        key = ("ebs", region, volume_type)
        if key in self.cache:
            return self.cache[key]
        live = None
        try:
            products = self._search(
                "AmazonEC2",
                {
                    "productFamily": "Storage",
                    "volumeApiName": volume_type,
                    "regionCode": region,
                },
            )
            found = set()
            for product in products:
                usage = product["product"]["attributes"].get("usagetype", "")
                if "MULTI_AZ" in usage:
                    continue
                price = self._on_demand_usd(product, "GB-Mo")
                if price is not None:
                    found.add(price)
            if len(found) == 1:
                live = found.pop()
        except Exception as error:
            print(f"(price lookup failed for EBS {volume_type} in {region}: {error})")
        fallback = FALLBACK_EBS_PER_GB_MONTH.get(volume_type, FALLBACK_EBS_DEFAULT)
        return self._remember(key, f"EBS {volume_type} in {region}", live, fallback)

    def eip_price_per_hour(self, region):
        key = ("eip", region)
        if key in self.cache:
            return self.cache[key]
        live = None
        prefix = USAGE_PREFIX.get(region)
        if prefix is not None:
            usage_type = (
                f"{prefix}-PublicIPv4:IdleAddress" if prefix else "PublicIPv4:IdleAddress"
            )
            try:
                products = self._search("AmazonVPC", {"usagetype": usage_type})
                found = {self._on_demand_usd(p, "Hrs") for p in products}
                found.discard(None)
                if len(found) == 1:
                    live = found.pop()
            except Exception as error:
                print(f"(price lookup failed for Elastic IP in {region}: {error})")
        return self._remember(
            key, f"Elastic IP in {region}", live, FALLBACK_EIP_PER_HOUR
        )

    def ebs_monthly_cost(self, region, volume_type, size_gb):
        return size_gb * self.ebs_price_per_gb(region, volume_type)

    def eip_monthly_cost(self, region):
        return self.eip_price_per_hour(region) * HOURS_PER_MONTH
