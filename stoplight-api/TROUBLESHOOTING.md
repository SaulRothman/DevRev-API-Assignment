# Troubleshooting API Status Endpoint

## Issue: Not Getting Status in API Call

If you're encountering issues retrieving the status, here are common causes and solutions:

## Common Issues

### 1. ngrok Browser Warning Page

**Symptom:** Getting HTML instead of JSON, or "decoding the response" errors.

**Solution:** Include the bypass header in your request:

```bash
curl -H "ngrok-skip-browser-warning: true" \
  https://samella-forced-darrin.ngrok-free.dev/api/status
```

**For n8n:**
- Add header: `ngrok-skip-browser-warning: true`

**For JavaScript:**
```javascript
fetch('https://samella-forced-darrin.ngrok-free.dev/api/status', {
    headers: {
        'ngrok-skip-browser-warning': 'true'
    }
})
```

### 2. Response Format

The API always returns valid JSON. Expected response:

```json
{
  "color": "RED",
  "timestamp": "2025-12-31T20:26:35.543302"
}
```

### 3. Testing the Endpoint

**Test with curl:**
```bash
# With bypass header (recommended)
curl -H "ngrok-skip-browser-warning: true" \
  https://samella-forced-darrin.ngrok-free.dev/api/status

# Check response format
curl -H "ngrok-skip-browser-warning: true" \
  https://samella-forced-darrin.ngrok-free.dev/api/status | python3 -m json.tool
```

**Test locally (if ngrok has issues):**
```bash
curl http://localhost:5001/api/status
```

### 4. Verify Server is Running

Check if Flask server is running:
```bash
curl http://localhost:5001/api/status
```

Check if ngrok is running:
```bash
curl http://localhost:4040/api/tunnels
```

### 5. Common Error Responses

**If you get HTML:**
- You're hitting the ngrok warning page
- Add the `ngrok-skip-browser-warning: true` header

**If you get connection refused:**
- Flask server might not be running
- Start it: `python3 app.py`

**If you get 404:**
- Check the URL - should be `/api/status` not `/status`
- Full URL: `https://samella-forced-darrin.ngrok-free.dev/api/status`

**If you get 500:**
- Check Flask server logs for errors
- The endpoint has error handling and should return JSON even on errors

## Expected Response Format

**Success (200):**
```json
{
  "color": "RED",
  "timestamp": "2025-12-31T20:26:35.543302"
}
```

**Error (500):**
```json
{
  "error": "Failed to retrieve status",
  "message": "Error details",
  "color": null,
  "timestamp": null
}
```

## Quick Test Script

```bash
#!/bin/bash
# Test the status endpoint

URL="https://samella-forced-darrin.ngrok-free.dev/api/status"

echo "Testing status endpoint..."
echo "URL: $URL"
echo ""

response=$(curl -s -H "ngrok-skip-browser-warning: true" "$URL")

echo "Response:"
echo "$response" | python3 -m json.tool

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Valid JSON response received!"
    color=$(echo "$response" | python3 -c "import sys, json; print(json.load(sys.stdin)['color'])")
    echo "Current light color: $color"
else
    echo ""
    echo "❌ Invalid response - might be HTML from ngrok warning page"
    echo "Make sure to include: ngrok-skip-browser-warning: true header"
fi
```

## Still Having Issues?

1. Check ngrok web interface: `http://localhost:4040` - see all requests
2. Check Flask server logs for errors
3. Test locally first: `curl http://localhost:5001/api/status`
4. Verify ngrok tunnel is active: `curl http://localhost:4040/api/tunnels`


