"""
Honey-Things: Intelligent Virtual Honeypot Logger Module
IEEE National Expo Project - Phase 1

This module handles all attack logging to CSV for analysis and visualization.
Designed for high-volume brute force attack simulation.
"""

import pandas as pd
import os
from pathlib import Path
from datetime import datetime
import threading

# Thread lock for concurrent write safety
_lock = threading.Lock()

# Define data directory and log file path
DATA_DIR = Path(__file__).parent / "data"
LOG_FILE = DATA_DIR / "attack_log.csv"

# CSV Column Headers
COLUMNS = ["timestamp", "ip_address", "port", "command", "password_attempted"]


def initialize_log():
    """
    Initialize the attack log CSV file if it doesn't exist.
    Creates the data directory and CSV with proper headers.
    """
    # Ensure data directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create CSV with headers if it doesn't exist
    if not LOG_FILE.exists():
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(LOG_FILE, index=False)
        print(f"[Logger] Initialized attack log at: {LOG_FILE}")


def log_attack(ip, port, command, timestamp=None, password=None):
    """
    Log a single attack attempt to the CSV file.
    
    Args:
        ip (str): IP address of the attacker
        port (int): Port number being attacked
        command (str): Command or request sent by attacker
        timestamp (str, optional): Timestamp of attack. Auto-generated if None.
        password (str, optional): Password attempted (for brute force attacks)
    
    Returns:
        bool: True if logged successfully, False otherwise
    """
    try:
        # Generate timestamp if not provided
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        # Prepare attack data
        attack_data = {
            "timestamp": timestamp,
            "ip_address": ip,
            "port": port,
            "command": command,
            "password_attempted": password if password else "N/A"
        }
        
        # Thread-safe write operation
        with _lock:
            # Initialize if file doesn't exist
            if not LOG_FILE.exists():
                initialize_log()
            
            # Append to CSV
            df = pd.DataFrame([attack_data])
            df.to_csv(LOG_FILE, mode='a', header=False, index=False)
        
        return True
    
    except Exception as e:
        print(f"[Logger Error] Failed to log attack: {e}")
        return False


def get_attack_count():
    """
    Get total number of logged attacks.
    
    Returns:
        int: Number of attack records in the log
    """
    try:
        if not LOG_FILE.exists():
            return 0
        df = pd.read_csv(LOG_FILE)
        return len(df)
    except Exception as e:
        print(f"[Logger Error] Failed to count attacks: {e}")
        return 0


def get_recent_attacks(n=10):
    """
    Retrieve the most recent N attack records.
    
    Args:
        n (int): Number of recent attacks to retrieve
    
    Returns:
        pd.DataFrame: DataFrame containing recent attacks
    """
    try:
        if not LOG_FILE.exists():
            return pd.DataFrame(columns=COLUMNS)
        
        df = pd.read_csv(LOG_FILE)
        return df.tail(n)
    
    except Exception as e:
        print(f"[Logger Error] Failed to retrieve attacks: {e}")
        return pd.DataFrame(columns=COLUMNS)


def clear_log():
    """
    Clear all attack records from the log.
    WARNING: This will permanently delete all logged data.
    
    Returns:
        bool: True if cleared successfully
    """
    try:
        if LOG_FILE.exists():
            LOG_FILE.unlink()
        initialize_log()
        print("[Logger] Attack log cleared successfully")
        return True
    except Exception as e:
        print(f"[Logger Error] Failed to clear log: {e}")
        return False


# Initialize log file on module import
initialize_log()


if __name__ == "__main__":
    """
    Test the logger module with sample data
    """
    print("=" * 60)
    print("HONEY-THINGS LOGGER MODULE TEST")
    print("=" * 60)
    
    # Test 1: Log a sample attack
    print("\n[Test 1] Logging sample attack...")
    success = log_attack(
        ip="192.168.1.100",
        port=9999,
        command="RTSP DESCRIBE",
        password="admin"
    )
    print(f"Result: {'SUCCESS' if success else 'FAILED'}")
    
    # Test 2: Log multiple attacks (simulating brute force)
    print("\n[Test 2] Simulating brute force attacks...")
    passwords = ["admin", "12345", "camera", "password", "root"]
    for pwd in passwords:
        log_attack(
            ip="203.45.67.89",
            port=9999,
            command="LOGIN_ATTEMPT",
            password=pwd
        )
    print(f"Logged {len(passwords)} brute force attempts")
    
    # Test 3: Get attack count
    print("\n[Test 3] Retrieving attack statistics...")
    count = get_attack_count()
    print(f"Total attacks logged: {count}")
    
    # Test 4: Get recent attacks
    print("\n[Test 4] Recent attacks:")
    recent = get_recent_attacks(5)
    print(recent.to_string(index=False))
    
    print("\n" + "=" * 60)
    print(f"Log file location: {LOG_FILE}")
    print("=" * 60)
