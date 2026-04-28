import time
import sys

try:
    from pyngrok import ngrok
except ImportError:
    print("Installing pyngrok...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyngrok"])
    from pyngrok import ngrok

print("Killing existing ngrok tunnels...")
ngrok.kill()

print("Starting ngrok tunnel on port 8000...")
tunnel = ngrok.connect(8000)
public_url = tunnel.public_url

print("\n" + "=" * 60)
print("SUCCESS!")
print("Here is your Webhook URL for Twilio:")
print(f"URL: {public_url}/sms/inbound")
print("=" * 60 + "\n")

print("IMPORTANT: Copy the URL above and paste it into the Twilio Console -> Phone Numbers -> Active Numbers -> Messaging -> 'A message comes in' Webhook.")
print("This tunnel will stay open in the background until the process is closed.")

# Keep the script running to keep the tunnel open
while True:
    time.sleep(1)
