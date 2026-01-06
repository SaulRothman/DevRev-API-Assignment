"""
Traffic Light Simulator API
Flask application with RESTful API, logging middleware, and debug dashboard
"""

from flask import Flask, request, jsonify, render_template, Response
from flask_cors import CORS
from flasgger import Swagger
from werkzeug.exceptions import BadRequest
from collections import deque
from datetime import datetime
import json
import os
import time
import threading

# WSGI middleware to prevent JSON parsing for GET requests
class PreventJSONParsingMiddleware:
    """WSGI middleware to strip Content-Type header for GET requests to prevent JSON parsing errors"""
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        # If it's a GET/HEAD/OPTIONS request, ALWAYS remove Content-Type if it's JSON
        # This prevents Flask from trying to parse JSON at all
        if environ['REQUEST_METHOD'] in ['GET', 'HEAD', 'OPTIONS']:
            content_type = environ.get('CONTENT_TYPE', '').lower()
            
            # For GET requests, never allow JSON Content-Type - it causes parsing errors
            if 'application/json' in content_type:
                # Remove Content-Type completely to prevent Flask from trying to parse JSON
                if 'CONTENT_TYPE' in environ:
                    del environ['CONTENT_TYPE']
                # Also ensure content length is 0
                if 'CONTENT_LENGTH' in environ:
                    environ['CONTENT_LENGTH'] = '0'
                # Clear any input stream
                if 'wsgi.input' in environ:
                    # Reset the input stream to empty
                    environ['wsgi.input'] = type('EmptyStream', (), {
                        'read': lambda self, size=-1: b'',
                        'readline': lambda self, size=-1: b'',
                        'readlines': lambda self, hint=-1: [],
                        '__iter__': lambda self: iter([]),
                    })()
        
        return self.app(environ, start_response)

app = Flask(__name__)
CORS(app)  # Enable CORS for external access
# Wrap app with middleware AFTER CORS to prevent JSON parsing
# This ensures CORS headers are added, but we still prevent JSON parsing
app.wsgi_app = PreventJSONParsingMiddleware(app.wsgi_app)

# Override Flask's request.get_json and is_json to prevent errors for GET requests
from flask import Request as FlaskRequest
from flask.wrappers import Request as FlaskWrappersRequest
from werkzeug.wrappers.request import Request as WerkzeugRequest

# Store original methods
original_get_json = FlaskRequest.get_json
original_is_json = WerkzeugRequest.is_json
original_on_json_loading_failed = FlaskWrappersRequest.on_json_loading_failed

def safe_get_json(self, force=False, silent=False, cache=True):
    """Override get_json to never parse JSON for GET/HEAD/OPTIONS requests"""
    if self.method in ['GET', 'HEAD', 'OPTIONS']:
        # For GET requests, never try to parse JSON
        return None
    # For other methods, use the original behavior
    try:
        return original_get_json(self, force=force, silent=silent, cache=cache)
    except BadRequest:
        # If JSON parsing fails, return None instead of raising
        if silent:
            return None
        raise

def safe_is_json(self):
    """Override is_json to return False for GET/HEAD/OPTIONS requests"""
    if self.method in ['GET', 'HEAD', 'OPTIONS']:
        return False
    # For other methods, use original behavior
    try:
        return original_is_json.__get__(self, type(self))
    except:
        # Fallback: check Content-Type manually
        return self.content_type is not None and 'application/json' in self.content_type.lower()

def safe_on_json_loading_failed(self, e):
    """Override on_json_loading_failed to not raise errors for GET requests"""
    if self.method in ['GET', 'HEAD', 'OPTIONS']:
        # For GET requests, don't raise an error, just return None
        return None
    # For other methods, use the original behavior
    return original_on_json_loading_failed(self, e)

# Monkey patch the request class
FlaskRequest.get_json = safe_get_json
FlaskWrappersRequest.get_json = safe_get_json
# Override is_json property
FlaskRequest.is_json = property(safe_is_json)
FlaskWrappersRequest.is_json = property(safe_is_json)
# Override on_json_loading_failed
FlaskWrappersRequest.on_json_loading_failed = safe_on_json_loading_failed

# Configure Flask to not automatically parse JSON for GET requests
# This prevents errors when clients send Content-Type: application/json with no body
app.config['JSON_SORT_KEYS'] = False

# DevRev Plug SDK Configuration
# Set PLUG_APP_ID environment variable or update in code
# Get your App ID from: DevRev Settings > Support > Plug Settings > Configuration
app.config['PLUG_APP_ID'] = os.getenv('PLUG_APP_ID', 'DvRvStPZG9uOmNvcmU6ZHZydi1ldS0xOmRldm8vM3dXb2RjbHJBQTpwbHVnX3NldHRpbmcvMV9ffHxfXzIwMjUtMTItMTUgMTQ6Mjg6MjcuMzI0MjI4NjMzICswMDAwIFVUQw==xlxendsDvRv')

