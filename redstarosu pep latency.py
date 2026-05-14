import requests
import time
from datetime import datetime
import concurrent.futures
from urllib.parse import urlparse

# 모니터링할 엔드포인트 목록
ENDPOINTS = [
    {"name": "cloudflare",  "url": "https://c1.redstar.moe/api/v1/onlineUsers"},
    {"name": "nginx",       "url": "https://ce.redstar.moe/api/v1/onlineUsers"},
    {"name": "direct",      "url": "http://aodd.xyz:5001/api/v1/onlineUsers"},
    {"name": "cloudflared", "url": "https://c.tunnels.cfd/api/v1/onlineUsers"}
]

CHECK_INTERVAL = 5 # 재요청 시간 (초)
TIMEOUT = 3        # 타임아웃 (초)

def check_endpoint(endpoint):
    url = endpoint["url"]
    name = endpoint["name"]
    # URL에서 'c1.redstar.moe' 같은 호스트명만 자동으로 추출
    host = urlparse(url).netloc 
    
    start_time = time.time()
    
    try:
        response = requests.get(url, timeout=TIMEOUT)
        elapsed_time = int((time.time() - start_time) * 1000)
        
        if response.status_code == 200:
            try:
                # JSON 응답인 경우
                data = response.json()
            except ValueError:
                # JSON이 아닌 경우 텍스트 일부만 가져옴
                data = response.text.replace('\n', ' ')[:50]
                
            # {name:<11} | {host:<15} 로 간격을 맞춰서 깔끔하게 출력
            return f"[{name:<11} | {host:<15}] 정상 동작 중 (200 OK) - 응답 시간 : {elapsed_time}ms | 응답 내용 : {data}"
        else:
            return f"[{name:<11} | {host:<15}] 비정상 응답 ({response.status_code}) - 응답 시간 : {elapsed_time}ms | 응답 내용 : {response.text[:30]}"
            
    except requests.exceptions.Timeout:
        elapsed_time = int((time.time() - start_time) * 1000)
        return f"[{name:<11} | {host:<15}] 타임아웃 발생 (Timeout) - 응답 시간 : {elapsed_time}ms"
    except requests.exceptions.RequestException as e:
        return f"[{name:<11} | {host:<15}] 연결 실패 (Error) - 상세: {str(e)[:50]}"

def monitor_server():
    print(f"모니터링 시작: 4개 엔드포인트 (주기 : {CHECK_INTERVAL}초, 타임아웃: {TIMEOUT}초)")
    print("-" * 120)
    
    while True:
        cycle_start_time = time.time()
        current_time = datetime.now().strftime("%H:%M:%S")
        
        # 4개의 요청을 동시에 보내고 결과를 기다림
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(ENDPOINTS)) as executor:
            # ENDPOINTS 순서대로 결과를 매핑하여 보장
            future_to_url = {executor.submit(check_endpoint, ep): ep for ep in ENDPOINTS}
            
            # 원래 리스트 순서대로 출력하기 위해 결과 정렬
            logs = []
            for ep in ENDPOINTS:
                for future, future_ep in future_to_url.items():
                    if future_ep == ep:
                        logs.append(future.result())
                        break
        
        # 한 타임의 로그를 묶어서 한 번에 출력
        for log in logs:
            print(f"[{current_time}] {log}")
        print("-" * 120) # 주기를 구분하기 위한 구분선 늘림
        
        # 실행에 소요된 시간을 계산하여 5초 주기에서 빼줌 (정확한 5초 간격 유지)
        elapsed_cycle = time.time() - cycle_start_time
        sleep_time = max(0, CHECK_INTERVAL - elapsed_cycle)
        time.sleep(sleep_time)

if __name__ == "__main__":
    try:
        monitor_server()
    except KeyboardInterrupt:
        print("\n[!] 모니터링을 종료합니다.")