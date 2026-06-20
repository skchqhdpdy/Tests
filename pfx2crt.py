import os, time, traceback
from cryptography.hazmat.primitives.serialization import pkcs12, Encoding, PrivateFormat, NoEncryption #cryptography===45.0.6 (python313)

try:
    st = time.time()
    current_domain = os.path.basename(os.getcwd()) # 하드코딩된 도메인 제거 및 현재 작업 디렉토리 이름으로 도메인 자동 할당 (예: debian.moe)
    pfx_files = [f for f in os.listdir(".") if f.lower().endswith(".pfx")]
    if not pfx_files: raise FileNotFoundError("현재 위치에 .pfx 파일이 없습니다.")
    if len(pfx_files) > 1:
        for i, f in enumerate(pfx_files): print(f"{i}: {f}")
        selected_pfx = pfx_files[int(input("\n사용할 파일 번호를 입력하세요 : "))]
    else: selected_pfx = pfx_files[0]
    password = input("PFX 비밀번호 (없으면 Enter) : ").encode() or None
    with open(selected_pfx, "rb") as f: pfx_data = f.read()
    private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(pfx_data, password)
    key_bytes = private_key.private_bytes(encoding=Encoding.PEM, format=PrivateFormat.TraditionalOpenSSL, encryption_algorithm=NoEncryption()) # .key 저장 (암호 없이)
    with open("cert.key", "wb") as f: f.write(key_bytes.rstrip(b"\n"))
    cert_bytes = certificate.public_bytes(Encoding.PEM) # .crt 저장 (CA 포함)
    if additional_certificates:
        for ca in additional_certificates: cert_bytes += ca.public_bytes(Encoding.PEM)
    with open("cert.crt", "wb") as f: f.write(cert_bytes.rstrip(b"\n"))
    print(f"{round(time.time() - st, 2)} Sec")

    changeRDPSSL = input("Replace RDP SSL? (y/n, (n)) : ").lower().startswith("y")
    if changeRDPSSL:
        os.system('reg delete "HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp" /v SSLCertificateSHA1Hash /f')
        for sha1 in os.popen('powershell -Command "Get-ChildItem -Path Cert:\\LocalMachine\\My | Where-Object { $_.Subject -match \\"redstar.moe\\" } | Select-Object -ExpandProperty Thumbprint"').read().strip().split("\n"):
            os.system(f'certutil -delstore "My" "{sha1}"')

        os.system(f'certutil -f -importpfx "{selected_pfx}"'); time.sleep(1)
        sha1 = os.popen(f'powershell -Command "Get-ChildItem -Path Cert:\\LocalMachine\\My | Where-Object {{ $_.Subject -match \\"{current_domain}\\" }} | Select-Object -ExpandProperty Thumbprint"').read().strip()
        print(f"new_sha1 : {sha1}")
        #os.system(f'reg add "HKLM\Software\Microsoft\Terminal Server Client" /v "ServerAuthentication" /t REG_SZ /d "{sha1}" /f')
        #os.system(f'reg add "HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp" /v "SSLCertificateSHA1Hash" /t REG_BINARY /d "{sha1}" /f')
        ###os.system(f'wmic /namespace:\\\\root\\cimv2\\TerminalServices PATH Win32_TSGeneralSetting Set SSLCertificateSHA1Hash="{sha1}"') #ws2025 에서 지원 안함

        cmd = f"""
            powershell -Command "Get-WmiObject -class Win32_TSGeneralSetting -Namespace root\\cimv2\\terminalservices | Set-WmiInstance -Arguments @{{SSLCertificateSHA1Hash='{sha1}'}}"
        """
        os.system(cmd)
except: print("{}{}{}".format("\033[91m", traceback.format_exc(), "\033[0m"))
input("종료하려면 Enter 를 입력하세요!")