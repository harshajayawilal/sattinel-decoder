"""The two addresses of docs/interface.md: POST /v1/decode and GET /v1/version."""

import json
import os
import re
from typing import Any, TypeGuard

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from sattinel_decoder.decoding import DECODERS, LIBRARY_VERSION, decode

MAX_FRAMES = 1000
MAX_FRAME_BYTES = 2048
HEX_TEXT = re.compile(r"[0-9a-fA-F]+")


class BadRequest(Exception):
    """The whole call is refused with HTTP status 400."""


def _is_text(value: object) -> TypeGuard[str]:
    """True for text that can be sent back as UTF-8 (no lone surrogates)."""
    if not isinstance(value, str):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _parse(body: bytes) -> tuple[str, list[tuple[str, str]]]:
    try:
        request = json.loads(body)
    except (ValueError, RecursionError):
        raise BadRequest("body is not JSON") from None
    if not isinstance(request, dict):
        raise BadRequest("body must be a JSON object")

    decoder_name = request.get("decoder")
    if not _is_text(decoder_name):
        raise BadRequest("decoder is missing or is not text")
    if decoder_name not in DECODERS:
        raise BadRequest(f"unknown decoder: {decoder_name}")

    frames = request.get("frames")
    if not isinstance(frames, list):
        raise BadRequest("frames is missing or is not a list")
    if not frames:
        raise BadRequest("frames is empty")
    if len(frames) > MAX_FRAMES:
        raise BadRequest(f"too many frames: at most {MAX_FRAMES} in one call")

    parsed: list[tuple[str, str]] = []
    for index, frame in enumerate(frames):
        if not isinstance(frame, dict):
            raise BadRequest(f"frame {index} is not a JSON object")
        frame_id = frame.get("id")
        if not _is_text(frame_id):
            raise BadRequest(f"frame {index}: id is missing or is not text")
        hex_text = frame.get("hex")
        if not _is_text(hex_text):
            raise BadRequest(f"frame {index}: hex is missing or is not text")
        if len(hex_text) > 2 * MAX_FRAME_BYTES:
            raise BadRequest(
                f"frame {index} is too large: at most {MAX_FRAME_BYTES} bytes"
            )
        parsed.append((frame_id, hex_text))
    return decoder_name, parsed


def _decode_one(decoder_name: str, frame_id: str, hex_text: str) -> dict[str, Any]:
    if len(hex_text) % 2 or not HEX_TEXT.fullmatch(hex_text):
        return {"id": frame_id, "ok": False, "error": "hex is not hexadecimal text"}
    try:
        fields, not_json = decode(decoder_name, bytes.fromhex(hex_text))
    except Exception as error:
        # Any failure inside the library makes this frame an entry, not a failed call.
        return {
            "id": frame_id,
            "ok": False,
            "error": str(error) or type(error).__name__,
        }
    entry: dict[str, Any] = {"id": frame_id, "ok": True, "fields": fields}
    if not_json:
        entry["not_json"] = not_json
    return entry


def _decode_all(decoder_name: str, frames: list[tuple[str, str]]) -> list[Any]:
    return [_decode_one(decoder_name, i, h) for i, h in frames]


def create_app() -> Starlette:
    """Build the service. The commit is read from SERVICE_COMMIT when it starts."""
    service_commit = os.environ.get("SERVICE_COMMIT") or "unknown"

    async def decode_address(request: Request) -> JSONResponse:
        try:
            decoder_name, frames = _parse(await request.body())
        except BadRequest as error:
            return JSONResponse({"error": str(error)}, status_code=400)
        results = await run_in_threadpool(_decode_all, decoder_name, frames)
        return JSONResponse(
            {
                "decoder": decoder_name,
                "decoder_version": LIBRARY_VERSION,
                "service_commit": service_commit,
                "results": results,
            }
        )

    async def version_address(request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "service_commit": service_commit,
                "satnogs_decoders_version": LIBRARY_VERSION,
            }
        )

    return Starlette(
        routes=[
            Route("/v1/decode", decode_address, methods=["POST"]),
            Route("/v1/version", version_address, methods=["GET"]),
        ]
    )


app = create_app()
