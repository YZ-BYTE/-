import requests
import json

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://maoyan.com/"
}

url = "https://m.maoyan.com/ajax/comingList"
print(f"Testing URL: {url}")

try:
    response = requests.get(url, headers=headers, timeout=15)
    print(f"Status: {response.status_code}")
    print(f"Content length: {len(response.text)}")
    
    data = response.json()
    print(f"Data type: {type(data)}")
    
    if isinstance(data, dict):
        print(f"Keys: {list(data.keys())}")
        if "movieList" in data:
            print(f"MovieList length: {len(data['movieList'])}")
            if len(data['movieList']) > 0:
                first_movie = data['movieList'][0]
                print(f"\nFirst movie keys: {list(first_movie.keys())}")
                print(f"Title: {first_movie.get('nm')}")
                print(f"ID: {first_movie.get('id')}")
        else:
            print("No movieList key found")
            print(f"Full response: {json.dumps(data, ensure_ascii=False)[:500]}")
    else:
        print(f"Response is not dict: {str(data)[:200]}")

except Exception as e:
    print(f"Error: {e}")
    if 'response' in locals():
        print(f"Response text (first 500): {response.text[:500]}")
