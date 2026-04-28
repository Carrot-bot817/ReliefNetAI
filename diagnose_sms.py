"""Comprehensive Diagnosis for SMS issues."""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

BASE = "http://127.0.0.1:8000"
SID = os.getenv("TWILIO_ACCOUNT_SID")
TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
FROM_NUM = os.getenv("TWILIO_FROM_NUMBER")

print("=" * 60)
print("RELIEFNET SMS COMPREHENSIVE DIAGNOSIS")
print("=" * 60)

print("\n[1] Checking local server...")
try:
    r = requests.get(f"{BASE}/health", timeout=3)
    print("    Server: OK")
except Exception:
    print("    Server: NOT RUNNING. Start with: python -m uvicorn backend.main:app")

print("\n[2] Checking Twilio configuration...")
if not SID or not TOKEN or not FROM_NUM:
    print("    ERROR: Missing Twilio credentials in .env")
    exit(1)
print(f"    Account SID: {SID[:8]}...")
print(f"    From Number: {FROM_NUM}")

print("\n[3] Authenticating with Twilio API directly...")
auth = (SID, TOKEN)
url_base = f"https://api.twilio.com/2010-04-01/Accounts/{SID}"

try:
    account_req = requests.get(f"{url_base}.json", auth=auth)
    if account_req.status_code == 200:
        acc_data = account_req.json()
        print(f"    Status: {acc_data['status']}")
        print(f"    Type: {acc_data['type']} (Trial or Full)")
    else:
        print(f"    FAILED: {account_req.status_code} - {account_req.text}")
        print("    Check your TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN.")
        exit(1)
        
    print("\n[4] Checking if From Number exists in your account...")
    nums_req = requests.get(f"{url_base}/IncomingPhoneNumbers.json", auth=auth)
    nums_data = nums_req.json()
    numbers = [n['phone_number'] for n in nums_data.get('incoming_phone_numbers', [])]
    if FROM_NUM in numbers:
        print(f"    OK: {FROM_NUM} belongs to this account.")
    else:
        print(f"    ERROR: {FROM_NUM} is NOT found in this account!")
        print(f"    Numbers found: {numbers}")
        print("    --> You may have deleted it or lost it. Buy a new one and update .env.")

    if acc_data['type'] == 'Trial':
        print("\n[5] Checking Verified Caller IDs (Destinations allowed for Trial)...")
        ver_req = requests.get(f"{url_base}/OutgoingCallerIds.json", auth=auth)
        ver_data = ver_req.json()
        verified = [n['phone_number'] for n in ver_data.get('outgoing_caller_ids', [])]
        print(f"    Verified Numbers: {verified}")
        if not verified:
             print("    WARNING: You have no verified numbers! You cannot send SMS.")
        else:
             print(f"    You can ONLY send SMS to these numbers: {', '.join(verified)}")

    print("\n[6] Recent Message Errors (last 10)...")
    msg_req = requests.get(f"{url_base}/Messages.json?PageSize=10", auth=auth)
    msg_data = msg_req.json()
    errors_found = False
    for msg in msg_data.get('messages', []):
        if msg['status'] in ('failed', 'undelivered'):
            errors_found = True
            print(f"    To: {msg['to']}, Status: {msg['status']}, Error Code: {msg['error_code']} - {msg['error_message']}")
    if not errors_found:
        print("    No recent failed messages in Twilio logs.")

except Exception as e:
    print(f"    API Error: {e}")

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)
