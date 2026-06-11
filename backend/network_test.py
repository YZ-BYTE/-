import requests

print("Test 1: Basic HTTP request to Baidu")
try:
    r = requests.get("https://www.baidu.com", timeout=10)
    print(f"  Status: {r.status_code}, Length: {len(r.text)}")
except Exception as e:
    print(f"  Error: {e}")

print("\nTest 2: Douban Top250 page")
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
try:
    r = requests.get("https://movie.douban.com/top250", headers=headers, timeout=20)
    print(f"  Status: {r.status_code}, Length: {len(r.text)}")
    if len(r.text) > 100:
        print("  Page content received (first 200 chars):")
        print(f"  {r.text[:200]}")
    else:
        print("  Content too short - might be blocked!")
except Exception as e:
    print(f"  Error: {e}")

print("\nTest 3: Maoyan now playing API")
try:
    r = requests.get("https://m.maoyan.com/ajax/movieOnInfoList", headers=headers, timeout=15)
    print(f"  Status: {r.status_code}, Length: {len(r.text)}")
    data = r.json()
    print(f"  Keys: {list(data.keys()) if isinstance(data, dict) else type(data)}")
except Exception as e:
    print(f"  Error: {e}")
