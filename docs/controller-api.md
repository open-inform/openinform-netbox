# OpenInform controller API contract

The plugin uses two OpenInform endpoints and sends the configured token as an `Authorization: Bearer <token>` header. It does not call device mutation endpoints.

## Database health

```http
GET /healthz/db
Accept: application/json
Authorization: Bearer <token>
```

A successful response has this shape:

```json
{
  "provider": "Microsoft.EntityFrameworkCore.Sqlite",
  "canConnect": true
}
```

`provider` may be null or a string. `canConnect` must be a boolean. A false value fails synchronization so an unhealthy controller does not replace a good inventory snapshot.

## Device inventory

```http
GET /api/devices/
Accept: application/json
Authorization: Bearer <token>
```

The response is a JSON array, not a paginated object. Each item has the following fields:

| Field | JSON type | Required | Plugin handling |
|---|---|---|---|
| `id` | Positive integer | Yes | Stored as the controller-local device ID |
| `mac` | String | Yes | Normalized to 12 lowercase hexadecimal characters |
| `name` | String or null | No | Display name, maximum 128 characters |
| `model` | String or null | No | Reported model, maximum 100 characters |
| `modelDisplay` | String or null | No | Human-friendly model, maximum 200 characters |
| `firmwareVersion` | String or null | No | Firmware version, maximum 200 characters |
| `ipAddress` | String or null | No | Valid IPv4 or IPv6 address |
| `state` | String | Yes | Controller state, maximum 50 characters |
| `adoptedAt` | ISO 8601 string or null | No | Timezone-aware timestamp; a missing offset is treated as UTC |
| `lastInformAt` | ISO 8601 string or null | No | Same timestamp handling as `adoptedAt` |

Example with documentation-only addresses:

```json
[
  {
    "id": 7,
    "mac": "0200000a0b0c",
    "name": "Access switch",
    "model": "USW24",
    "modelDisplay": "Example Switch 24",
    "firmwareVersion": "1.2.3",
    "ipAddress": "192.0.2.10",
    "state": "Adopted",
    "adoptedAt": "2026-01-02T03:04:05Z",
    "lastInformAt": "2026-01-02T03:05:06Z"
  }
]
```

The MAC may also contain colon, hyphen, or dot separators. Duplicate normalized MAC addresses, malformed timestamps, invalid IP addresses, and unexpected field types fail the entire sync. Unknown JSON fields are ignored and are not stored.

The plugin derives the NetBox custom field value by prefixing the normalized MAC with `device:`. For the example above, `cf_openinform_id` is `device:0200000a0b0c`.

HTTP 401 and 403 responses are reported as authentication failures. Other HTTP error statuses include a short JSON `detail`, `error`, or `title` value when available. The configured token is redacted from error text. Non-JSON success responses and invalid inventory payloads fail without changing the existing snapshot.
