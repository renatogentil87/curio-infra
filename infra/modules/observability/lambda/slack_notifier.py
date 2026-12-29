
import json
import boto3
import os
import urllib.parse
import urllib.request


_webhook_url = None


def get_webhook_url():
    global _webhook_url
    if _webhook_url is None:
        ssm_parameter = os.environ["SLACK_WEBHOOK_SSM_PARAM"]
        response = boto3.client("ssm").get_parameter(
            Name=ssm_parameter,
            WithDecryption=True,
        )
        _webhook_url = response["Parameter"]["Value"]
    return _webhook_url


def parse_alarm(record):

    try:
        response =  json.loads(record["Sns"]["Message"])
        if "AlarmName" not in response:
            return None
        else:
            return response
    except json.JSONDecodeError:
        return None

def alarm_console_url(alarm_name):
    region = os.environ.get("AWS_REGION", "ca-central-1")
    encoded_name = urllib.parse.quote(alarm_name, safe="")
    return (
            f"https://{region}.console.aws.amazon.com/cloudwatch/home"
            f"?region={region}#alarmsV2:alarm/{encoded_name}"
        )

def build_message(alarm):
    name = alarm.get("AlarmName", "unknown alarm")
    state = alarm.get("NewStateValue", "UNKNOWN")
    lines = [
        f"*Description:* {alarm.get('AlarmDescription', '')}",
        f"*Reason:* {alarm.get('NewStateReason', '')}",
        f"*State:* {state}",
        f"*Time:* {alarm.get('StateChangeTime', '')}",
        f"<{alarm_console_url(name)}|Open in CloudWatch>",
    ]
    return ({"text":"\n".join(lines)})


def post_to_slack(payload):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        get_webhook_url(),
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        status = response.status
        body = response.read().decode()
    print(f"Slack responded {status}")  # never print the webhook URL
    if status != 200 or body != "ok":
        # Raising makes the invocation fail, so it's logged and Lambda retries.
        raise RuntimeError(f"Slack returned {status}: {body}")

def lambda_handler(event, context):
    for record in event["Records"]:
        alarm = parse_alarm(record)
        if alarm is not None:
            payload = build_message(alarm)
            post_to_slack(payload)
        else:
            print("Skipped: not a CloudWatch alarm")

if __name__ == "__main__":
    lambda_handler(
    {
        "Records": [
            {
                "EventSource": "aws:sns",
                "Sns": {
                    "Type": "Notification",
                    "TopicArn": "arn:aws:sns:ca-central-1:111111111111:dev-curio",
                    "Subject": "ALARM: \"dev-curio-web-5xx-rate\" in Canada (Central)",
                    "Timestamp": "2026-12-29T17:00:05.000Z",
                    "Message": "{\"AlarmName\":\"dev-curio-web-5xx-rate\",\"AlarmDescription\":\"Web 5XX responses (app and ALB) are at least 5% of requests, with at least 10 requests a minute, in 3 of 5 minutes.\",\"AWSAccountId\":\"111111111111\",\"NewStateValue\":\"ALARM\",\"NewStateReason\":\"Threshold Crossed: 3 out of the last 5 datapoints [12.5 (29/12/26 16:59:00), 15.0 (29/12/26 16:58:00), 9.1 (29/12/26 16:57:00)] were greater than or equal to the threshold (5.0).\",\"StateChangeTime\":\"2026-12-29T17:00:05.000+0000\",\"Region\":\"Canada (Central)\",\"AlarmArn\":\"arn:aws:cloudwatch:ca-central-1:111111111111:alarm:dev-curio-web-5xx-rate\",\"OldStateValue\":\"OK\",\"AlarmActions\":[\"arn:aws:sns:ca-central-1:111111111111:dev-curio\"],\"OKActions\":[\"arn:aws:sns:ca-central-1:111111111111:dev-curio\"]}"
                }
            }
        ]
    }, None)