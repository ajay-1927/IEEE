"""
Honey-Things: Smart Camera Honeypot Server
IEEE National Expo Project - Phase 2

This module implements a socket-based honeypot that mimics a vulnerable
IP CCTV Camera (SMART-CAM-X200) to attract and log brute force attacks.

The honeypot listens on port 9999 and simulates a slow, embedded IoT device
with authentication prompts. All connection attempts are logged for analysis.
"""

import socket
import threading
import time
from datetime import datetime
import sys
import os

# Import logger and configuration
from logger import log_attack
from config.settings import (
    HONEYPOT_PORT,
    HONEYPOT_HOST,
    DEVICE_BANNER
)

# ANSI color codes for terminal output (demo visual factor)
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'


class SmartCameraHoneypot:
    """
    A honeypot server that simulates a vulnerable IP CCTV Camera.
    
    This class implements a multi-threaded socket server that:
    - Listens on port 9999 for incoming connections
    - Presents a fake authentication interface
    - Logs all connection attempts and credentials
    - Simulates realistic IoT device behavior (slow responses)
    """
    
    def __init__(self, host=HONEYPOT_HOST, port=HONEYPOT_PORT):
        """
        Initialize the honeypot server.
        
        Args:
            host (str): IP address to bind to (default: 0.0.0.0 for all interfaces)
            port (int): Port number to listen on (default: 9999)
        """
        self.host = host
        self.port = port
        self.socket = None
        self.is_running = False
        self.connection_count = 0
        
        # Thread lock for connection counter
        self.lock = threading.Lock()
        
        print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.MAGENTA}HONEY-THINGS: INTELLIGENT VIRTUAL HONEYPOT{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    def start(self):
        """
        Start the honeypot server and begin listening for connections.
        This method blocks and runs until interrupted.
        """
        try:
            # Create TCP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Allow socket reuse (important for quick restarts during testing)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind to the specified host and port
            self.socket.bind((self.host, self.port))
            
            # Listen for incoming connections (backlog of 5)
            self.socket.listen(5)
            
            self.is_running = True
            
            print(f"{Colors.GREEN}[✓] Honeypot initialized successfully{Colors.RESET}")
            print(f"{Colors.BLUE}[INFO] Device Type: SMART-CAM-X200 IP Camera{Colors.RESET}")
            print(f"{Colors.BLUE}[INFO] Listening on: {self.host}:{self.port}{Colors.RESET}")
            print(f"{Colors.YELLOW}[INFO] Waiting for attackers...{Colors.RESET}\n")
            print(f"{Colors.CYAN}{'-'*70}{Colors.RESET}\n")
            
            # Main server loop
            while self.is_running:
                try:
                    # Accept incoming connection
                    client_socket, client_address = self.socket.accept()
                    
                    # Increment connection counter (thread-safe)
                    with self.lock:
                        self.connection_count += 1
                        conn_id = self.connection_count
                    
                    # Handle client in a separate thread (non-blocking)
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address, conn_id),
                        daemon=True
                    )
                    client_thread.start()
                    
                except OSError:
                    # Socket closed, exit gracefully
                    if not self.is_running:
                        break
                    
        except Exception as e:
            print(f"\n{Colors.RED}[ERROR] Failed to start honeypot: {e}{Colors.RESET}")
            sys.exit(1)
    
    def handle_client(self, client_socket, client_address, conn_id):
        """
        Handle a single client connection (executed in separate thread).
        
        This method simulates the behavior of a vulnerable IP camera by:
        1. Sending a fake device banner
        2. Prompting for username and password
        3. Introducing delays to simulate slow embedded hardware
        4. Logging the attempt
        5. Rejecting the connection
        
        Args:
            client_socket: The client socket object
            client_address: Tuple of (IP, port) for the client
            conn_id: Unique connection ID for tracking
        """
        ip_address = client_address[0]
        source_port = client_address[1]
        
        # Alert: New connection detected
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{Colors.RED}{Colors.BOLD}[!] ALERT #{conn_id}{Colors.RESET} "
              f"{Colors.YELLOW}[{timestamp}]{Colors.RESET} "
              f"Connection from {Colors.CYAN}{ip_address}:{source_port}{Colors.RESET}")
        
        username = "UNKNOWN"
        password = "UNKNOWN"
        
        try:
            # Step 1: Send the fake banner (simulating SMART-CAM-X200)
            banner = b"\n*** SMART-CAM-X200 SECURITY SYSTEM ***\n"
            banner += b"Firmware v2.3.1 - RTSP Streaming Enabled\n"
            banner += b"Authorization Required.\n\n"
            client_socket.send(banner)
            
            # Simulate slow device response (realistic IoT behavior)
            time.sleep(0.5)
            
            # Step 2: Prompt for username
            client_socket.send(b"Username: ")
            username_data = client_socket.recv(1024)
            username = username_data.decode('utf-8', errors='ignore').strip()
            
            # Simulate processing delay
            time.sleep(0.3)
            
            # Step 3: Prompt for password
            client_socket.send(b"Password: ")
            password_data = client_socket.recv(1024)
            password = password_data.decode('utf-8', errors='ignore').strip()
            
            # Step 4: THE TRAP - Simulate authentication check (slow processor)
            client_socket.send(b"\nAuthenticating")
            for _ in range(3):
                time.sleep(0.3)
                client_socket.send(b".")
            client_socket.send(b"\n")
            
            # The critical 1-second delay (keeps attacker online longer)
            time.sleep(1)
            
            # Step 5: Log the attack attempt
            command = f"LOGIN_ATTEMPT [User: {username}]"
            log_attack(
                ip=ip_address,
                port=self.port,
                command=command,
                password=password
            )
            
            # Console feedback for demo
            print(f"{Colors.MAGENTA}    ↳ Username: {Colors.WHITE}{username}{Colors.RESET}")
            print(f"{Colors.MAGENTA}    ↳ Password: {Colors.WHITE}{password}{Colors.RESET}")
            print(f"{Colors.GREEN}    ↳ Status: LOGGED ✓{Colors.RESET}\n")
            
            # Step 6: Send rejection message
            rejection = b"\n[!] ACCESS DENIED. EVENT LOGGED.\n"
            rejection += b"Security team has been notified.\n"
            rejection += b"Your IP has been recorded.\n\n"
            client_socket.send(rejection)
            
        except socket.error as e:
            # Client disconnected abruptly
            print(f"{Colors.YELLOW}    ↳ Connection dropped (client disconnected){Colors.RESET}\n")
            
            # Still log the partial attempt
            command = f"CONNECTION_ABORTED [User: {username}]"
            log_attack(
                ip=ip_address,
                port=self.port,
                command=command,
                password=password
            )
            
        except Exception as e:
            print(f"{Colors.RED}    ↳ Error handling client: {e}{Colors.RESET}\n")
            
        finally:
            # Always close the client socket
            try:
                client_socket.close()
            except:
                pass
    
    def stop(self):
        """
        Stop the honeypot server gracefully.
        """
        print(f"\n{Colors.CYAN}{'-'*70}{Colors.RESET}")
        print(f"\n{Colors.YELLOW}[INFO] Shutting down honeypot...{Colors.RESET}")
        
        self.is_running = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print(f"{Colors.GREEN}[✓] Honeypot stopped successfully{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] Total connections handled: {self.connection_count}{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] All attacks logged to: data/attack_log.csv{Colors.RESET}\n")
        print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")


def main():
    """
    Main entry point for the honeypot server.
    Handles initialization and graceful shutdown.
    """
    honeypot = SmartCameraHoneypot()
    
    try:
        # Start the honeypot (blocking call)
        honeypot.start()
        
    except KeyboardInterrupt:
        # Graceful shutdown on Ctrl+C
        print(f"\n\n{Colors.YELLOW}[!] Keyboard interrupt received{Colors.RESET}")
        honeypot.stop()
        
    except Exception as e:
        print(f"\n{Colors.RED}[ERROR] Unexpected error: {e}{Colors.RESET}")
        honeypot.stop()
        sys.exit(1)


if __name__ == "__main__":
    """
    Run the honeypot when executed directly.
    
    Usage:
        python honeypot.py
    
    To stop:
        Press Ctrl+C
    """
    main()
