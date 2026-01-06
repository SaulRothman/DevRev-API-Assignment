# 🚦 Traffic Light Simulator API

A complete traffic light management system with a Python/Flask backend, API explorer interface, and real-time debug dashboard.

## Features

- **RESTful API** for traffic light control
- **Interactive API Documentation** (Swagger/OpenAPI)
- **Real-time Debug Dashboard** with API call logging
- **Visual Traffic Light Display** on main page
- **Request/Response Logging** middleware
- **CORS Enabled** for external access
- **ngrok Support** for public tunneling

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd stoplight-api
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure DevRev Plug SDK (Optional):**
   - Get your Plug App ID from DevRev Settings > Support > Plug Settings
   - Set environment variable: `export PLUG_APP_ID="your-app-id"`
   - Or see `PLUG_SETUP.md` for detailed instructions

## Running Locally

1. **Start the Flask application:**
   ```bash
   python app.py
   ```

2. **Access the application:**
   - Main page: http://localhost:5000/
   - Debug dashboard: http://localhost:5000/debug
   - API documentation: http://localhost:5000/api-docs

## API Endpoints

### 1. Get Current Status
```bash
GET /api/status
```

**Response:**
```json
{
  "color": "RED",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

**cURL Example:**
```bash
curl http://localhost:5000/api/status
```

### 2. Set Light Color
```bash
POST /api/set-light
Content-Type: application/json

{
  "color": "GREEN"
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

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/set-light \
  -H "Content-Type: application/json" \
  -d '{"color": "GREEN"}'
```

### 3. Get History
```bash
GET /api/history
```

**Response:**
```json
{
  "history": [
    {
      "from": "RED",
      "to": "YELLOW",
      "timestamp": "2024-01-15T10:29:00.123456"
    }
  ],
  "count": 1
}
```

**cURL Example:**
```bash
curl http://localhost:5000/api/history
```

### 4. Auto Cycle
```bash
POST /api/cycle
Content-Type: application/json

{
  "delay": 2
}
```

**Response:**
```json
{
  "message": "Cycle initiated",
  "cycle": ["RED", "YELLOW", "GREEN"],
  "delay_seconds": 2
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/cycle \
  -H "Content-Type: application/json" \
  -d '{"delay": 2}'
```

### 5. Get API Logs
```bash
GET /api/logs?limit=50&endpoint=/api/status&method=GET&status_code=200
```

**Query Parameters:**
- `limit` (optional): Maximum number of logs (default: 50, max: 100)
- `endpoint` (optional): Filter by endpoint path
- `method` (optional): Filter by HTTP method
- `status_code` (optional): Filter by status code

**Response:**
```json
{
  "logs": [
    {
      "timestamp": "2024-01-15T10:30:00.123456",
      "method": "GET",
      "endpoint": "/api/status",
      "request_payload": null,
      "status_code": 200,
      "response_body": {"color": "RED", "timestamp": "..."},
      "response_time_ms": 12.34,
      "source_ip": "127.0.0.1",
      "user_agent": "Mozilla/5.0..."
    }
  ],
  "count": 1,
  "total_logs": 50
}
```

**cURL Example:**
```bash
curl "http://localhost:5000/api/logs?limit=10"
```

### 6. Export Logs
```bash
GET /api/logs/export
```

Downloads all logs as a JSON file.

**cURL Example:**
```bash
curl http://localhost:5000/api/logs/export -o api_logs.json
```

### 7. Clear Logs
```bash
POST /api/logs/clear
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/logs/clear
```

## Setting Up ngrok Tunnel

1. **Install ngrok:**
   - Download from https://ngrok.com/download
   - Or use Homebrew: `brew install ngrok`

2. **Start your Flask application:**
   ```bash
   python app.py
   ```

3. **In a new terminal, start ngrok:**
   ```bash
   ngrok http 5000
   ```

4. **Copy the public URL:**
   - ngrok will display a URL like: `https://abc123.ngrok.io`
   - Use this URL to access your API from anywhere

5. **Update API documentation:**
   - The Swagger UI will automatically work with the ngrok URL
   - All endpoints will be accessible via the public URL

## DevRev Integration

### Webhook Configuration

When integrating with DevRev agents, use the ngrok public URL:

```
https://your-ngrok-url.ngrok.io/api/set-light
```

### Sample DevRev Agent Payload

```json
{
  "color": "GREEN"
}
```

### Authentication (Optional)

If you need to add authentication, you can modify the Flask app to check for API keys:

```python
API_KEY = os.getenv("API_KEY", "your-secret-key")

@app.before_request
def check_api_key():
    if request.path.startswith("/api") and request.path != "/api-docs":
        api_key = request.headers.get("X-API-Key")
        if api_key != API_KEY:
            return jsonify({"error": "Unauthorized"}), 401
```

Then include the header in requests:
```bash
curl -X POST https://your-ngrok-url.ngrok.io/api/set-light \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-key" \
  -d '{"color": "GREEN"}'
```

## Debug Dashboard Features

The debug dashboard (`/debug`) provides:

- **Real-time traffic light status** display
- **Live API call log table** with:
  - Timestamp
  - HTTP Method
  - Endpoint path
  - Request payload
  - Response status code
  - Response body
  - Response time (milliseconds)
  - Source IP address
- **Auto-refresh** every 3 seconds (toggleable)
- **Filtering** by endpoint, method, or status code
- **Export logs** as JSON
- **Clear logs** button
- **Color-coded status codes** (green for 2xx, yellow for 3xx, red for 4xx/5xx)

## Project Structure

```
stoplight-api/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   ├── index.html        # Main page with traffic light
│   └── debug.html        # Debug dashboard
└── static/
    ├── css/
    │   ├── style.css     # Main page styles
    │   └── debug.css     # Debug dashboard styles
    └── js/
        ├── main.js       # Main page JavaScript
        └── debug.js      # Debug dashboard JavaScript
```

## Example Request/Response Payloads

### Set Light to Red
**Request:**
```bash
POST /api/set-light
{
  "color": "red"
}
```

**Response:**
```json
{
  "color": "RED",
  "timestamp": "2024-01-15T10:30:00.123456",
  "message": "Light set to RED"
}
```

### Get Status
**Request:**
```bash
GET /api/status
```

**Response:**
```json
{
  "color": "YELLOW",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the last line in `app.py`:
```python
app.run(debug=True, host="0.0.0.0", port=5001)  # Change port number
```

### CORS Issues
CORS is enabled by default. If you encounter issues, check that `Flask-CORS` is installed and the app is using `CORS(app)`.

### Logs Not Appearing
- Ensure you're accessing API endpoints (not static files)
- Check browser console for JavaScript errors
- Verify the auto-refresh is enabled in the debug dashboard

## License

MIT

