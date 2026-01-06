# Bypassing ngrok Browser Warning

The ngrok free plan shows a warning page when accessed via browser. This has been configured to bypass it automatically.

## Automatic Bypass

All JavaScript API calls from the web pages now include the `ngrok-skip-browser-warning` header automatically. This means:

- ✅ Main page API calls work without warning
- ✅ Debug dashboard API calls work without warning
- ✅ All fetch requests include the bypass header

## For API Clients (curl, n8n, etc.)

When making API calls from code or tools, include this header:

### curl Example:
```bash
curl -H "ngrok-skip-browser-warning: true" \
  https://samella-forced-darrin.ngrok-free.dev/api/status
```

### n8n HTTP Request Node:
Add a header:
- **Name:** `ngrok-skip-browser-warning`
- **Value:** `true`

### Python requests:
```python
import requests

headers = {
    'ngrok-skip-browser-warning': 'true'
}
response = requests.get('https://samella-forced-darrin.ngrok-free.dev/api/status', headers=headers)
```

### JavaScript fetch:
```javascript
fetch('https://samella-forced-darrin.ngrok-free.dev/api/status', {
    headers: {
        'ngrok-skip-browser-warning': 'true'
    }
})
```

## Alternative: Custom User-Agent

You can also bypass by using a non-standard User-Agent:

```bash
curl -H "User-Agent: MyApp/1.0" \
  https://samella-forced-darrin.ngrok-free.dev/api/status
```

## Note

The warning page only appears for:
- Browser access (detects standard browser User-Agents)
- Requests without the bypass header

API clients and the web app JavaScript now handle this automatically.


