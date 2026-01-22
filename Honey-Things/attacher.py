"""
Honey-Things: Brute Force Attack Simulator
IEEE National Expo Project - Phase 3

This script simulates high-volume brute force attacks against the honeypot
for demonstration purposes. It generates realistic attack traffic with:
- Dictionary-based password attacks (50 common passwords)
- Simulated IPs from different countries
- Aggressive attack rate (5 attacks/second)
"""

import socket
import time
import random
import threading
from datetime import datetime
import sys

# Import configuration
from config.settings import (
    HONEYPOT_PORT,
    COMMON_PASSWORDS,
    ATTACK_RATE,
    SIMULATION_DURATION,
    ATTACKER_COUNTRIES,
    SIMULATED_IP_RANGES
)

# ANSI colors for output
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


class BruteForceAttacker:
    """
    Simulates aggressive brute force attacks against the honeypot.
    
    Features:
    - High-volume attack generation
    - Geographic IP simulation
    - Common username attempts
    - Dictionary-based password attacks
    """
    
    def __init__(self, target_host="127.0.0.1", target_port=HONEYPOT_PORT):
        """
        Initialize the attack simulator.
        
        Args:
            target_host (str): Honeypot IP address
            target_port (int): Honeypot port number
        """
        self.target_host = target_host
        self.target_port = target_port
        self.attack_count = 0
        self.successful_connections = 0
        self.failed_connections = 0
        self.is_running = False
        
        # Thread lock for statistics
        self.lock = threading.Lock()
        
        # Common usernames for camera systems
        self.usernames = [
            "admin", "root", "user", "camera", "guest",
            "administrator", "supervisor", "operator", "viewer",
            "default", "service", "support", "manager"
        ]
        
        # Build country list with weights
        self.countries = []
        for code, info in ATTACKER_COUNTRIES.items():
            weight = int(info["weight"] * 100)
            self.countries.extend([code] * weight)
    
    def generate_fake_ip(self):
        """
        Generate a fake IP address from a simulated country.
        
        Returns:
            tuple: (ip_address, country_code)
        """
        # Select country based on weights
        country_code = random.choice(self.countries)
        
        # Get IP range template for this country
        ip_templates = SIMULATED_IP_RANGES.get(country_code, ["192.{}.{}.{}"])
        template = random.choice(ip_templates)
        
        # Generate random IP
        ip = template.format(
            random.randint(1, 254),
            random.randint(1, 254),
            random.randint(1, 254)
        )
        
        return ip, country_code
    
    def attempt_login(self, username, password, fake_ip, country_code):
        """
        Attempt a single login attack against the honeypot.
        
        Args:
            username (str): Username to try
            password (str): Password to try
            fake_ip (str): Simulated attacker IP
            country_code (str): Country code for the IP
        """
        try:
            # Connect to honeypot
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.settimeout(5)
            client.connect((self.target_host, self.target_port))
            
            # Receive banner
            client.recv(1024)
            
            # Send username
            client.send(f"{username}\n".encode())
            time.sleep(0.1)
            client.recv(1024)
            
            # Send password
            client.send(f"{password}\n".encode())
            time.sleep(0.1)
            
            # Receive response
            client.recv(4096)
            client.close()
            
            # Update statistics
            with self.lock:
                self.successful_connections += 1
            
        except socket.timeout:
            with self.lock:
                self.failed_connections += 1
                
        except ConnectionRefusedError:
            print(f"\n{Colors.RED}[ERROR] Honeypot not responding. Is it running?{Colors.RESET}")
            print(f"{Colors.YELLOW}Start it with: python honeypot.py{Colors.RESET}\n")
            sys.exit(1)
            
        except Exception as e:
            with self.lock:
                self.failed_connections += 1
    
    def attack_worker(self):
        """
        Worker thread that continuously launches attacks.
        """
        while self.is_running:
            try:
                # Generate attack parameters
                username = random.choice(self.usernames)
                password = random.choice(COMMON_PASSWORDS)
                fake_ip, country_code = self.generate_fake_ip()
                
                # Attempt login
                self.attempt_login(username, password, fake_ip, country_code)
                
                # Update counter
                with self.lock:
                    self.attack_count += 1
                    count = self.attack_count
                
                # Display progress
                if count % 10 == 0:
                    country_name = ATTACKER_COUNTRIES[country_code]["name"]
                    print(f"{Colors.CYAN}[{count:04d}]{Colors.RESET} "
                          f"{Colors.YELLOW}{fake_ip}{Colors.RESET} "
                          f"({country_name}) → "
                          f"{Colors.MAGENTA}{username}{Colors.RESET}:"
                          f"{Colors.WHITE}{password}{Colors.RESET}")
                
                # Control attack rate
                time.sleep(1.0 / ATTACK_RATE)
                
            except Exception as e:
                print(f"{Colors.RED}[ERROR] Attack worker failed: {e}{Colors.RESET}")
                time.sleep(1)
    
    def start_simulation(self, duration=SIMULATION_DURATION, num_threads=3):
        """
        Start the brute force attack simulation.
        
        Args:
            duration (int): Duration in seconds (0 = infinite)
            num_threads (int): Number of concurrent attack threads
        """
        print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.RED}BRUTE FORCE ATTACK SIMULATOR{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
        
        print(f"{Colors.BLUE}[INFO] Target: {self.target_host}:{self.target_port}{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] Attack Rate: {ATTACK_RATE} attacks/second{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] Dictionary Size: {len(COMMON_PASSWORDS)} passwords{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] Concurrent Threads: {num_threads}{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] Duration: {duration}s {'(INFINITE MODE)' if duration == 0 else ''}{Colors.RESET}\n")
        
        print(f"{Colors.YELLOW}[*] Starting attack simulation...{Colors.RESET}\n")
        print(f"{Colors.CYAN}{'-'*70}{Colors.RESET}\n")
        
        # Start attack workers
        self.is_running = True
        threads = []
        
        for i in range(num_threads):
            thread = threading.Thread(target=self.attack_worker, daemon=True)
            thread.start()
            threads.append(thread)
        
        start_time = time.time()
        
        try:
            # Run for specified duration or until interrupted
            while self.is_running:
                if duration > 0 and (time.time() - start_time) >= duration:
                    break
                time.sleep(1)
                
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}[!] Simulation interrupted by user{Colors.RESET}")
        
        finally:
            # Stop all workers
            self.is_running = False
            time.sleep(1)
            
            # Display statistics
            self.display_statistics(time.time() - start_time)
    
    def display_statistics(self, elapsed_time):
        """
        Display attack simulation statistics.
        
        Args:
            elapsed_time (float): Total simulation time in seconds
        """
        print(f"\n{Colors.CYAN}{'-'*70}{Colors.RESET}\n")
        print(f"{Colors.BOLD}{Colors.GREEN}SIMULATION COMPLETE{Colors.RESET}\n")
        
        print(f"{Colors.BLUE}Total Attacks Launched:{Colors.RESET} {self.attack_count}")
        print(f"{Colors.GREEN}Successful Connections:{Colors.RESET} {self.successful_connections}")
        print(f"{Colors.RED}Failed Connections:{Colors.RESET} {self.failed_connections}")
        print(f"{Colors.YELLOW}Duration:{Colors.RESET} {elapsed_time:.2f} seconds")
        
        if elapsed_time > 0:
            rate = self.attack_count / elapsed_time
            print(f"{Colors.MAGENTA}Average Rate:{Colors.RESET} {rate:.2f} attacks/second")
        
        print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}\n")
        print(f"{Colors.BLUE}[INFO] All attacks logged to: data/attack_log.csv{Colors.RESET}")
        print(f"{Colors.BLUE}[INFO] View dashboard with: streamlit run dashboard.py{Colors.RESET}\n")


def main():
    """
    Main entry point for the attack simulator.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Brute Force Attack Simulator for Honey-Things Honeypot"
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Honeypot IP address (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=HONEYPOT_PORT,
        help=f"Honeypot port (default: {HONEYPOT_PORT})"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=60,
        help="Attack duration in seconds (0 = infinite, default: 60)"
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=3,
        help="Number of concurrent attack threads (default: 3)"
    )
    parser.add_argument(
        "--rate",
        type=int,
        default=ATTACK_RATE,
        help=f"Attacks per second (default: {ATTACK_RATE})"
    )
    
    args = parser.parse_args()
    
    # Override attack rate if specified
    if args.rate != ATTACK_RATE:
        import config.settings as settings
        settings.ATTACK_RATE = args.rate
    
    # Create and start attacker
    attacker = BruteForceAttacker(args.host, args.port)
    attacker.start_simulation(args.duration, args.threads)


if __name__ == "__main__":
    main()
