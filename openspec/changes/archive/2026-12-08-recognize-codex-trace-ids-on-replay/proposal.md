## Why

Native Codex requests carry session, thread and turn UUIDs in client metadata. The replay verifier currently treats these fields as unknown and declines otherwise portable conversation history during capacity failover.

## What Changes

Recognize the four UUID metadata fields on verified fresh requests. Apply existing ownership checks to the request body, files and routing headers. Cover the native capacity envelope and a request with tool history on the HTTP route.
