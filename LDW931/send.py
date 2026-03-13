import os, requests, base64, random, string
from datetime import datetime
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def send_sms_ldw931(router_ip, password, target_number, message_text):
    url = f"http://{router_ip}/reqproc/proc_post"

    # Session 객체를 생성하면 로그인 후 발급받는 ASESSIONID 쿠키를 자동으로 유지해 줍니다.
    session = requests.Session()

    # ---------------------------
    # 1. 로그인 및 세션 획득 단계
    # ---------------------------
    # 평문 비밀번호를 Base64로 인코딩
    encoded_pw = base64.b64encode(password.encode('utf-8')).decode('utf-8')

    login_payload = {
        "isTest": "false",
        "goformId": "LOGIN",
        "password": encoded_pw
    }

    print("1. 라우터 세션 획득을 시도합니다...")
    login_res = session.post(url, data=login_payload)

    if login_res.status_code != 200 or login_res.json().get("result") != "0":
        print("❌ 로그인 실패. 비밀번호를 확인하세요.")
        return False
        
    print("✅ 세션 획득 완료 (ASESSIONID 발급됨)")

    # ---------------------------
    # 2. SMS 문자 발송 단계
    # ---------------------------
    # 한글/영문 메시지를 UTF-16 Big Endian Hex로 변환
    hex_message = message_text.encode('utf-16-be').hex().upper()

    # 현재 시간을 라우터 규격(년;월;일;시;분;초;+9)에 맞게 생성
    now = datetime.now()
    sms_time = now.strftime("%y;%m;%d;%H;%M;%S;+9")

    sms_payload = {
        "isTest": "false",
        "goformId": "SEND_SMS",
        "notCallback": "true",
        "Number": target_number,
        "sms_time": sms_time,
        "MessageBody": hex_message,
        "ID": "-1",
        "encode_type": "UNICODE"
    }

    print(f"2. [{target_number}] 번호로 전송을 시도합니다...")
    sms_res = session.post(url, data=sms_payload)

    if sms_res.status_code == 200 and sms_res.json().get("result") == "success":
        print(f"✅ 문자 발송 성공: {message_text}")
        return True
    else:
        print(f"❌ 문자 발송 실패. 라우터 응답: {sms_res.text}")
        return False

# ---------------------------
# 실행 테스트
# ---------------------------
if __name__ == "__main__":
    # .env 파일에서 정보 불러오기
    ROUTER_IP = os.getenv("ROUTER_IP")
    ROUTER_PW = os.getenv("ROUTER_PW")

    # .env 로드가 안 되었을 경우의 예외 처리
    if not ROUTER_IP or not ROUTER_PW:
        print("⚠️ 오류: .env 파일에서 라우터 IP나 비밀번호를 찾을 수 없습니다.")
        exit(1)

    TARGET_PHONE = "+821059401241"

    key = ''.join(random.choices(string.ascii_letters + string.digits, k=16))

    send_sms_ldw931(ROUTER_IP, ROUTER_PW, TARGET_PHONE, f"[Web 발?신]\n테스트 인증번호: {key}")