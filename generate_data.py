import pandas as pd
import os

# Ensure the data directory exists (optional, but good practice)
os.makedirs("data_samples", exist_ok=True)

# --- 1. Generate Audit Logs (Structured Data) ---
audit_logs = [
    {"timestamp": "2024-02-01 09:00:01", "user": "admin", "action": "login_success", "ip": "192.168.1.5", "resource": "dashboard"},
    {"timestamp": "2024-02-01 09:15:22", "user": "finance_lead", "action": "access_record", "ip": "192.168.1.12", "resource": "financial_db_2023"},
    {"timestamp": "2024-02-01 10:05:00", "user": "hr_intern", "action": "download_data", "ip": "192.168.1.55", "resource": "employee_salary_table"}, 
    {"timestamp": "2024-02-01 10:10:00", "user": "system_admin", "action": "config_change", "ip": "192.168.1.2", "resource": "firewall_rules"},
    {"timestamp": "2024-02-01 11:45:12", "user": "unknown_user", "action": "login_failed", "ip": "45.12.99.101", "resource": "vpn_gateway"},
    {"timestamp": "2024-02-01 11:45:15", "user": "unknown_user", "action": "login_failed", "ip": "45.12.99.101", "resource": "vpn_gateway"},
    {"timestamp": "2024-02-01 11:45:19", "user": "unknown_user", "action": "login_failed", "ip": "45.12.99.101", "resource": "vpn_gateway"},
    {"timestamp": "2024-02-01 14:20:00", "user": "dev_ops", "action": "access_production", "ip": "10.0.0.5", "resource": "prod_server_01"},
]

df = pd.DataFrame(audit_logs)
csv_path = "data_samples/audit_logs.csv"
df.to_csv(csv_path, index=False)
print(f"✅ Generated Log File: {csv_path}")


# --- 2. Generate Compliance Policy (Unstructured Data) ---
policy_text = """
GLOBAL IT SECURITY & COMPLIANCE POLICY (v2024.1)

SECTION 1: DATA ACCESS CONTROL
1.1 Financial Data: 
    - Access to financial databases is strictly restricted to the 'Finance Dept Leads'.
    - Any access by non-finance personnel must be flagged immediately.
    
1.2 HR Data Privacy:
    - Interns are permitted to VIEW employee records but are STRICTLY PROHIBITED from executing 'download' or 'export' actions on salary tables.
    - Violation of this rule constitutes a High Severity compliance breach.

SECTION 2: NETWORK SECURITY
2.1 Failed Login Monitoring:
    - More than 2 consecutive failed login attempts from the same IP address within 5 minutes must be flagged as a potential Brute Force attack.
    
2.2 Remote Access:
    - All external IP addresses (non 192.168.x.x or 10.0.x.x) must be verified via VPN logs.

SECTION 3: CONFIGURATION MANAGEMENT
3.1 Firewall Changes:
    - Any changes to firewall configuration must be performed by 'system_admin' and requires a specific change request ticket.
"""

txt_path = "data_samples/compliance_policy.txt"
with open(txt_path, "w") as f:
    f.write(policy_text)
print(f"✅ Generated Policy File: {txt_path}")

print("\n🎉 Dummy data is ready! You can now upload these files in the Streamlit App.")