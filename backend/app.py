import base64
import json
import os
import uuid
from datetime import datetime, timezone

import boto3


TABLE_NAME = os.environ["TABLE_NAME"]
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
        },
        "body": json.dumps(body),
    }


def parse_body(event: dict) -> dict:
    body = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        body = base64.b64decode(body).decode("utf-8")
    return json.loads(body)


def list_todos() -> dict:
    items = table.scan().get("Items", [])
    items.sort(key=lambda item: item.get("createdAt", ""), reverse=True)
    return response(200, {"items": items})


def get_todo(todo_id: str) -> dict:
    item = table.get_item(Key={"id": todo_id}).get("Item")
    if not item:
        return response(404, {"message": "Todo not found"})
    return response(200, item)


def create_todo(event: dict) -> dict:
    payload = parse_body(event)
    title = str(payload.get("title", "")).strip()
    if not title:
        return response(400, {"message": "Title is required"})

    todo = {
        "id": str(uuid.uuid4()),
        "title": title,
        "completed": False,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    table.put_item(Item=todo)
    return response(201, todo)


def update_todo(todo_id: str, event: dict) -> dict:
    payload = parse_body(event)
    title = payload.get("title")
    completed = payload.get("completed")

    existing = table.get_item(Key={"id": todo_id}).get("Item")
    if not existing:
        return response(404, {"message": "Todo not found"})

    update_expression_parts = []
    expression_values = {}

    if isinstance(title, str):
        stripped = title.strip()
        if not stripped:
            return response(400, {"message": "Title cannot be empty"})
        update_expression_parts.append("title = :title")
        expression_values[":title"] = stripped

    if isinstance(completed, bool):
        update_expression_parts.append("completed = :completed")
        expression_values[":completed"] = completed

    if not update_expression_parts:
        return response(400, {"message": "No valid fields to update"})

    updated = table.update_item(
        Key={"id": todo_id},
        UpdateExpression="SET " + ", ".join(update_expression_parts),
        ExpressionAttributeValues=expression_values,
        ReturnValues="ALL_NEW",
    )
    return response(200, updated["Attributes"])


def delete_todo(todo_id: str) -> dict:
    existing = table.get_item(Key={"id": todo_id}).get("Item")
    if not existing:
        return response(404, {"message": "Todo not found"})

    table.delete_item(Key={"id": todo_id})
    return response(200, {"message": "Deleted"})


def handler(event, _context):
    method = event.get("httpMethod", "")
    path_parameters = event.get("pathParameters") or {}
    todo_id = path_parameters.get("id")

    if method == "OPTIONS":
        return response(200, {"ok": True})

    if method == "GET" and not todo_id:
        return list_todos()
    if method == "GET" and todo_id:
        return get_todo(todo_id)
    if method == "POST" and not todo_id:
        return create_todo(event)
    if method == "PUT" and todo_id:
        return update_todo(todo_id, event)
    if method == "DELETE" and todo_id:
        return delete_todo(todo_id)

    return response(405, {"message": "Method not allowed"})
