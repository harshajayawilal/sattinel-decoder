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

## What the service never does

- It does not convert values to units, check limits or analyse anything. Field names and values pass through exactly as the library gives them.
- It keeps no data and holds no key.

## Not fixed yet

Task D-2 settles these with the owner and writes the result here:

1. The answer when `decoder` names a module that does not exist.
2. The answer when the request itself is malformed, for example when `hex` is not hexadecimal text.
3. The largest number of frames accepted in one call.
