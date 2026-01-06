# ngrok Setup Guide

This guide will help you set up ngrok to expose your local Traffic Light API to the internet.

## Installation

### Option 1: Homebrew (macOS - Recommended)
```bash
brew install ngrok
```

### Option 2: Direct Download
1. Visit https://ngrok.com/download
2. Download for your operating system
3. Extract and add to your PATH

### Option 3: Using npm
```bash
npm install -g ngrok
```

## Quick Start

1. **Make sure your Flask server is running:**
   ```bash
   cd stoplight-api
   python3 app.py
   ```
   Server should be running on `http://localhost:5001`

2. **In a new terminal, start ngrok:**
   ```bash
   ngrok http 5001
   ```

3. **Copy your public URL:**
   ngrok will display something like:
   ```
   Forwarding   https://abc123.ngrok.io -> http://localhost:5001
   ```

4. **Use the public URL:**
   ```bash
   # Instead of localhost:5001, use your ngrok URL
   curl https://abc123.ngrok.io/api/status
   ```

## ngrok Features

### Free Account Benefits
- Get a persistent URL (with account)
- View request logs in ngrok dashboard
- HTTPS by default
- No installation required for basic use

### Sign Up (Optional but Recommended)
1. Visit https://dashboard.ngrok.com/signup
2. Get your authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
3. Configure: `ngrok config add-authtoken YOUR_AUTH_TOKEN`

## Using ngrok with Your API

### Example API Calls with ngrok URL

**Get Status:**
```bash
curl https://your-ngrok-url.ngrok.io/api/status
```

**Set Light:**
```bash
curl -X POST https://your-ngrok-url.ngrok.io/api/set-light \
  -H "Content-Type: application/json" \
  -d '{"color": "green"}'
```

**Get History:**
```bash
curl https://your-ngrok-url.ngrok.io/api/history
```

**Get Logs:**
```bash
curl "https://your-ngrok-url.ngrok.io/api/logs?limit=10"
```

## n8n Integration with ngrok

When using ngrok, update your n8n HTTP Request nodes:

**URL:** `https://your-ngrok-url.ngrok.io/api/status`

Instead of: `http://localhost:5001/api/status`

## Important Notes

1. **ngrok URL Changes:** Free accounts get a new URL each time you restart ngrok. Paid accounts can get persistent URLs.

2. **Keep ngrok Running:** The tunnel only works while ngrok is running. Keep the terminal open.

3. **HTTPS:** ngrok provides HTTPS by default, which is great for secure connections.

4. **Request Inspection:** Visit `http://localhost:4040` to see all requests going through ngrok.

5. **Web Interface:** ngrok provides a web interface at `http://localhost:4040` to inspect requests.

## Troubleshooting

### Port Already in Use
If port 5001 is in use, you can:
- Change Flask port in `app.py`
- Or use ngrok with a different local port

### Connection Refused
- Make sure Flask server is running on port 5001
- Check that ngrok is pointing to the correct port

### SSL Certificate Warnings
- ngrok uses valid SSL certificates, so this shouldn't be an issue
- If you see warnings, they're likely from your local setup, not ngrok

## Stopping ngrok

Press `Ctrl+C` in the terminal where ngrok is running, or close the terminal.


