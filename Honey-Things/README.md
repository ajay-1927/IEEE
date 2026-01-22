# Honey-Things: Intelligent IoT Honeypot 🛡️
### IEEE National Expo 2026 - Project Showcase

**Honey-Things** is a deceptive security system designed to protect IoT devices (like IP Cameras) by trapping hackers in a simulated environment.

## 🚀 Features
- **Phase 1: The Trap** - Simulates a vulnerable "Smart Camera" login screen.
- **Phase 2: The Tracker** - Captures attacker IPs, passwords, and commands.
- **Phase 3: The Intelligence** - Real-time dashboard showing attack analytics.

## 🛠️ Tech Stack
- **Python** (Core Logic)
- **Streamlit** (Live Dashboard)
- **Pandas** (Data Logging)
- **Socket Programming** (Network Simulation)

## ⚡ How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Start the Server: `python honeypot.py`
3. Launch Dashboard: `streamlit run dashboard.py`
4. Simulate Attacks: `python attacker.py`