# Swagger configuration
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/api-docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Traffic Light Simulator API",
        "description": """
        # Traffic Light Simulator API
        
        A comprehensive REST API for managing a traffic light simulator with real-time status monitoring, 
        state control, and detailed request logging capabilities.
        
        ## Features
        
        - **Traffic Light Control**: Get status, set colors, view history, and auto-cycle
        - **Debug & Monitoring**: Detailed API call logging with filtering and export
        - **Real-time Status**: Check current light state and timestamps
        - **State History**: Track the last 10 state changes
        - **Request Logging**: Monitor all API calls with full request/response details
        
        ## API Endpoints Overview
        
        ### Traffic Light Control Endpoints
        - `GET /api/status` - Get current traffic light status
        - `POST /api/set-light` - Set traffic light to specific color (RED, YELLOW, GREEN)
        - `GET /api/history` - Get history of last 10 state changes
        - `POST /api/cycle` - Automatically cycle through all colors
        
        ### Debug & Monitoring Endpoints
        - `GET /api/logs` - Get detailed API call logs with filtering
        - `GET /api/logs/export` - Export all logs as JSON file
        - `POST /api/logs/clear` - Clear all stored logs
        
        ## Full API URL Examples
        
        ### Local Development
        ```
        http://localhost:5001/api/status
        http://localhost:5001/api/set-light
        http://localhost:5001/api/history
        http://localhost:5001/api/cycle
        http://localhost:5001/api/logs
        ```
        
        ### With ngrok (Public URL)
        Current ngrok URL: `https://samella-forced-darrin.ngrok-free.dev`
        
        All endpoints are accessible via:
        ```
        https://samella-forced-darrin.ngrok-free.dev/api/status
        https://samella-forced-darrin.ngrok-free.dev/api/set-light
        https://samella-forced-darrin.ngrok-free.dev/api/history
        https://samella-forced-darrin.ngrok-free.dev/api/cycle
        https://samella-forced-darrin.ngrok-free.dev/api/logs
        https://samella-forced-darrin.ngrok-free.dev/api/logs/export
        https://samella-forced-darrin.ngrok-free.dev/api/logs/clear
        ```
        
        **Note:** To bypass ngrok browser warning, include header: `ngrok-skip-browser-warning: true`
        
        ### Example cURL Commands with Full URLs
        
        **Get Status:**
        ```bash
        # Local
        curl http://localhost:5001/api/status
        # Public (ngrok)
        curl -H "ngrok-skip-browser-warning: true" https://samella-forced-darrin.ngrok-free.dev/api/status
        ```
        
        **Set Light to Green:**
        ```bash
        # Local
        curl -X POST http://localhost:5001/api/set-light \\
          -H "Content-Type: application/json" \\
          -d '{"color": "green"}'
        # Public (ngrok)
        curl -X POST https://samella-forced-darrin.ngrok-free.dev/api/set-light \\
          -H "Content-Type: application/json" \\
          -H "ngrok-skip-browser-warning: true" \\
          -d '{"color": "green"}'
        ```
        
        **Get History:**
        ```bash
        # Local
        curl http://localhost:5001/api/history
        # Public (ngrok)
        curl -H "ngrok-skip-browser-warning: true" https://samella-forced-darrin.ngrok-free.dev/api/history
        ```
        
        **Start Auto Cycle:**
        ```bash
        # Local
        curl -X POST http://localhost:5001/api/cycle \\
          -H "Content-Type: application/json" \\
          -d '{"delay": 2}'
        # Public (ngrok)
        curl -X POST https://samella-forced-darrin.ngrok-free.dev/api/cycle \\
          -H "Content-Type: application/json" \\
          -H "ngrok-skip-browser-warning: true" \\
          -d '{"delay": 2}'
        ```
        
        **Get Logs:**
        ```bash
        # Local
        curl "http://localhost:5001/api/logs?limit=10&method=POST"
        # Public (ngrok)
        curl -H "ngrok-skip-browser-warning: true" "https://samella-forced-darrin.ngrok-free.dev/api/logs?limit=10&method=POST"
        ```
        
        **Export Logs:**
        ```bash
        curl -H "ngrok-skip-browser-warning: true" https://samella-forced-darrin.ngrok-free.dev/api/logs/export -o api_logs.json
        ```
        
        **Clear Logs:**
        ```bash
        curl -X POST -H "ngrok-skip-browser-warning: true" https://samella-forced-darrin.ngrok-free.dev/api/logs/clear
        ```
        
        ## n8n Integration Guide
        
        ### Setting Up HTTP Request Nodes in n8n
        
        n8n is a workflow automation tool that can easily integrate with this API. Here's how to configure it:
        
        #### 1. Get Traffic Light Status
        
        **Node Type:** HTTP Request
        
        **Configuration:**
        - **Method:** GET
        - **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/status`
        - **Headers:**
          - `ngrok-skip-browser-warning: true` (to bypass warning page)
        - **Response Format:** JSON
        
        **Example Response:**
        ```json
        {
          "color": "RED",
          "timestamp": "2024-01-15T10:30:00.123456"
        }
        ```
        
        #### 2. Set Traffic Light Color
        
        **Node Type:** HTTP Request
        
        **Configuration:**
        - **Method:** POST
        - **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/set-light`
        - **Headers:**
          - `Content-Type: application/json`
          - `ngrok-skip-browser-warning: true`
        - **Body:**
          ```json
          {
            "color": "{{ $json.color }}"
          }
          ```
        - **Response Format:** JSON
        
        **Dynamic Color from Previous Node:**
        ```json
        {
          "color": "{{ $('Previous Node').item.json.selectedColor }}"
        }
        ```
        
        #### 3. Get History
        
        **Node Type:** HTTP Request
        
        **Configuration:**
        - **Method:** GET
        - **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/history`
        - **Headers:**
          - `ngrok-skip-browser-warning: true`
        - **Response Format:** JSON
        
        #### 4. Start Auto Cycle
        
        **Node Type:** HTTP Request
        
        **Configuration:**
        - **Method:** POST
        - **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/cycle`
        - **Headers:**
          - `Content-Type: application/json`
          - `ngrok-skip-browser-warning: true`
        - **Body:**
          ```json
          {
            "delay": 2
          }
          ```
        
        #### 5. Get API Logs with Filters
        
        **Node Type:** HTTP Request
        
        **Configuration:**
        - **Method:** GET
        - **URL:** `https://samella-forced-darrin.ngrok-free.dev/api/logs?limit=50&method=POST&status_code=200`
        - **Headers:**
          - `ngrok-skip-browser-warning: true`
        - **Query Parameters:**
          - `limit`: 50 (optional, default: 50, max: 100)
          - `method`: POST (optional - filter by HTTP method)
          - `status_code`: 200 (optional - filter by status code)
          - `endpoint`: /api/set-light (optional - filter by endpoint path)
        - **Response Format:** JSON
        
        ### Complete n8n Workflow Example
        
        **Workflow:** Monitor and Control Traffic Light
        
        1. **Schedule Trigger** (every 5 minutes)
        2. **HTTP Request** - Get current status (`GET /api/status`)
        3. **IF Node** - Check if color is RED
        4. **HTTP Request** - Set to GREEN (`POST /api/set-light`)
        5. **HTTP Request** - Get logs (`GET /api/logs`)
        6. **Send Email** - Notify of status change
        
        ### n8n Environment Variables
        
        For easier management, use n8n environment variables:
        
        ```bash
        # Current ngrok URL
        TRAFFIC_LIGHT_API_URL=https://samella-forced-darrin.ngrok-free.dev
        ```
        
        Then in n8n HTTP Request nodes, use:
        - **URL:** `{{ $env.TRAFFIC_LIGHT_API_URL }}/api/status`
        - **Headers:** Add `ngrok-skip-browser-warning: true` to all requests
        
        ### Error Handling in n8n
        
        Add an **Error Trigger** node after HTTP Request nodes to handle:
        - Connection errors
        - 400/500 status codes
        - Timeout errors
        
        **Error Workflow:**
        1. HTTP Request node
        2. Error Trigger node (catches errors)
        3. Send notification (Slack, Email, etc.)
        
        ### Testing in n8n
        
        Use n8n's **Execute Workflow** feature to test:
        1. Click "Execute Workflow" button
        2. Check the output of each node
        3. Verify JSON responses match expected format
        4. Test error scenarios
        
        ## Quick Start
        
        1. Check current status: `GET https://samella-forced-darrin.ngrok-free.dev/api/status`
        2. Set light to green: `POST https://samella-forced-darrin.ngrok-free.dev/api/set-light` with `{"color": "green"}`
        3. View history: `GET https://samella-forced-darrin.ngrok-free.dev/api/history`
        4. Monitor API calls: `GET https://samella-forced-darrin.ngrok-free.dev/api/logs`
        5. Export logs: `GET https://samella-forced-darrin.ngrok-free.dev/api/logs/export`
        6. Clear logs: `POST https://samella-forced-darrin.ngrok-free.dev/api/logs/clear`
        
        ## Complete API Endpoint List
        
        ### Traffic Light Control
        - `GET /api/status` - Get current traffic light status
        - `POST /api/set-light` - Set traffic light color (RED, YELLOW, GREEN)
        - `GET /api/history` - Get last 10 state changes
        - `POST /api/cycle` - Automatically cycle through colors
        
        ### Debug & Monitoring
        - `GET /api/logs` - Get API call logs with filtering
        - `GET /api/logs/export` - Export all logs as JSON file
        - `POST /api/logs/clear` - Clear all stored logs
        
        ## Web Pages
        - Main Page: `https://samella-forced-darrin.ngrok-free.dev/`
        - Debug Dashboard: `https://samella-forced-darrin.ngrok-free.dev/debug`
        - API Documentation: `https://samella-forced-darrin.ngrok-free.dev/api-docs` (this page)
        
        All endpoints support CORS and can be accessed from any origin. No authentication required.
        """,
        "version": "1.0.0",
        "contact": {
            "name": "API Support"
        }
    },
    "basePath": "/api",
    "schemes": ["https"],
    "host": "samella-forced-darrin.ngrok-free.dev",
    "tags": [
        {
            "name": "Traffic Light Control",
            "description": "Endpoints for controlling and monitoring the traffic light state"
        },
        {
            "name": "Debug & Monitoring",
            "description": "Endpoints for viewing and managing API call logs"
        }
    ]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# In-memory state management
