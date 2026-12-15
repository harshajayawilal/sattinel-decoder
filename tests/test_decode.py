"""Tests for POST /v1/decode and GET /v1/version.

The GRBBeta frames in tests/data/grbbeta-frames.txt are real public frames
from SatNOGS. SatNOGS marked the first 15 as decoded and the last 4 as not.
"""

import math
from importlib.metadata import version
from pathlib import Path
from typing import Any

import pytest
from satnogsdecoders import decoder as library
from starlette.testclient import TestClient

from sattinel_decoder import decoding
from sattinel_decoder.app import create_app

FRAMES_FILE = Path(__file__).parent / "data" / "grbbeta-frames.txt"
LIBRARY_VERSION = version("satnogs-decoders")


def real_frames() -> list[str]:
    lines = FRAMES_FILE.read_text(encoding="ascii").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


FRAMES = real_frames()
DECODED_BY_SATNOGS = FRAMES[:15]
NOT_DECODED_BY_SATNOGS = FRAMES[15:]


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.delenv("SERVICE_COMMIT", raising=False)
    return TestClient(create_app())


def post(client: TestClient, body: Any) -> Any:
    return client.post("/v1/decode", json=body)


def test_the_frames_file_holds_19_frames() -> None:
    assert len(FRAMES) == 19


def test_all_real_frames_in_one_call(client: TestClient) -> None:
    ids = [f"f{n:02d}" for n in range(1, 20)]
    frames = [{"id": i, "hex": h} for i, h in zip(ids, FRAMES, strict=True)]
    response = post(client, {"decoder": "grbbeta", "frames": frames})

    assert response.status_code == 200
    answer = response.json()
    assert answer["decoder"] == "grbbeta"
    assert answer["decoder_version"] == LIBRARY_VERSION
    assert answer["service_commit"] == "unknown"
    results = answer["results"]
    assert [r["id"] for r in results] == ids

    for result in results[:15]:
        assert result["ok"] is True, result["id"]
        assert result["fields"], result["id"]
        assert "not_json" not in result
    for result in results[15:]:
        assert result["ok"] is False, result["id"]
        assert result["error"], result["id"]
        assert "fields" not in result


@pytest.mark.parametrize("hex_text", DECODED_BY_SATNOGS)
def test_fields_are_exactly_what_the_library_gives(
    client: TestClient, hex_text: str
) -> None:
    expected = library.get_fields(
        library.Grbbeta.from_bytes(bytes.fromhex(hex_text)), empty=False
    )
    response = post(
        client, {"decoder": "grbbeta", "frames": [{"id": "x", "hex": hex_text}]}
    )
    assert response.json()["results"][0]["fields"] == expected


def test_field_names_pass_through() -> None:
    # Frame 11 is the satellite's text message; frames 1-4 carry CSP headers.
    fields_11, _ = decoding.decode("grbbeta", bytes.fromhex(FRAMES[10]))
    assert list(fields_11) == ["message"]
    fields_1, _ = decoding.decode("grbbeta", bytes.fromhex(FRAMES[0]))
    assert "csp_hdr_priority" in fields_1


@pytest.mark.parametrize("hex_text", NOT_DECODED_BY_SATNOGS)
def test_a_frame_that_cannot_be_decoded_is_an_entry(
    client: TestClient, hex_text: str
) -> None:
    frames = [{"id": "bad", "hex": hex_text}, {"id": "good", "hex": FRAMES[0]}]
    response = post(client, {"decoder": "grbbeta", "frames": frames})
    assert response.status_code == 200
    bad, good = response.json()["results"]
    assert bad["id"] == "bad"
    assert bad["ok"] is False
    assert bad["error"]
    assert good["ok"] is True


@pytest.mark.parametrize("hex_text", ["", "abc", "zz", "0x8e", "8e 9c"])
def test_hex_that_is_not_hexadecimal_text_is_an_entry(
    client: TestClient, hex_text: str
) -> None:
    frames = [{"id": "bad", "hex": hex_text}, {"id": "good", "hex": FRAMES[0]}]
    response = post(client, {"decoder": "grbbeta", "frames": frames})
    assert response.status_code == 200
    bad, good = response.json()["results"]
    assert bad == {"id": "bad", "ok": False, "error": "hex is not hexadecimal text"}
    assert good["ok"] is True


def test_upper_and_lower_case_hex_decode_the_same(client: TestClient) -> None:
    frames = [
        {"id": "upper", "hex": FRAMES[0].upper()},
        {"id": "lower", "hex": FRAMES[0].lower()},
    ]
    upper, lower = post(client, {"decoder": "grbbeta", "frames": frames}).json()[
        "results"
    ]
    assert upper["ok"] is True
    assert upper["fields"] == lower["fields"]


def test_repeated_ids_come_back_in_order(client: TestClient) -> None:
    frames = [
        {"id": "same", "hex": FRAMES[0]},
        {"id": "same", "hex": FRAMES[18]},
    ]
    results = post(client, {"decoder": "grbbeta", "frames": frames}).json()["results"]
    assert [(r["id"], r["ok"]) for r in results] == [("same", True), ("same", False)]


def test_unknown_decoder_is_refused(client: TestClient) -> None:
    response = post(
        client, {"decoder": "nosuchsat", "frames": [{"id": "a", "hex": FRAMES[0]}]}
    )
    assert response.status_code == 400
    assert response.json() == {"error": "unknown decoder: nosuchsat"}


