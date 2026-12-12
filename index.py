import sys
import subprocess
import pyperclip
import os
import shutil
from pathlib import Path
from urllib.request import urlretrieve
import time

def ytdlp_download():
    print("初期設定ではnightly版のyt-dlpをダウンロードします")
    try:
        yt_dlp_url = "https://github.com/yt-dlp/yt-dlp-nightly-builds/releases/latest/download/yt-dlp.exe"
        urlretrieve(yt_dlp_url, "yt-dlp.exe")
        print("yt-dlpのダウンロードが完了しました")
    except Exception as e:
        print(f"yt-dlpのダウンロード中にエラーが発生しました: {e}")
        print("3秒後に終了します...")
        time.sleep(3)
        exit(1)

def find_deno():
    deno = Path(sys.executable).with_name("deno.exe")
    if deno.is_file():
        return deno

    deno_on_path = shutil.which("deno.exe")
    if deno_on_path:
        return Path(deno_on_path).absolute()

    for variable, package_folder in (
        ("LOCALAPPDATA", "Microsoft/WinGet/Packages"),
        ("ProgramFiles", "WinGet/Packages"),
    ):
        install_root = os.environ.get(variable)
        if not install_root:
            continue

        packages = Path(install_root) / package_folder
        for deno in sorted(packages.glob("DenoLand.Deno_*/deno.exe")):
            if deno.is_file():
                return deno

    return None


def main():
    deno = find_deno()
    deno_args = ["--js-runtimes", f"deno:{deno}"] if deno else []
    ytdlp = Path(__file__).resolve().with_name("yt-dlp.exe")
    url = input("変換したい動画URLを入力してください: ")
    print("yt-dlpを確認しています...")
    if not ytdlp.is_file():
        print("yt-dlpが見つからなかったのでダウンロードをします")
        ytdlp_download()
    else:
        try:
            subprocess.run([ytdlp, "-U"])
        except subprocess.CalledProcessError as e:
            print(f"yt-dlpの更新に失敗しました: {e.stderr}")
            print("3秒後に終了します...")
            time.sleep(3)
            exit(1)
    print("変換を開始します...")
    try: 
        result = subprocess.run(
            [
                ytdlp,
                "--ignore-config",
                "--extractor-args","youtube:player_client=web_embedded",
                *deno_args,
                "-f","96/95/94/93/92/91/18",
                "-g",
                "--", url,
            ],
            check=True,
            capture_output=True,
            text=True
        )
        urls = result.stdout.strip().splitlines()
        Gurl = urls[0] if urls else None
        print("変換が完了しました")
        pyperclip.copy(Gurl)
        print("URLをクリップボードにコピーしました")
    except subprocess.CalledProcessError as e:
        print(f"変換中にエラーが発生しました: {e.stderr}")
        print("3秒後に終了します...")
        time.sleep(3)
        exit(1)

if __name__ == "__main__":
    main()
