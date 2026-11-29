"""启动本地相册，并在服务器就绪后打开浏览器。仅使用 Python 标准库。"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Timer
from urllib.request import ProxyHandler, build_opener
import sys
import webbrowser

ROOT = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8765/"
OPEN_BROWSER = "--no-browser" not in sys.argv


def main():
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8765), handler)
    except OSError:
        try:
            opener = build_opener(ProxyHandler({}))
            with opener.open(URL, timeout=3) as response:
                is_album = "MOMENTS" in response.read(8192).decode("utf-8", errors="replace")
        except OSError:
            is_album = False
        if is_album:
            print(f"Album is already running: {URL}", flush=True)
            if OPEN_BROWSER:
                webbrowser.open(URL)
            return
        raise SystemExit("Port 8765 is occupied. Close the other server and try again.")

    print(f"MOMENTS is ready: {URL}", flush=True)
    print("Keep this window open. Press Ctrl+C to stop the album.", flush=True)
    if OPEN_BROWSER:
        opening = Timer(0.5, webbrowser.open, args=(URL,))
        opening.daemon = True
        opening.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAlbum server stopped.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
