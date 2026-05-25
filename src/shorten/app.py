import json
import os
import secrets
import string
import time

import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])
BASE_URL = os.environ["BASE_URL"]

ALPHABET = string.ascii_letters + string.digits  # base-62
CODE_LENGTH = 7
TTL_SECONDS = 90 * 24 * 3600  # 90 days


def _generate_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


def _cors_headers() -> dict:
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
    }


def handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": _cors_headers(), "body": ""}

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _error(400, "Invalid JSON body")

    original_url: str = (body.get("url") or "").strip()
    if not original_url:
        return _error(400, "Missing 'url' field")
    if not original_url.startswith(("http://", "https://")):
        return _error(400, "URL must start with http:// or https://")
    if len(original_url) > 2048:
        return _error(400, "URL too long (max 2048 characters)")

    # Retry on the (astronomically unlikely) collision
    for _ in range(5):
        code = _generate_code()
        try:
            table.put_item(
                Item={
                    "shortCode": code,
                    "originalUrl": original_url,
                    "createdAt": int(time.time()),
                    "clicks": 0,
                    "ttl": int(time.time()) + TTL_SECONDS,
                },
                ConditionExpression="attribute_not_exists(shortCode)",
            )
            break
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                continue
            raise
    else:
        return _error(500, "Could not generate a unique code, please retry")

    short_url = f"{BASE_URL}/{code}"
    return {
        "statusCode": 201,
        "headers": {**_cors_headers(), "Content-Type": "application/json"},
        "body": json.dumps({"shortUrl": short_url, "code": code}),
    }


def _error(status: int, message: str) -> dict:
    return {
        "statusCode": status,
        "headers": {**_cors_headers(), "Content-Type": "application/json"},
        "body": json.dumps({"error": message}),
    }
