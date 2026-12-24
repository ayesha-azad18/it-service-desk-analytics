import csv
import io
from urllib.parse import unquote_plus

import boto3

s3 = boto3.client("s3")


def lambda_handler(event, context):
    # 1. Find out which file was just uploaded
    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = unquote_plus(record["object"]["key"])

    # 2. Read the tickets from that file
    body = s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8")
    tickets = csv.DictReader(io.StringIO(body))

    # 3. Count tickets and missed deadlines for each number of handoffs
    totals = {"0": 0, "1": 0, "2": 0, "3 or more": 0}
    missed = dict.fromkeys(totals, 0)
    for ticket in tickets:
        handoffs = int(ticket["reassignments"])
        group = "3 or more" if handoffs >= 3 else str(handoffs)
        totals[group] += 1
        if ticket["met_sla"] == "False":
            missed[group] += 1

    # 4. Write the summary and save it back to S3
    lines = ["times_reassigned,tickets,missed,pct_missed"]
    for group in totals:
        pct = 100 * missed[group] / totals[group] if totals[group] else 0
        lines.append(f"{group},{totals[group]},{missed[group]},{pct:.1f}")
    summary = "\n".join(lines) + "\n"
    s3.put_object(Bucket=bucket, Key="results/summary.csv", Body=summary.encode("utf-8"))

    print(summary)
    return {"tickets": sum(totals.values()), "missed": sum(missed.values())}
