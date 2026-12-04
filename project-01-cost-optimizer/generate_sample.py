import os

import report
from scanners import Finding

findings = [
    Finding("us-east-1", "EBS volume", "vol-0sample00000001", "old-db-backup-disk",
            "500 GB gp3", 40.00, "Snapshot if needed, then delete"),
    Finding("us-west-2", "EBS volume", "vol-0sample00000002", "unused-build-cache",
            "200 GB gp3", 16.00, "Snapshot if needed, then delete"),
    Finding("us-east-1", "EBS volume", "vol-0sample00000003", "(no name)",
            "100 GB gp3", 8.00, "Snapshot if needed, then delete"),
    Finding("us-east-1", "Elastic IP", "eipalloc-0sample00000004", "old-demo-ip",
            "203.0.113.10", 3.65, "Release the address"),
    Finding("us-west-2", "Elastic IP", "eipalloc-0sample00000005", "(no name)",
            "203.0.113.20", 3.65, "Release the address"),
]

sources = {"SAMPLE DATA (invented for illustration, not a real account)": "n/a"}
regions = ["us-east-1", "us-west-2"]

path = report.write_html(findings, sources, regions, out_dir="docs")
os.replace(path, os.path.join("docs", "sample-report.html"))
print("Wrote docs/sample-report.html")
