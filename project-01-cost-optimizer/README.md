# AWS Cost Optimizer

A tool that scans an AWS account for idle resources, prices each one and produces a report with an estimated yearly savings figure. It runs on a weekly schedule inside AWS as a Lambda function, with a read-only role and stores each report in a private S3 bucket.

**Sample output:** [docs/sample-report.html](docs/sample-report.html). Download it and open it in a browser. The data in it is invented for illustration (the report says so on its face).

## What it finds

| Resource | Why it's waste | How it's detected |
|---|---|---|
| EBS volumes | An unattached disk still bills every month | Volumes in the `available` state |
| Elastic IPs | AWS charges hourly for every public IPv4 address, used or not | Addresses with no association |

It checks every region enabled for the account, not just one, since forgotten waste usually sits in a region nobody looks at.

## How it works

```
EventBridge (every Monday)
        |
        v
Lambda function ----> reads EC2 and Pricing APIs (all regions)
        |
        v
Private S3 bucket (one HTML report per day)
```

- **Infrastructure** is Terraform, in `infra/`: the bucket (with all public access blocked), the IAM role, the Lambda function, the CloudWatch log group (30-day retention), and the weekly schedule.
- **The scanner** is Python with boto3. Each scanner returns findings in one shared format, so adding a new resource type is one new function.
- **Prices** come from the AWS Pricing API, not hardcoded numbers.

## Design decisions

- **Read-only by design.** The Lambda role can only call `Describe*` and `pricing:GetProducts` actions, and write to one bucket. It cannot modify or delete anything in the account it scans. Report-writing permission is limited to that single bucket.
- **A price is only labeled "live" if it is unambiguous.** While building this, the Pricing API returned two listings for gp3 storage: the standard price ($0.08/GB-month) and a multi-AZ variant ($0.16). The first version took whichever came first, which doubled the estimate. The fix filters out the multi-AZ listing and requires exactly one remaining price. Otherwise, the tool falls back to a hardcoded estimate and labels it "estimate" in the report. There is a regression test for this exact case.
- **Every number is labeled.** Reports state which prices are live and which are estimates, and that savings are based on on-demand list prices.
- **Tests run without AWS.** Five tests use fake stand-ins for the AWS clients, so they need no credentials and cost nothing.

## Results

These results are from a **deliberately created test setup**, not a real company's account. I created two unattached gp3 volumes (5 GB and 20 GB) and one unattached Elastic IP in a personal sandbox, so the scanner had something to find.

| Measurement | Value |
|---|---|
| Idle resources found | 3 (2 EBS volumes, 1 Elastic IP) |
| Estimated waste | $5.65/month, $67.80/year |
| Regions scanned | 17 |
| Run time | about 17 seconds |
| Peak memory | 123-155 MB of 256 MB allocated |
| Approximate cost to run | less than $0.001 per run, using Lambda's list price of roughly $0.0000167 per GB-second |

After the test resources were destroyed, a second run found 0 findings. I confirmed this independently with `aws ec2 describe-volumes` and `aws ec2 describe-addresses`, which both returned empty lists.

The savings figure is a model of what this waste *would* cost at list prices. It is not money saved by a real organization.

## Limitations and next steps

- It covers two resource types. Natural additions: idle load balancers, unattached NAT gateways, old snapshots, and idle RDS instances.
- Prices are on-demand list prices. It does not account for Savings Plans, reserved capacity, or negotiated discounts.
- Regions are scanned one at a time. Scanning them in parallel would cut the run time substantially.
- It reports only. It deliberately does not delete anything.

## Running it

Local scan (uses your AWS credentials):

```
python -m venv venv
source venv/Scripts/activate      # Git Bash on Windows
pip install -r requirements.txt
aws sso login --profile myaws
python main.py
```

Run the tests:

```
python -m pytest -v
```

Deploy to AWS:

```
cd infra
terraform init
terraform plan
terraform apply
```

The AWS profile name `myaws` and the region `us-east-2` are set in `main.py` and `infra/main.tf`. Change them to match your own setup.

## Layout

```
main.py               scan runner and terminal summary
scanners.py           finds idle volumes and IPs
pricing.py            Pricing API lookups with labeled fallbacks
report.py             HTML report generator
lambda_function.py    Lambda entry point
generate_sample.py    builds docs/sample-report.html from invented data
test_cost_optimizer.py  tests
infra/                Terraform for the deployed tool
test-waste/           Terraform for the deliberate test resources
```
