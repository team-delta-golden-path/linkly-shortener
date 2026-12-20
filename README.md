# linkly-shortener

Linkly's URL shortener. Built from linkly-service-template.

| Endpoint | What it does |
| --- | --- |
| `POST /links` with `{"url": "https://..."}` | Returns `201` with a short code and short URL |
| `GET /<code>` | `307` redirect to the original URL, `404` if unknown |
| `GET /healthz` | `200 ok`, used by the chart's probes |

Listens on 8080 and runs as user 10001. Links are kept in memory, so they are lost on restart and the service runs one replica.

Dev: https://linkly-shortener.dev.delta.tm-ibrahimali.com

```bash
curl -X POST https://linkly-shortener.dev.delta.tm-ibrahimali.com/links \
  -H 'content-type: application/json' -d '{"url":"https://example.com"}'
```
