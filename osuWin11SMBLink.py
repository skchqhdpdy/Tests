import os, sys, traceback, ctypes, json, shutil

try:
    sl = []
    exclude_ext = ["osu!.exe", "bass_fx.dll", "avcodec-51.dll", "avformat-52.dll", "avutil-49.dll", "bass.dll", "d3dcompiler_47.dll", "libEGL.dll", "libGLESv2.dll", "Microsoft.Ink.dll", "OpenTK.dll", "osu!auth.dll", "osu!gameplay.dll", "osu!seasonal.dll", "osu!ui.dll", "pthreadGC2.dll"] #제외할 확장자

    if not os.path.isfile("list.json"):
        source = input("Origin Path : ")
        target = input("Target Path : ")
        if not os.path.exists(target): os.mkdir(target)

        data = []
        for i in os.listdir(source):
            ffn = os.path.join(source, i); tffn = os.path.join(target, i); isignore = any(i == e for e in exclude_ext)
            data.append({"fn": i, "ffn": ffn, "tffn": tffn, "isdir": os.path.isdir(ffn), "isignore": isignore})
            if isignore: print(f"\033[93m{ffn} --copy--> {tffn}\033[0m"); shutil.copy(ffn, tffn)
        with open("list.json", "w") as f: json.dump(data, f, indent=4, ensure_ascii=False)
    else:
        with open("list.json", "r") as f: sl = json.load(f)
    def is_admin():
        try: return ctypes.windll.shell32.IsUserAnAdmin()
        except: return False
    if not is_admin(): ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{__file__}"', None, 1); raise SystemExit #sys.exit(0)

    for item in sl:
        print(f'\033[93m{item["ffn"]} --Linking--> {item["tffn"]}\033[0m')
        if item["isignore"]: continue
        os.symlink(item["ffn"], item["tffn"], item["isdir"])
    os.remove("list.json")
except SystemExit: pass
except: print(f"\033[91m{traceback.format_exc()}\033[0m")

input("Press Enter to exit...")