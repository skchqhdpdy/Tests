import os, requests, base64, time
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def decode_hex_to_text(hex_string):
    """라우터의 16진수 문자열을 읽을 수 있는 일반 텍스트(UTF-16 BE)로 해독합니다."""
    try: return bytes.fromhex(hex_string).decode('utf-16-be') # 16진수 문자열을 바이트로 변환 후 utf-16-be로 디코딩
    except Exception as e: return f"[해독 실패: {hex_string}]\n{e}"

def get_sms_messages(router_ip, session):
    """라우터에서 문자 메시지 목록을 가져옵니다."""
    # Fiddler 캡처에서 확인한 GET 엔드포인트
    url = f"http://{router_ip}/reqproc/proc_get"

    # URL 파라미터 (mem_store=1 로 라우터 메모리 조회)
    params = {
        "isTest": "false",
        "cmd": "sms_data_total",
        "page": "0",
        "data_per_page": "5", # 최신 5개만 가져오기
        "mem_store": "1", 
        "tags": "1",          # 1: 전체, 혹은 받은편지함 (라우터 UI 기준)
        "order_by": "order by id desc",
        "_": int(time.time() * 1000) # 밀리초 타임스탬프 (캐시 방지용)
    }

    try:
        response = session.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        messages = data.get("messages", [])

        if not messages: return print("텅~ 비어있습니다. (수신된 메시지 없음)")

        print(f"\n총 {len(messages)}개의 최신 메시지를 불러왔습니다:\n" + "-"*40)

        for msg in messages:
            msg_id = msg.get("id")
            number = msg.get("number")
            raw_content = msg.get("content", "")
            date_str = msg.get("date", "날짜 없음")

            # 16진수 내용을 사람이 읽을 수 있게 해독!
            decoded_text = decode_hex_to_text(raw_content)

            print(f"[ID: {msg_id}] 📅 {date_str} | 📱 {number}")
            print(f"💬 내용: {decoded_text}")
            print("-" * 40)
    except Exception as e:  print(f"메시지 조회 중 오류 발생: {e}")

# ---------------------------
# 실행 및 로그인 세션 연동
# ---------------------------
if __name__ == "__main__":
    # .env 파일에서 정보 불러오기
    ROUTER_IP = os.getenv("ROUTER_IP")
    ROUTER_PW = os.getenv("ROUTER_PW")

    # 1. 이전 발송 스크립트처럼 세션 먼저 획득
    session = requests.Session()
    encoded_pw = base64.b64encode(ROUTER_PW.encode('utf-8')).decode('utf-8')
    login_res = session.post(f"http://{ROUTER_IP}/reqproc/proc_post", data={"isTest":"false", "goformId":"LOGIN", "password":encoded_pw})

    if login_res.status_code == 200 and login_res.json().get("result") == "0":
        print("✅ 라우터 로그인 성공! 메시지를 읽어옵니다.")
        # 2. 메시지 가져오기 함수 실행
        get_sms_messages(ROUTER_IP, session)
    else: print("❌ 라우터 로그인 실패")