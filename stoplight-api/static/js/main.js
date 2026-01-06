// Main page JavaScript for Traffic Light Simulator

let autoRefreshInterval = null;

// Initialize page
document.addEventListener('DOMContentLoaded', function() {
    refreshStatus();
    loadHistory();
    
    // Auto-refresh every 3 seconds
    autoRefreshInterval = setInterval(() => {
        refreshStatus();
        loadHistory();
    }, 3000);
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
        document.getElementById('current-color').textContent = data.color;
        document.getElementById('current-timestamp').textContent = new Date(data.timestamp).toLocaleString();
        
        // Update traffic light display
        updateTrafficLight(data.color);
    } catch (error) {
        console.error('Error fetching status:', error);
        document.getElementById('current-color').textContent = 'Error';
    }
}

// Update traffic light visual
function updateTrafficLight(color) {
    // Remove active class from all lights
    document.querySelectorAll('.light').forEach(light => {
        light.classList.remove('active');
    });
    
    // Add active class to current light
    const lightMap = {
        'RED': 'red-light',
        'YELLOW': 'yellow-light',
        'GREEN': 'green-light'
    };
    
    const lightId = lightMap[color];
    if (lightId) {
        document.getElementById(lightId).classList.add('active');
    }
}

// Set light to specific color
async function setLight(color) {
    try {
        const response = await fetch('/api/set-light', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'ngrok-skip-browser-warning': 'true'
            },
            body: JSON.stringify({ color: color })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            refreshStatus();
            loadHistory();
        } else {
            alert('Error: ' + (data.error || 'Failed to set light'));
        }
    } catch (error) {
        console.error('Error setting light:', error);
        alert('Error setting light. Please try again.');
    }
}

// Cycle through lights automatically
async function cycleLights() {
    try {
        const response = await fetch('/api/cycle', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'ngrok-skip-browser-warning': 'true'
            },
            body: JSON.stringify({ delay: 2 })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Cycle started! The light will cycle through RED → YELLOW → GREEN');
            // Refresh more frequently during cycle
            clearInterval(autoRefreshInterval);
            autoRefreshInterval = setInterval(refreshStatus, 1000);
            setTimeout(() => {
                clearInterval(autoRefreshInterval);
                autoRefreshInterval = setInterval(() => {
                    refreshStatus();
                    loadHistory();
                }, 3000);
            }, 10000);
        }
    } catch (error) {
        console.error('Error starting cycle:', error);
        alert('Error starting cycle. Please try again.');
    }
}

// Load history
async function loadHistory() {
    try {
        const response = await fetch('/api/history', {
            headers: {
                'ngrok-skip-browser-warning': 'true'
            }
        });
        const data = await response.json();
        
        const historyList = document.getElementById('history-list');
        
        if (data.history && data.history.length > 0) {
            historyList.innerHTML = data.history.map(item => {
                const date = new Date(item.timestamp).toLocaleString();
                return `<div class="history-item">
                    <strong>${item.from}</strong> → <strong>${item.to}</strong> at ${date}
                </div>`;
            }).join('');
        } else {
            historyList.innerHTML = '<div class="history-item">No history available</div>';
        }
    } catch (error) {
        console.error('Error loading history:', error);
        document.getElementById('history-list').innerHTML = '<div class="history-item">Error loading history</div>';
    }
}