traffic_light_state = {
    "color": "RED",
    "timestamp": datetime.now().isoformat(),
    "history": deque(maxlen=10)  # Last 10 state changes
}

# Request logging storage (in-memory, max 100 entries)
api_logs = deque(maxlen=100)

# Lock for thread-safe operations
state_lock = threading.Lock()


class RequestLogger:
    """Middleware to log all API requests"""
    
    def __init__(self, app):
        self.app = app
        app.before_request(self.before_request)
        app.after_request(self.after_request)
        self.request_start_time = {}
    
    def before_request(self):
        """Capture request start time and details"""
        request_id = id(request)
        self.request_start_time[request_id] = time.time()
        
        # Prevent Flask from trying to parse JSON for GET/HEAD/OPTIONS requests
        # This avoids errors when clients send Content-Type: application/json with no body
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            # Clear the Content-Type header if it's JSON but there's no content
            # This prevents Flask from attempting JSON parsing
            if (request.content_length == 0 or request.content_length is None) and \
               request.headers.get('Content-Type', '').lower() == 'application/json':
                # Temporarily remove the Content-Type header to prevent JSON parsing
                # We'll restore it after if needed, but for GET requests we don't need it
                request.environ['CONTENT_TYPE'] = ''
                # Also clear the cached JSON
                if hasattr(request, '_cached_json'):
                    request._cached_json = (None, None)
    
    def after_request(self, response):
        """Log request and response details"""
        request_id = id(request)
        start_time = self.request_start_time.pop(request_id, time.time())
        response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        # Note: ngrok-skip-browser-warning must be in REQUEST headers, not response
        # This is handled client-side in the JavaScript files
        
        # Get request data - be very defensive to avoid JSON parsing errors
        request_data = None
        try:
            # For GET/HEAD requests, never try to parse JSON
            if request.method in ['GET', 'HEAD', 'OPTIONS']:
                if request.args:
                    request_data = dict(request.args)
            # For methods that can have bodies, check if there's actual content
            elif request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
                # Only try JSON if there's content and Content-Type suggests JSON
                if request.content_length and request.content_length > 0:
                    content_type = request.headers.get('Content-Type', '').lower()
                    if 'application/json' in content_type:
                        # Use silent=True and force=False to avoid errors
                        request_data = request.get_json(silent=True, force=False)
                    elif request.form:
                        request_data = dict(request.form)
                elif request.form:
                    request_data = dict(request.form)
                elif request.args:
                    request_data = dict(request.args)
        except Exception as e:
            # If anything goes wrong getting request data, just skip it for logging
            # Don't let logging break the actual request
            request_data = None
        
        # Get response data
        response_data = None
        try:
            if response.is_json:
                response_data = response.get_json()
            elif response.data:
                try:
                    response_data = json.loads(response.data.decode('utf-8'))
                except:
                    response_data = response.data.decode('utf-8')[:200]  # Truncate long responses
        except:
            pass
        
        # Create log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "method": request.method,
            "endpoint": request.path,
            "request_payload": request_data,
            "status_code": response.status_code,
            "response_body": response_data,
            "response_time_ms": round(response_time, 2),
            "source_ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent", "Unknown")
        }
        
        # Only log API endpoints (not static files or templates)
        if request.path.startswith("/api") or request.path in ["/", "/debug", "/api-docs"]:
            api_logs.append(log_entry)
        
        return response


