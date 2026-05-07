from uuid import uuid4

from fastapi import Request


def request_id(request : Request) -> str:
    return request.state.rid