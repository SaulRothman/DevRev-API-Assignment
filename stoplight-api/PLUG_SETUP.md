# DevRev Plug SDK Setup Guide

The DevRev Plug SDK has been installed in the Traffic Light Simulator project. Follow these steps to configure it with your unique App ID.

## Getting Your Unique App ID

1. Log in to your DevRev account
2. Go to **Settings** (click the settings icon in the top-left corner)
3. Navigate to **Support > Plug Settings**
4. If Plug is not enabled, click **Enable Plug**
5. Under the **Configuration** tab, copy your **Unique App ID**

## Configuration Options

### Option 1: Environment Variable (Recommended)

Set the `PLUG_APP_ID` environment variable before running the application:

```bash
export PLUG_APP_ID="your-unique-app-id-here"
python app.py
```

### Option 2: Update app.py Directly

Edit `app.py` and replace `YOUR_UNIQUE_APP_ID` with your actual App ID:

```python
app.config['PLUG_APP_ID'] = os.getenv('PLUG_APP_ID', 'your-actual-app-id-here')
```

### Option 3: Use .env File (if using python-dotenv)

Create a `.env` file in the project root:

```
PLUG_APP_ID=your-unique-app-id-here
```

## Disabling the Chat Widget

If you don't want the chat widget to appear (e.g., for API-only usage), you can disable it by modifying the initialization script in the templates:

```javascript
window.plugSDK.init({
  app_id: 'your-app-id',
  disable_plug_chat_window: true,  // Add this line
});
```

## Content Security Policy (CSP)

If you're using Content Security Policy headers, ensure these domains are allowed:

- `https://api.devrev.ai`
- `https://plug-platform.devrev.ai`
- `https://ingestion-useast1.devrev.ai` (US East region)
- `https://ingestion-eucentral1.devrev.ai` (EU Central region)
- `https://ingestion-apsouth1.devrev.ai` (AP South region)
- `http://ingestion-apsoutheast1.devrev.ai` (AP South East 1 region)
- `http://ingestion-apsoutheast2.devrev.ai` (AP South East 2 region)

## Verification

After configuration:

1. Start the Flask application: `python app.py`
2. Visit http://localhost:5001/ or http://localhost:5001/debug
3. The Plug chat widget should appear in the bottom-right corner (unless disabled)
4. Check the browser console for any initialization errors

## Pages with Plug SDK

The Plug SDK is installed on:
- Main page: `/` (index.html)
- Debug dashboard: `/debug` (debug.html)

## Troubleshooting

- **Widget not appearing**: Check that your App ID is correct and Plug is enabled in DevRev
- **Console errors**: Verify the script is loading from `https://plug-platform.devrev.ai/static/plug.js`
- **CSP blocking**: Add the required domains to your Content Security Policy

## Next Steps

After the widget is installed, you can:
- [Identify your customers](https://devrev.ai/docs/sdks/web/user-identity) and update their information
- Customize the widget appearance and behavior
- Integrate with your support workflows

For more information, visit the [DevRev Plug SDK Documentation](https://devrev.ai/docs/sdks/web).


