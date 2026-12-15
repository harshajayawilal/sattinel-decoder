# The interface

The service offers two addresses. Both speak plain JSON over HTTP. Changing anything on this page needs the owner's approval.

## POST /v1/decode

Turns one or more raw frames into named fields.

What goes in:

```json
{
  "decoder": "grbbeta",
  "frames": [
    {"id": "a1", "hex": "8E9C…"},
    {"id": "a2", "hex": "…"}
  ]
}
```

- `decoder` is the name of a satnogs-decoders module.
- `frames` holds one frame or many, so a large batch does not need one call per frame.
- `id` is any text the caller chooses. It comes back unchanged, so the caller can match answers to frames.
- `hex` is the frame's bytes as hexadecimal text.

What comes out:

```json
{
  "decoder": "grbbeta",
  "decoder_version": "…",
  "service_commit": "…",
  "results": [
    {"id": "a1", "ok": true, "fields": {"…": 0}},
    {"id": "a2", "ok": false, "error": "wrong length"}
  ]
}
```

- `decoder_version` is the version of satnogs-decoders that did the work.
- `service_commit` is the commit this service was built from.
- `results` has one entry for each frame sent, with the same `id`.
- A frame that decodes has `"ok": true` and its `fields`.
- A frame that cannot be decoded has `"ok": false` and an `error` that says why. It is an entry in the answer. It does not make the whole call fail.

## GET /v1/version

```json
{"service_commit": "…", "satnogs_decoders_version": "…"}
```

`service_commit` is `unknown` when the service was not told its commit, for example when it runs from a local checkout.

## What the service never does

- It does not convert values to units, check limits or analyse anything. Field names and values pass through exactly as the library gives them.
- It keeps no data and holds no key.

## Errors and limits

Settled with the owner in task D-2.

- **Unknown decoder.** When `decoder` is not one of the decoders that the pinned satnogs-decoders version ships, the whole call is refused with HTTP status 400 and `{"error": "unknown decoder: <name>"}`.
- **Malformed request.** When the body is not JSON, or `decoder`, `frames`, an `id` or a `hex` is missing or is not text (`frames` must be a list), the whole call is refused with HTTP status 400 and `{"error": "…"}` saying what is wrong. An empty `frames` list is refused the same way.
- **Hex that is not hexadecimal text.** A frame whose `hex` is empty, has an odd number of characters, or holds anything other than 0–9, a–f and A–F is an entry with `"ok": false` and `"error": "hex is not hexadecimal text"`. The other frames are still decoded.
- **Repeated ids** are allowed. `results` lists the frames in the order they were sent.
- **Limits.** One call takes at most 1,000 frames, and each frame at most 2,048 bytes (4,096 hexadecimal characters). A call over either limit is refused with HTTP status 400 and an `error` that names the limit.
- **Values JSON cannot carry.** When the library gives a value that JSON cannot carry, such as a floating-point "not a number" or infinity, the frame still has `"ok": true`. That field's value is sent as `null` and its name is listed in `not_json`, in field order. All other fields are sent unchanged. `not_json` appears only when it lists at least one field, for example `{"id": "a3", "ok": true, "fields": {"x": 1, "y": null}, "not_json": ["y"]}`.
