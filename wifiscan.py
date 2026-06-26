import pywifi
from pywifi import const
import pandas as pd
import subprocess
import re
import statistics
import speedtest
import time
time.sleep(3)

wifi = pywifi.PyWiFi()
iface = wifi.interfaces()[0]

print("Scanning WiFi...")
iface.scan()
results = iface.scan_results()
networks = []

for net in results:
    try:
        channel = int((net.freq - 2407) / 5)
    except:
        channel = "Unknown"
    networks.append({
        "SSID": net.ssid,
        "RSSI": net.signal,
        "Channel": channel,
        "Security": net.akm
    })

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)
df = pd.DataFrame(networks)

print("\nNearby Networks")
print(df)
print("\nChannel Usage")

usage = df.groupby("Channel").size().sort_index()
print(usage)

best_channel = usage.idxmin()
print(f"\nRecommended Channel: {best_channel}")


def quality(rssi):
    if rssi >= -40:
        return "Excellent"
    elif rssi >= -55:
        return "Very Good"
    elif rssi >= -67:
        return "Good"
    elif rssi >= -75:
        return "Fair"
    else:
        return "Poor"

df["Quality"] = df["RSSI"].apply(quality)
print("\nSignal Quality")
print(df[["SSID","RSSI","Quality"]])


router = input("\nRouter IP: ")
print("Pinging router...")
command = ["ping", router, "-n", "10"]
result = subprocess.run(command,
                        capture_output=True,
                        text=True)
text = result.stdout
times = re.findall(r'time[=<](\d+)', text)
times = [int(x) for x in times]

if len(times):
    print("\nPing Results")
    print("Average:", statistics.mean(times),"ms")
    print("Min:", min(times),"ms")
    print("Max:", max(times),"ms")
    print("Jitter:", statistics.pstdev(times),"ms")
else:
    print("Ping failed.")

print("\nRunning speed test...")
st = speedtest.Speedtest()
download = st.download()/1e6
upload = st.upload()/1e6
ping = st.results.ping

print(f"Download : {download:.2f} Mbps")
print(f"Upload   : {upload:.2f} Mbps")
print(f"Ping     : {ping:.2f} ms")