# Add before_request handler to prevent JSON parsing for GET requests
@app.before_request
def prevent_json_parsing_for_get():
    """Explicitly prevent Flask from parsing JSON for GET/HEAD/OPTIONS requests"""
    if request.method in ['GET', 'HEAD', 'OPTIONS']:
        # Clear any cached JSON data
        if hasattr(request, '_cached_json'):
            request._cached_json = (None, None)
        # If Content-Type is JSON but there's no content, clear it
        if request.content_length == 0 or request.content_length is None:
            if request.headers.get('Content-Type', '').lower() == 'application/json':
                # This won't prevent Flask from trying to parse, but our monkey-patched
                # methods will handle it
                pass

# Initialize logging middleware
RequestLogger(app)

# Add error handler to catch JSON parsing errors gracefully
# This must be registered early to catch errors
@app.errorhandler(BadRequest)
def handle_bad_request(e):
    """Handle BadRequest errors (like JSON parsing errors) gracefully"""
    error_msg = str(e)
    
    # Check if this is a JSON parsing error for a GET request
    is_json_error = 'JSON' in error_msg or 'decode' in error_msg.lower() or 'Expecting value' in error_msg
    
    # If it's a GET request to an API endpoint and the error is about JSON parsing
    if request.method == 'GET' and request.path.startswith('/api') and is_json_error:
        # For GET requests, JSON parsing errors are not fatal
        # Return the endpoint response directly based on the path
        try:
            if request.path == '/api/status':
                with state_lock:
                    response_data = {
                        "color": traffic_light_state["color"],
                        "timestamp": traffic_light_state["timestamp"]
                    }
                # Create response and return it
                resp = jsonify(response_data)
                resp.status_code = 200
                return resp
            elif request.path == '/api/history':
                with state_lock:
                    history_list = list(history)
                resp = jsonify({"history": history_list})
                resp.status_code = 200
                return resp
            elif request.path == '/api/logs':
                logs_list = list(api_logs)
                resp = jsonify({"logs": logs_list, "count": len(logs_list)})
                resp.status_code = 200
                return resp
            elif request.path == '/api/logs/export':
                logs_list = list(api_logs)
                resp = jsonify({"logs": logs_list, "count": len(logs_list)})
                resp.status_code = 200
                return resp
        except Exception as handler_error:
            # If we can't get the data, return a generic error
            return jsonify({
                "error": "Internal Server Error",
                "message": f"Could not process GET request: {str(handler_error)}"
            }), 500
    
    # For other BadRequest errors, return proper error response
    if request.path.startswith('/api'):
        return jsonify({"error": "Bad Request", "message": error_msg}), 400
    # Re-raise for non-API endpoints
    raise e


