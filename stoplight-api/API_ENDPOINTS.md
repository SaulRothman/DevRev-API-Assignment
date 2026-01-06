# Traffic Light API - Complete Endpoint List

## Base URL
**Current ngrok URL:** `https://samella-forced-darrin.ngrok-free.dev`

All endpoints follow the pattern: `{BASE_URL}/api/{endpoint}`

---

## 🚦 Traffic Light Control Endpoints

### 1. Get Current Status
**GET** `/api/status`

Returns the current traffic light color and timestamp.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/status`

**No parameters required**

**Response:**
```json
{
  "color": "RED",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

**Example:**
```bash
curl https://samella-forced-darrin.ngrok-free.dev/api/status
```

---

### 2. Set Traffic Light Color
**POST** `/api/set-light`

Sets the traffic light to a specific color (RED, YELLOW, or GREEN).

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/set-light`

**Request Body:**
```json
{
  "color": "green"
}
```

**Valid colors:** `red`, `yellow`, `green` (case-insensitive)

**Response:**
```json
{
  "color": "GREEN",
  "timestamp": "2024-01-15T10:30:00.123456",
  "message": "Light set to GREEN"
}
```

**Example:**
```bash
curl -X POST https://samella-forced-darrin.ngrok-free.dev/api/set-light \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{"color": "green"}'
```

---

### 3. Get State Change History
**GET** `/api/history`

Returns the last 10 state changes with timestamps.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/history`

**No parameters required**

**Response:**
```json
{
  "history": [
    {
      "from": "RED",
      "to": "YELLOW",
      "timestamp": "2024-01-15T10:29:00.123456"
    },
    {
      "from": "YELLOW",
      "to": "GREEN",
      "timestamp": "2024-01-15T10:30:00.123456"
    }
  ],
  "count": 2
}
```

**Example:**
```bash
curl https://samella-forced-darrin.ngrok-free.dev/api/history
```

---

### 4. Auto Cycle Through Colors
**POST** `/api/cycle`

Automatically cycles the traffic light through RED → YELLOW → GREEN.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/cycle`

**Request Body (optional):**
```json
{
  "delay": 2
}
```

**Parameters:**
- `delay` (optional): Seconds between color changes (default: 1)

**Response:**
```json
{
  "message": "Cycle initiated",
  "cycle": ["RED", "YELLOW", "GREEN"],
  "delay_seconds": 2
}
```

**Example:**
```bash
curl -X POST https://samella-forced-darrin.ngrok-free.dev/api/cycle \
  -H "Content-Type: application/json" \
  -H "ngrok-skip-browser-warning: true" \
  -d '{"delay": 2}'
```

---

## 🔍 Debug & Monitoring Endpoints

### 5. Get API Call Logs
**GET** `/api/logs`

Returns detailed logs of all API requests with filtering options.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/logs`

**Query Parameters (all optional):**
- `limit` - Maximum number of logs (default: 50, max: 100)
- `endpoint` - Filter by endpoint path (partial match)
- `method` - Filter by HTTP method (GET, POST, etc.)
- `status_code` - Filter by status code (200, 400, etc.)

**Response:**
```json
{
  "logs": [
    {
      "timestamp": "2024-01-15T10:30:00.123456",
      "method": "POST",
      "endpoint": "/api/set-light",
      "request_payload": {"color": "GREEN"},
      "status_code": 200,
      "response_body": {"color": "GREEN", "message": "Light set to GREEN"},
      "response_time_ms": 12.34,
      "source_ip": "127.0.0.1",
      "user_agent": "Mozilla/5.0..."
    }
  ],
  "count": 1,
  "total_logs": 50
}
```

**Examples:**
```bash
# Get last 50 logs
curl https://samella-forced-darrin.ngrok-free.dev/api/logs

# Get last 10 logs
curl "https://samella-forced-darrin.ngrok-free.dev/api/logs?limit=10"

# Filter by POST method
curl "https://samella-forced-darrin.ngrok-free.dev/api/logs?method=POST"

# Filter by status code
curl "https://samella-forced-darrin.ngrok-free.dev/api/logs?status_code=200"

# Combine filters
curl "https://samella-forced-darrin.ngrok-free.dev/api/logs?limit=20&method=POST&status_code=200"
```

---

### 6. Export Logs as JSON
**GET** `/api/logs/export`

Downloads all API logs as a JSON file.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/logs/export`

**No parameters required**

**Response:** JSON file download

**Example:**
```bash
curl https://samella-forced-darrin.ngrok-free.dev/api/logs/export -o api_logs.json
```

---

### 7. Clear All Logs
**POST** `/api/logs/clear`

Permanently deletes all stored API logs.

**URL:** `https://samella-forced-darrin.ngrok-free.dev/api/logs/clear`

**No parameters required**

**Response:**
```json
{
  "message": "Logs cleared",
  "count": 0
}
```

**Example:**
```bash
curl -X POST https://samella-forced-darrin.ngrok-free.dev/api/logs/clear \
  -H "ngrok-skip-browser-warning: true"
```

---

## 🌐 Web Pages

### Main Page
**URL:** `https://samella-forced-darrin.ngrok-free.dev/`

Visual traffic light simulator with controls.

### Debug Dashboard
**URL:** `https://samella-forced-darrin.ngrok-free.dev/debug`

Real-time API call monitoring and debugging interface.

### API Documentation (Swagger)
**URL:** `https://samella-forced-darrin.ngrok-free.dev/api-docs`

Interactive API documentation with testing interface.

---

## 📝 Quick Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/status` | Get current light status |
| POST | `/api/set-light` | Set light color |
| GET | `/api/history` | Get state change history |
| POST | `/api/cycle` | Auto-cycle through colors |
| GET | `/api/logs` | Get API call logs |
| GET | `/api/logs/export` | Export logs as JSON |
| POST | `/api/logs/clear` | Clear all logs |

---

## 🔑 Authentication

**No authentication required** - All endpoints are publicly accessible.

---

## 📌 Important Notes

1. **ngrok Header:** For API calls, include `ngrok-skip-browser-warning: true` header to bypass warning page
2. **CORS:** Enabled for all origins
3. **Rate Limiting:** None (for development)
4. **Data Storage:** In-memory (resets on server restart)

---

## 🔄 Finding Your Current ngrok URL

If ngrok restarts and you get a new URL:

1. Check ngrok web interface: `http://localhost:4040`
2. Or run: `curl http://localhost:4040/api/tunnels | python3 -m json.tool`
3. Look for the `public_url` field in the response


