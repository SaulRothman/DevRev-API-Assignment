// Debug dashboard JavaScript

let autoRefreshInterval = null;
let currentFilters = {};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    refreshStatus();
    refreshLogs();
    
    // Auto-refresh if enabled
    if (document.getElementById('auto-refresh').checked) {
        startAutoRefresh();
    }
});

// Refresh current status
async function refreshStatus() {
    try {
        const response = await fetch('/api/status', {
            headers: {
                'ngrok-skip-browser-warning': 'true'
            }
        });
        const data = await response.json();
        
        // Update status display
        document.getElementById('status-color').textContent = data.color;
        document.getElementById('status-time').textContent = new Date(data.timestamp).toLocaleString();
        
        // Update light display
        const lightDisplay = document.getElementById('status-light');
        lightDisplay.className = 'light-display active ' + data.color.toLowerCase();
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

// Refresh logs
async function refreshLogs() {
    try {
        // Build query string with filters
        const params = new URLSearchParams();
        if (currentFilters.endpoint) params.append('endpoint', currentFilters.endpoint);
        if (currentFilters.method) params.append('method', currentFilters.method);
        if (currentFilters.status) params.append('status_code', currentFilters.status);
        params.append('limit', 100);
        
        const response = await fetch(`/api/logs?${params.toString()}`, {
            headers: {
                'ngrok-skip-browser-warning': 'true'
            }
        });
        const data = await response.json();
        
        // Update log count
        document.getElementById('log-count').textContent = `${data.count} logs (${data.total_logs} total)`;
        
        // Render logs table
        renderLogsTable(data.logs);
    } catch (error) {
        console.error('Error fetching logs:', error);
        document.getElementById('logs-tbody').innerHTML = 
            '<tr><td colspan="8" class="loading">Error loading logs</td></tr>';
    }
}

// Render logs table
function renderLogsTable(logs) {
    const tbody = document.getElementById('logs-tbody');
    
    if (!logs || logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty">No logs available</td></tr>';
        return;
    }
    
    tbody.innerHTML = logs.map(log => {
        const timestamp = new Date(log.timestamp).toLocaleString();
        const statusClass = getStatusClass(log.status_code);
        const requestPayload = formatJSON(log.request_payload);
        const responseBody = formatJSON(log.response_body);
        
        return `
            <tr>
                <td>${timestamp}</td>
                <td><strong>${log.method}</strong></td>
                <td><code>${log.endpoint}</code></td>
                <td><div class="json-preview" title="${escapeHtml(JSON.stringify(log.request_payload, null, 2))}">${requestPayload}</div></td>
                <td><span class="status-badge ${statusClass}">${log.status_code}</span></td>
                <td><div class="json-preview" title="${escapeHtml(JSON.stringify(log.response_body, null, 2))}">${responseBody}</div></td>
                <td>${log.response_time_ms} ms</td>
                <td>${log.source_ip}</td>
            </tr>
        `;
    }).join('');
}

// Format JSON for display
function formatJSON(obj) {
    if (!obj) return '-';
    if (typeof obj === 'string') return obj.substring(0, 50);
    try {
        const jsonStr = JSON.stringify(obj);
        return jsonStr.length > 50 ? jsonStr.substring(0, 50) + '...' : jsonStr;
    } catch (e) {
        return String(obj).substring(0, 50);
    }
}

// Get status code CSS class
function getStatusClass(statusCode) {
    if (statusCode >= 200 && statusCode < 300) return 'status-2xx';
    if (statusCode >= 300 && statusCode < 400) return 'status-3xx';
    return 'status-4xx';
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Apply filters
function applyFilters() {
    currentFilters.endpoint = document.getElementById('filter-endpoint').value;
    currentFilters.method = document.getElementById('filter-method').value;
    currentFilters.status = document.getElementById('filter-status').value;
    refreshLogs();
}

// Clear filters
function clearFilters() {
    document.getElementById('filter-endpoint').value = '';
    document.getElementById('filter-method').value = '';
    document.getElementById('filter-status').value = '';
    currentFilters = {};
    refreshLogs();
}

// Clear logs
async function clearLogs() {
    if (!confirm('Are you sure you want to clear all logs?')) return;
    
    try {
        const response = await fetch('/api/logs/clear', {
            method: 'POST',
            headers: {
                'ngrok-skip-browser-warning': 'true'
            }
        });
        
        if (response.ok) {
            refreshLogs();
        }
    } catch (error) {
        console.error('Error clearing logs:', error);
        alert('Error clearing logs');
    }
}

// Export logs
function exportLogs() {
    window.location.href = '/api/logs/export';
}

// Toggle auto-refresh
function toggleAutoRefresh() {
    const enabled = document.getElementById('auto-refresh').checked;
    if (enabled) {
        startAutoRefresh();
    } else {
        stopAutoRefresh();
    }
}

// Start auto-refresh
function startAutoRefresh() {
    stopAutoRefresh(); // Clear any existing interval
    autoRefreshInterval = setInterval(() => {
        refreshStatus();
        refreshLogs();
    }, 3000);
}

// Stop auto-refresh
function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
    }
}

