# Setting Up ngrok with Custom Subdomain "ramzor"

To use a custom subdomain like "ramzor" with ngrok, you need to:

## Step 1: Sign Up for ngrok Account

1. Visit https://dashboard.ngrok.com/signup
2. Create a free account (or upgrade for more features)

## Step 2: Get Your Authtoken

1. After signing up, go to: https://dashboard.ngrok.com/get-started/your-authtoken
2. Copy your authtoken

## Step 3: Configure ngrok

Run this command with your authtoken:

```bash
ngrok config add-authtoken YOUR_AUTH_TOKEN_HERE
```

## Step 4: Start ngrok with Custom Subdomain

For a custom subdomain, you have two options:

### Option A: Using ngrok Domain (Free/Paid)

```bash
ngrok http 5001 --domain=ramzor.ngrok-free.app
```

Or if you have a paid plan:

```bash
ngrok http 5001 --domain=ramzor.ngrok.app
```

### Option B: Reserved Domain (Paid Plan Required)

If you want `ramzor.ngrok.io` or a completely custom domain, you need:
1. A paid ngrok plan
2. Reserve the domain in ngrok dashboard
3. Then use: `ngrok http 5001 --domain=ramzor.ngrok.io`

## Quick Start (Without Custom Subdomain - Works Immediately)

If you just want to get started quickly without setting up authentication:

```bash
ngrok http 5001
```

This will give you a random URL like `https://abc123.ngrok-free.app` that works immediately.

## Your API URLs with ramzor

Once configured, your API endpoints will be:

- **Get Status:** `https://ramzor.ngrok-free.app/api/status`
- **Set Light:** `https://ramzor.ngrok-free.app/api/set-light`
- **Get History:** `https://ramzor.ngrok-free.app/api/history`
- **Get Logs:** `https://ramzor.ngrok-free.app/api/logs`

## Testing

```bash
# Test the status endpoint
curl https://ramzor.ngrok-free.app/api/status

# Set light to green
curl -X POST https://ramzor.ngrok-free.app/api/set-light \
  -H "Content-Type: application/json" \
  -d '{"color": "green"}'
```

## Note

The free ngrok plan has some limitations:
- Random URLs change each time (unless using reserved domains)
- Limited connections per minute
- For persistent "ramzor" subdomain, consider upgrading to a paid plan