@pytest.mark.parametrize("name", ["get_fields", "kaitai_to_dict", "__init__", "enum"])
def test_decoder_name_reaches_only_decoders(client: TestClient, name: str) -> None:
    response = post(client, {"decoder": name, "frames": [{"id": "a", "hex": "00"}]})
    assert response.status_code == 400
    assert response.json() == {"error": f"unknown decoder: {name}"}


def test_every_shipped_decoder_is_offered() -> None:
    assert "grbbeta" in decoding.DECODERS
    assert "snuglite" in decoding.DECODERS
    assert "netsat" in decoding.DECODERS
    assert len(decoding.DECODERS) > 100


@pytest.mark.parametrize(
    "body",
    [
        b"not json",
        b"[]",
        b'{"frames": [{"id": "a", "hex": "00"}]}',
        b'{"decoder": 7, "frames": [{"id": "a", "hex": "00"}]}',
        b'{"decoder": "grbbeta"}',
        b'{"decoder": "grbbeta", "frames": {"id": "a", "hex": "00"}}',
        b'{"decoder": "grbbeta", "frames": ["00"]}',
        b'{"decoder": "grbbeta", "frames": [{"hex": "00"}]}',
        b'{"decoder": "grbbeta", "frames": [{"id": 1, "hex": "00"}]}',
        b'{"decoder": "grbbeta", "frames": [{"id": "a"}]}',
        b'{"decoder": "grbbeta", "frames": [{"id": "a", "hex": 0}]}',
        b"[" * 100_000,
        b'{"decoder": "\\ud800", "frames": [{"id": "a", "hex": "00"}]}',
        b'{"decoder": "grbbeta", "frames": [{"id": "\\ud800", "hex": "00"}]}',
        b'{"decoder": "grbbeta", "frames": [{"id": "a", "hex": "\\ud800"}]}',
    ],
)
def test_malformed_request_is_refused(client: TestClient, body: bytes) -> None:
    response = client.post("/v1/decode", content=body)
    assert response.status_code == 400
    assert response.json()["error"]


def test_empty_frames_is_refused(client: TestClient) -> None:
    response = post(client, {"decoder": "grbbeta", "frames": []})
    assert response.status_code == 400
    assert response.json() == {"error": "frames is empty"}


def test_1000_frames_are_accepted(client: TestClient) -> None:
    frames = [{"id": str(n), "hex": FRAMES[n % 19]} for n in range(1000)]
    response = post(client, {"decoder": "grbbeta", "frames": frames})
    assert response.status_code == 200
    assert len(response.json()["results"]) == 1000


def test_1001_frames_are_refused(client: TestClient) -> None:
    frames = [{"id": str(n), "hex": FRAMES[0]} for n in range(1001)]
    response = post(client, {"decoder": "grbbeta", "frames": frames})
    assert response.status_code == 400
    assert "1000" in response.json()["error"]


def test_frame_size_limit(client: TestClient) -> None:
    at_limit = [{"id": "a", "hex": "00" * 2048}]
    response = post(client, {"decoder": "grbbeta", "frames": at_limit})
    assert response.status_code == 200

    over_limit = [{"id": "a", "hex": "00" * 2049}]
    response = post(client, {"decoder": "grbbeta", "frames": over_limit})
    assert response.status_code == 400
    assert "2048 bytes" in response.json()["error"]


def test_values_json_cannot_carry_are_null_and_listed(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Stand-in: the library's answer is replaced with made-up values to test
    # the rule. This is not a real frame or a real decoded result.
    def stand_in_get_fields(struct: object, empty: bool = False) -> dict[str, Any]:
        return {
            "a_number": 1.5,
            "not_a_number": math.nan,
            "text": "x",
            "infinite": -math.inf,
            "raw": b"\x00",
            "numbers": [1, 2.5],
            "numbers_with_nan": [1, math.nan],
            "lone_surrogate": "\ud800",
        }

    monkeypatch.setattr(library, "get_fields", stand_in_get_fields)
    response = post(
        client, {"decoder": "grbbeta", "frames": [{"id": "a", "hex": FRAMES[0]}]}
    )
    assert response.status_code == 200
    assert response.json()["results"] == [
        {
            "id": "a",
            "ok": True,
            "fields": {
                "a_number": 1.5,
                "not_a_number": None,
                "text": "x",
                "infinite": None,
                "raw": None,
                "numbers": [1, 2.5],
                "numbers_with_nan": None,
                "lone_surrogate": None,
            },
            "not_json": [
                "not_a_number",
                "infinite",
                "raw",
                "numbers_with_nan",
                "lone_surrogate",
            ],
        }
    ]


def test_version_without_commit(client: TestClient) -> None:
    response = client.get("/v1/version")
    assert response.status_code == 200
    assert response.json() == {
        "service_commit": "unknown",
        "satnogs_decoders_version": "1.135.0",
    }


def test_version_with_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SERVICE_COMMIT", "abc123")
    client = TestClient(create_app())
    assert client.get("/v1/version").json()["service_commit"] == "abc123"
    body = {"decoder": "grbbeta", "frames": [{"id": "a", "hex": FRAMES[0]}]}
    assert post(client, body).json()["service_commit"] == "abc123"
