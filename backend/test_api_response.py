import requests

url = 'http://localhost:8001/api/movies'
try:
    response = requests.get(url)
    print(f'状态码: {response.status_code}')
    print(f'响应头: {response.headers}')
    print(f'响应数据: {response.json()}')
except Exception as e:
    print(f'错误: {e}')