@app.route("/")
def index():
    """Main page with traffic light display"""
    return render_template("index.html")


@app.route("/debug")
def debug_dashboard():
    """Debug dashboard with real-time API logs"""
    return render_template("debug.html")


@app.route("/api/status", methods=["GET"])
def get_status():
    """
    Get Current Traffic Light Status
    ---
    tags:
      - Traffic Light Control
    summary: Retrieve the current state of the traffic light
    description: |
      Returns the current color of the traffic light and when it was last updated.
      This is a read-only endpoint that does not modify the light state.
      
      **Use Cases:**
      - Check current light status before making decisions
      - Monitor light state in real-time
      - Display current status on dashboards
      
      **Example Response:**
      ```json
      {
        "color": "RED",
        "timestamp": "2024-01-15T10:30:00.123456"
      }
      ```
    produces:
      - application/json
    responses:
      200:
        description: Successfully retrieved current traffic light status
        schema:
          type: object
          properties:
            color:
              type: string
              enum: [RED, YELLOW, GREEN]
              description: Current color of the traffic light
              example: "RED"
            timestamp:
              type: string
              format: date-time
              description: ISO 8601 timestamp of when the light was last changed
              example: "2024-01-15T10:30:00.123456"
    """
    try:
        with state_lock:
            response_data = {
                "color": traffic_light_state["color"],
                "timestamp": traffic_light_state["timestamp"]
            }
        
        response = jsonify(response_data)
        response.headers['Content-Type'] = 'application/json'
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response, 200
    except Exception as e:
        # Ensure we always return valid JSON even on error
        error_response = jsonify({
            "error": "Failed to retrieve status",
            "message": str(e),
            "color": None,
            "timestamp": None
        })
        error_response.headers['Content-Type'] = 'application/json'
        return error_response, 500


