import urllib.request

url = 'https://tnelections2026.in/data/constituency_history.js'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as r:
    raw = r.read()

# write raw bytes to file
with open('constituency_history_raw.js', 'wb') as f:
    f.write(raw)

print(f"Downloaded {len(raw)} bytes")
print("First 200 chars:", raw[:200])
