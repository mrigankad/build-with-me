# API limits

The REST API allows 600 requests per minute per workspace. When you go over, the API returns
HTTP 429 with a Retry-After header in seconds. Bulk imports should use the batch endpoint, which
accepts up to 500 events per call. Webhooks are sent up to 5 times with exponential backoff.
Tokens are created on the Developers page and can be limited to read only access.
