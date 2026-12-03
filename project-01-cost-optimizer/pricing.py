HOURS_PER_MONTH = 730

EBS_PRICE_PER_GB_MONTH = {
    "gp3": 0.08,
    "gp2": 0.10,
    "io1": 0.125,
    "io2": 0.125,
    "st1": 0.045,
    "sc1": 0.015,
}
DEFAULT_EBS_PRICE = 0.10

EIP_PRICE_PER_HOUR = 0.005


def ebs_monthly_cost(volume_type, size_gb):
    price = EBS_PRICE_PER_GB_MONTH.get(volume_type, DEFAULT_EBS_PRICE)
    return size_gb * price


def eip_monthly_cost():
    return EIP_PRICE_PER_HOUR * HOURS_PER_MONTH
