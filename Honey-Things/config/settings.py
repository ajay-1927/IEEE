"""
Honey-Things: Configuration Settings
IEEE National Expo Project

Central configuration for the honeypot system.
"""

# ============================================================================
# HONEYPOT SETTINGS (Phase 2)
# ============================================================================

# Port configuration
HONEYPOT_PORT = 9999
HONEYPOT_HOST = "0.0.0.0"

# Device simulation
DEVICE_TYPE = "IP CCTV Camera"
DEVICE_BANNER = "RTSP Protocol v1.0 - Unauthorized\nIP Camera Login Required"

# ============================================================================
# ATTACK SIMULATION SETTINGS (Phase 3)
# ============================================================================

# Common passwords for brute force dictionary attack
COMMON_PASSWORDS = [
    "admin", "12345", "123456", "password", "camera", "default",
    "root", "admin123", "camera123", "12345678", "123456789",
    "qwerty", "1234", "111111", "1234567", "dragon", "master",
    "monkey", "letmein", "login", "princess", "solo", "abc123",
    "iloveyou", "welcome", "admin1", "password1", "user", "test",
    "guest", "camera_user", "superuser", "administrator", "pass",
    "passw0rd", "root123", "toor", "admin@123", "Admin123",
    "root@123", "camera@123", "viewer", "operator", "supervisor",
    "support", "service", "system", "security", "monitor", "cctv"
]

# Attack simulation parameters
ATTACK_RATE = 5  # Attacks per second (for aggressive demo)
SIMULATION_DURATION = 300  # seconds (5 minutes for demo)

# ============================================================================
# COUNTRY SIMULATION (Phase 3)
# ============================================================================

# Simulated attacker origins (country codes and names)
ATTACKER_COUNTRIES = {
    "CN": {"name": "China", "weight": 0.25},
    "RU": {"name": "Russia", "weight": 0.20},
    "US": {"name": "United States", "weight": 0.15},
    "BR": {"name": "Brazil", "weight": 0.10},
    "IN": {"name": "India", "weight": 0.08},
    "VN": {"name": "Vietnam", "weight": 0.07},
    "KR": {"name": "South Korea", "weight": 0.05},
    "DE": {"name": "Germany", "weight": 0.04},
    "FR": {"name": "France", "weight": 0.03},
    "GB": {"name": "United Kingdom", "weight": 0.03}
}

# IP ranges for simulation (representative ranges, not actual malicious IPs)
SIMULATED_IP_RANGES = {
    "CN": ["202.{}.{}.{}", "218.{}.{}.{}"],
    "RU": ["109.{}.{}.{}", "91.{}.{}.{}"],
    "US": ["192.{}.{}.{}", "172.{}.{}.{}"],
    "BR": ["177.{}.{}.{}", "189.{}.{}.{}"],
    "IN": ["103.{}.{}.{}", "117.{}.{}.{}"],
    "VN": ["113.{}.{}.{}", "116.{}.{}.{}"],
    "KR": ["121.{}.{}.{}", "175.{}.{}.{}"],
    "DE": ["87.{}.{}.{}", "92.{}.{}.{}"],
    "FR": ["90.{}.{}.{}", "88.{}.{}.{}"],
    "GB": ["81.{}.{}.{}", "86.{}.{}.{}"]
}

# ============================================================================
# DASHBOARD SETTINGS (Phase 3)
# ============================================================================

# Streamlit configuration
DASHBOARD_TITLE = "Honey-Things: Intelligent Virtual Honeypot"
DASHBOARD_SUBTITLE = "Real-Time IoT Security Threat Analysis"
REFRESH_INTERVAL = 2  # seconds

# Visualization settings
LIVE_FEED_ROWS = 15  # Number of rows in live attack feed
HEATMAP_TOP_N = 20  # Top N passwords for heatmap

# ============================================================================
# LOGGING SETTINGS
# ============================================================================

LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
