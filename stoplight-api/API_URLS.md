# Traffic Light API - Public URLs

## Current ngrok URL

**Base URL:** `https://samella-forced-darrin.ngrok-free.dev`

> **Note:** Free ngrok accounts get random URLs that change each time you restart ngrok. For a persistent "ramzor" subdomain, you'll need to upgrade to a paid ngrok plan.

## API Endpoints

All endpoints follow the pattern: `{BASE_URL}/api/{endpoint}`

### Traffic Light Control

- **Get Status:** `https://samella-forced-darrin.ngrok-free.dev/api/status`
- **Set Light:** `https://samella-forced-darrin.ngrok-free.dev/api/set-light`
- **Get History:** `https://samella-forced-darrin.ngrok-free.dev/api/history`
- **Auto Cycle:** `https://samella-forced-darrin.ngrok-free.dev/api/cycle`

### Debug & Monitoring

- **Get Logs:** `https://samella-forced-darrin.ngrok-free.dev/api/logs`
- **Export Logs:** `https://samella-forced-darrin.ngrok-free.dev/api/logs/export`
- **Clear Logs:** `https://samella-forced-darrin.ngrok-free.dev/api/logs/clear`

## Web Pages

- **Main Page:** `https://samella-forced-darrin.ngrok-free.dev/`
- **Debug Dashboard:** `https://samella-forced-darrin.ngrok-free.dev/debug`
- **API Documentation:** `https://samella-forced-darrin.ngrok-free.dev/api-docs`

## Getting a Persistent "ramzor" Domain

To get `ramzor.ngrok-free.dev` or `ramzor.ngrok.app`:

1. **Upgrade to ngrok Paid Plan:**
   - Visit: https://dashboard.ngrok.com/billing/choose-a-plan
   - Choose a plan (Starter plan supports custom domains)

2. **Reserve Your Domain:**
   - Go to ngrok dashboard
   - Navigate to Domains section
   - Reserve "ramzor" subdomain

3. **Start ngrok with Custom Domain:**
   ```bash
   ngrok http 5001 --domain=ramzor.ngrok.app
   ```

## For n8n Integration

Use these URLs in your n8n HTTP Request nodes:

**Example - Get Status:**
- **Method:** GET
- **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/status`

**Example - Set Light:**
- **Method:** POST
- **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/set-light`
- **Headers:** `Content-Type: application/json`
- **Body:** `{"color": "green"}`

## Finding Your Current URL

If ngrok restarts and you get a new URL:

1. Check ngrok web interface: `http://localhost:4040`
2. Or run: `curl http://localhost:4040/api/tunnels | python3 -m json.tool`

## Updating This File

When you get a new ngrok URL, update this file with the new base URL, or use environment variables in your integrations.


