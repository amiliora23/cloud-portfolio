import datetime
import os

import boto3

import main
import pricing
import report


def lambda_handler(event, context):
    bucket = os.environ["REPORT_BUCKET"]

    session = boto3.Session()
    prices = pricing.PriceBook(session)
    regions = main.get_regions(session)
    findings = main.collect(session, prices, regions)

    path = report.write_html(findings, prices.sources, regions, out_dir="/tmp")
    key = f"reports/{datetime.date.today().isoformat()}/cost-report.html"
    session.client("s3").upload_file(
        path, bucket, key, ExtraArgs={"ContentType": "text/html"}
    )

    total = sum(f.monthly_cost for f in findings)
    result = {
        "findings": len(findings),
        "monthly_waste": round(total, 2),
        "report": f"s3://{bucket}/{key}",
    }
    print(result)
    return result
