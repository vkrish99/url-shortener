import json
import os

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def handler(event, context):
    code: str = (event.get("pathParameters") or {}).get("code", "").strip()

    if not code:
        return _html_error(400, "Missing short code")

    # Increment click counter and fetch the item atomically
    try:
        response = table.update_item(
            Key={"shortCode": code},
            UpdateExpression="SET clicks = if_not_exists(clicks, :zero) + :one",
            ConditionExpression="attribute_exists(shortCode)",
            ExpressionAttributeValues={":zero": 0, ":one": 1},
            ReturnValues="ALL_NEW",
        )
        original_url = response["Attributes"]["originalUrl"]
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return _html_error(404, f"Short URL '{code}' not found or expired")
        raise

    return {
        "statusCode": 301,
        "headers": {
            "Location": original_url,
            "Cache-Control": "no-cache",
        },
        "body": "",
    }


def _html_error(status: int, message: str) -> dict:
    return {
        "statusCode": status,
        "headers": {"Content-Type": "text/html"},
        "body": f"<h1>{status}</h1><p>{message}</p>",
    }