@app.route("/api/set-light", methods=["POST"])
def set_light():
    """
    Set Traffic Light to Specific Color
    ---
    tags:
      - Traffic Light Control
    summary: Change the traffic light to a specific color
    description: |
      Sets the traffic light to the specified color (RED, YELLOW, or GREEN).
      The color parameter is case-insensitive and will be converted to uppercase.
      This action is logged in the traffic light history.
      
      **Use Cases:**
      - Manually control traffic light state
      - Set light based on external conditions
      - Integrate with automation systems
      
      **Valid Colors:**
      - `RED` - Stop signal
      - `YELLOW` - Caution/warning signal
      - `GREEN` - Go signal
      
      **Example Request:**
      ```json
      {
        "color": "green"
      }
      ```
      
      **Example Response:**
      ```json
      {
        "color": "GREEN",
        "timestamp": "2024-01-15T10:30:00.123456",
        "message": "Light set to GREEN"
      }
      ```
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        description: Request body containing the desired color
        schema:
          type: object
          required:
            - color
          properties:
            color:
              type: string
              enum: [red, yellow, green, RED, YELLOW, GREEN]
              description: "Desired traffic light color (case-insensitive). Valid values: red, yellow, green"
              example: "green"
    responses:
      200:
        description: Traffic light successfully changed to the specified color
        schema:
          type: object
          properties:
            color:
              type: string
              description: The color the light was set to (always uppercase)
              example: "GREEN"
            timestamp:
              type: string
              format: date-time
              description: ISO 8601 timestamp of when the change occurred
              example: "2024-01-15T10:30:00.123456"
            message:
              type: string
              description: Confirmation message
              example: "Light set to GREEN"
      400:
        description: Invalid color provided or missing required parameter
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Invalid color"
            valid_colors:
              type: array
              items:
                type: string
              example: ["RED", "YELLOW", "GREEN"]
            received:
              type: string
              example: "BLUE"
    """
    # Use silent=True to handle empty or invalid JSON bodies gracefully
    # This prevents BadRequest errors when the body is empty or malformed
    data = request.get_json(silent=True) or {}
    
    # Debug: Log what we received
    # Check if we got data from JSON body, form data, or query params
    if not data:
        # Try to get from form data as fallback
        if request.form:
            data = dict(request.form)
        # Try query params as last resort
        elif request.args:
            data = dict(request.args)
    
    color = data.get("color", "").strip().upper() if data.get("color") else ""
    
    valid_colors = ["RED", "YELLOW", "GREEN"]
    if not color or color not in valid_colors:
        # Provide more helpful error message
        received_value = data.get("color", "") if data else ""
        return jsonify({
            "error": "Invalid color or missing color parameter",
            "valid_colors": valid_colors,
            "received": received_value,
            "hint": "Make sure to send JSON body with 'color' field: {\"color\": \"green\"}"
        }), 400
    
    with state_lock:
        prev_color = traffic_light_state["color"]
        traffic_light_state["color"] = color
        traffic_light_state["timestamp"] = datetime.now().isoformat()
        
        # Add to history
        traffic_light_state["history"].append({
            "from": prev_color,
            "to": color,
            "timestamp": traffic_light_state["timestamp"]
        })
    
    return jsonify({
        "color": color,
        "timestamp": traffic_light_state["timestamp"],
        "message": f"Light set to {color}"
    }), 200


@app.route("/api/history", methods=["GET"])
def get_history():
    """
    Get Traffic Light State Change History
    ---
    tags:
      - Traffic Light Control
    summary: Retrieve the history of traffic light state changes
    description: |
      Returns the last 10 state changes of the traffic light, showing the transition
      from one color to another along with timestamps. The history is maintained
      in chronological order (oldest first).
      
      **Use Cases:**
      - Audit trail of light changes
      - Debugging state transitions
      - Analyzing traffic light patterns
      - Displaying change history in UI
      
      **History Limit:**
      - Maximum of 10 most recent state changes are stored
      - Older changes are automatically removed when limit is reached
      
      **Example Response:**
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
    produces:
      - application/json
    responses:
      200:
        description: Successfully retrieved traffic light history
        schema:
          type: object
          properties:
            history:
              type: array
              description: Array of state change records (up to 10 most recent)
              items:
                type: object
                properties:
                  from:
                    type: string
                    description: Previous color before the change
                    enum: [RED, YELLOW, GREEN]
                    example: "RED"
                  to:
                    type: string
                    description: New color after the change
                    enum: [RED, YELLOW, GREEN]
                    example: "YELLOW"
                  timestamp:
                    type: string
                    format: date-time
                    description: ISO 8601 timestamp of when the change occurred
                    example: "2024-01-15T10:29:00.123456"
            count:
              type: integer
              description: Number of history records returned
              example: 2
    """
    with state_lock:
        history_list = list(traffic_light_state["history"])
    
    return jsonify({
        "history": history_list,
        "count": len(history_list)
    }), 200


