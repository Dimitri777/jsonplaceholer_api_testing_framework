BASE_URL = "https://jsonplaceholder.typicode.com"

TIMEOUT = 10

RESOURCE_COUNTS = {
    "posts": 100,
    "comments": 500,
    "albums": 100,
    "photos": 5000,
    "todos": 200,
    "users": 10,
}

SCHEMAS = {
    "post": {
        "type": "object",
        "required": ["userId", "id", "title", "body"],
        "properties": {
            "userId": {"type": "integer"},
            "id": {"type": "integer"},
            "title": {"type": "string"},
            "body": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "comment": {
        "type": "object",
        "required": ["postId", "id", "name", "email", "body"],
        "properties": {
            "postId": {"type": "integer"},
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "email": {"type": "string"},
            "body": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "album": {
        "type": "object",
        "required": ["userId", "id", "title"],
        "properties": {
            "userId": {"type": "integer"},
            "id": {"type": "integer"},
            "title": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "photo": {
        "type": "object",
        "required": ["albumId", "id", "title", "url", "thumbnailUrl"],
        "properties": {
            "albumId": {"type": "integer"},
            "id": {"type": "integer"},
            "title": {"type": "string"},
            "url": {"type": "string"},
            "thumbnailUrl": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "todo": {
        "type": "object",
        "required": ["userId", "id", "title", "completed"],
        "properties": {
            "userId": {"type": "integer"},
            "id": {"type": "integer"},
            "title": {"type": "string"},
            "completed": {"type": "boolean"},
        },
        "additionalProperties": False,
    },
    "user": {
        "type": "object",
        "required": ["id", "name", "username", "email", "address", "phone", "website", "company"],
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "username": {"type": "string"},
            "email": {"type": "string"},
            "address": {"type": "object"},
            "phone": {"type": "string"},
            "website": {"type": "string"},
            "company": {"type": "object"},
        },
    },
}