@app.route("/api/cycle", methods=["POST"])
def cycle_light():
    """
    Automatically Cycle Through Traffic Light Colors
    ---
    tags:
      - Traffic Light Control
    summary: Start an automatic cycle through all traffic light colors
    description: |
      Initiates an automatic sequence that cycles the traffic light through
      RED → YELLOW → GREEN in order. The cycle runs in a background thread
      and does not block the API response.
      
      **Cycle Sequence:**
      1. RED (stop)
      2. YELLOW (caution)
      3. GREEN (go)
      
      **Use Cases:**
      - Demo/testing the traffic light system
      - Simulating normal traffic light operation
      - Automated testing scenarios
      
      **Important Notes:**
      - The cycle runs asynchronously in the background
      - Multiple cycle requests will create multiple concurrent cycles
      - Each color change is logged in the history
      - The delay parameter controls seconds between each color change
      
      **Example Request:**
      ```json
      {
        "delay": 2
      }
      ```
      
      This will change colors every 2 seconds: RED (wait 2s) → YELLOW (wait 2s) → GREEN
      
      **Example Response:**
      ```json
      {
        "message": "Cycle initiated",
        "cycle": ["RED", "YELLOW", "GREEN"],
        "delay_seconds": 2
      }
      ```
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: false
        description: Optional configuration for the cycle
        schema:
          type: object
          properties:
            delay:
              type: integer
              description: "Number of seconds to wait between each color change. Default is 1 second if not specified."
              minimum: 1
              maximum: 60
              default: 1
              example: 2
    responses:
      200:
        description: Cycle successfully initiated
        schema:
          type: object
          properties:
            message:
              type: string
              description: Confirmation that the cycle has started
              example: "Cycle initiated"
            cycle:
              type: array
              description: The sequence of colors that will be cycled through
              items:
                type: string
                enum: [RED, YELLOW, GREEN]
              example: ["RED", "YELLOW", "GREEN"]
            delay_seconds:
              type: integer
              description: The delay in seconds between each color change
              example: 2
    """
    # Use silent=True to handle empty or invalid JSON bodies gracefully
    data = request.get_json(silent=True) or {}
    delay = data.get("delay", 1)
    
    cycle_order = ["RED", "YELLOW", "GREEN"]
    
    def cycle_thread():
        """Thread function to cycle through colors"""
        for color in cycle_order:
            time.sleep(delay)
            with state_lock:
                prev_color = traffic_light_state["color"]
                traffic_light_state["color"] = color
                traffic_light_state["timestamp"] = datetime.now().isoformat()
                traffic_light_state["history"].append({
                    "from": prev_color,
                    "to": color,
                    "timestamp": traffic_light_state["timestamp"]
                })
    
    # Start cycling in background thread
    thread = threading.Thread(target=cycle_thread, daemon=True)
    thread.start()
    
    return jsonify({
        "message": "Cycle initiated",
        "cycle": cycle_order,
        "delay_seconds": delay
    }), 200


@app.route("/api/logs", methods=["GET"])
def get_logs():
    """
    Get API Call Logs
    ---
    tags:
      - Debug & Monitoring
    summary: Retrieve detailed logs of all API calls
    description: |
      Returns a detailed log of all API requests made to the server, including
      request details, response data, timing information, and source IP addresses.
      This is useful for debugging, monitoring, and auditing API usage.
      
      **Log Information Includes:**
      - Timestamp of each request
      - HTTP method (GET, POST, etc.)
      - Endpoint path
      - Request payload/body
      - Response status code
      - Response body
      - Response time in milliseconds
      - Source IP address
      - User agent
      
      **Filtering:**
      You can filter logs by endpoint, HTTP method, or status code using query parameters.
      Multiple filters can be combined.
      
      **Storage:**
      - Maximum of 100 log entries are stored in memory
      - Older logs are automatically removed when limit is reached
      - Logs are stored in reverse chronological order (newest first)
      
      **Use Cases:**
      - Debug API integration issues
      - Monitor API usage patterns
      - Audit API access
      - Performance analysis
      - Troubleshooting errors
      
      **Example Requests:**
      - Get last 50 logs: `GET /api/logs`
      - Get last 20 logs: `GET /api/logs?limit=20`
      - Filter by endpoint: `GET /api/logs?endpoint=/api/status`
      - Filter by method: `GET /api/logs?method=POST`
      - Filter by status: `GET /api/logs?status_code=200`
      - Combine filters: `GET /api/logs?method=POST&status_code=200&limit=10`
      
      **Example Response:**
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
    produces:
      - application/json
    parameters:
      - in: query
        name: limit
        type: integer
        description: "Maximum number of log entries to return. Default is 50, maximum is 100."
        default: 50
        minimum: 1
        maximum: 100
        example: 50
      - in: query
        name: endpoint
        type: string
        description: "Filter logs by endpoint path (partial match). Example: '/api/status' will match '/api/status' and '/api/status?param=value'"
        example: "/api/status"
      - in: query
        name: method
        type: string
        description: "Filter logs by HTTP method. Valid values: GET, POST, PUT, DELETE, PATCH"
        enum: [GET, POST, PUT, DELETE, PATCH]
        example: "POST"
      - in: query
        name: status_code
        type: integer
        description: "Filter logs by HTTP status code. Common values: 200 (OK), 400 (Bad Request), 404 (Not Found), 500 (Server Error)"
        example: 200
    responses:
      200:
        description: Successfully retrieved API logs
        schema:
          type: object
          properties:
            logs:
              type: array
              description: Array of log entries (filtered and limited)
              items:
                type: object
                properties:
                  timestamp:
                    type: string
                    format: date-time
                    description: ISO 8601 timestamp of when the request was made
                    example: "2024-01-15T10:30:00.123456"
                  method:
                    type: string
                    description: HTTP method used
                    example: "POST"
                  endpoint:
                    type: string
                    description: API endpoint path
                    example: "/api/set-light"
                  request_payload:
                    type: object
                    description: Request body/payload (null if no body)
                    example: {"color": "GREEN"}
                  status_code:
                    type: integer
                    description: HTTP response status code
                    example: 200
                  response_body:
                    type: object
                    description: Response body content
                    example: {"color": "GREEN", "message": "Light set to GREEN"}
                  response_time_ms:
                    type: number
                    format: float
                    description: Response time in milliseconds
                    example: 12.34
                  source_ip:
                    type: string
                    description: IP address of the client
                    example: "127.0.0.1"
                  user_agent:
                    type: string
                    description: User agent string from the request
                    example: "Mozilla/5.0..."
            count:
              type: integer
              description: Number of log entries returned after filtering
              example: 25
            total_logs:
              type: integer
              description: Total number of logs stored (before filtering)
              example: 100
    """
    limit = min(int(request.args.get("limit", 50)), 100)
    endpoint_filter = request.args.get("endpoint")
    method_filter = request.args.get("method")
    status_filter = request.args.get("status_code", type=int)
    
    # Get logs (most recent first)
    logs_list = list(api_logs)[-limit:]
    logs_list.reverse()  # Most recent first
    
    # Apply filters
    filtered_logs = []
    for log in logs_list:
        if endpoint_filter and endpoint_filter not in log["endpoint"]:
            continue
        if method_filter and log["method"] != method_filter.upper():
            continue
        if status_filter and log["status_code"] != status_filter:
            continue
        filtered_logs.append(log)
    
    return jsonify({
        "logs": filtered_logs,
        "count": len(filtered_logs),
        "total_logs": len(api_logs)
    }), 200


@app.route("/api/logs/export", methods=["GET"])
def export_logs():
    """
    Export API Logs as JSON File
    ---
    tags:
      - Debug & Monitoring
    summary: Download all API logs as a JSON file
    description: |
      Exports all stored API logs as a downloadable JSON file. The file includes
      all log entries with complete request/response details, timestamps, and metadata.
      
      **Use Cases:**
      - Backup API logs for analysis
      - Share logs with support teams
      - Archive logs for compliance
      - Offline analysis of API usage
      
      **File Format:**
      - JSON format with pretty-printing (indented)
      - Includes all log entries in reverse chronological order (newest first)
      - Includes export timestamp
      
      **Example File Content:**
      ```json
      {
        "logs": [
          {
            "timestamp": "2024-01-15T10:30:00.123456",
            "method": "POST",
            "endpoint": "/api/set-light",
            "request_payload": {"color": "GREEN"},
            "status_code": 200,
            "response_body": {...},
            "response_time_ms": 12.34,
            "source_ip": "127.0.0.1"
          }
        ],
        "exported_at": "2024-01-15T10:35:00.123456"
      }
      ```
    produces:
      - application/json
    responses:
      200:
        description: JSON file containing all API logs
        schema:
          type: file
        headers:
          Content-Disposition:
            type: string
            description: Attachment header with filename
            example: "attachment; filename=api_logs.json"
    """
    logs_list = list(api_logs)
    logs_list.reverse()  # Most recent first
    
    response = Response(
        json.dumps({"logs": logs_list, "exported_at": datetime.now().isoformat()}, indent=2),
        mimetype="application/json"
    )
    response.headers["Content-Disposition"] = "attachment; filename=api_logs.json"
    return response


@app.route("/api/logs/clear", methods=["POST"])
def clear_logs():
    """
    Clear All API Logs
    ---
    tags:
      - Debug & Monitoring
    summary: Delete all stored API logs
    description: |
      Permanently removes all API logs from memory. This action cannot be undone.
      After clearing, the log count will be reset to 0.
      
      **Use Cases:**
      - Free up memory when logs become too large
      - Start fresh logging session
      - Remove sensitive data from logs
      - Reset for testing purposes
      
      **Important Notes:**
      - This action is irreversible
      - All log history will be lost
      - Consider exporting logs before clearing if you need to keep them
      
      **Example Response:**
      ```json
      {
        "message": "Logs cleared",
        "count": 0
      }
      ```
    produces:
      - application/json
    responses:
      200:
        description: All logs successfully cleared
        schema:
          type: object
          properties:
            message:
              type: string
              description: Confirmation message
              example: "Logs cleared"
            count:
              type: integer
              description: Number of logs remaining (always 0 after clear)
              example: 0
    """
    api_logs.clear()
    return jsonify({"message": "Logs cleared", "count": 0}), 200


if __name__ == "__main__":
    port = 5001  # Changed from 5000 to avoid AirPlay Receiver conflict
    print("=" * 60)
    print("Traffic Light Simulator API")
    print("=" * 60)
    print(f"Main page: http://localhost:{port}/")
    print(f"Debug dashboard: http://localhost:{port}/debug")
    print(f"API docs: http://localhost:{port}/api-docs")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=port)

