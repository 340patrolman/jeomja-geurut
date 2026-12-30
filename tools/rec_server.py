# 영상 녹화용 작은 서버. reel.html?rec=1 이 녹화를 마치고 보내는 파일을 video/ 에 저장하고 끝난다.
# 쓰는 법: py -3.12 tools/rec_server.py <포트> <저장 이름(확장자 없이)>
import http.server, os, sys, urllib.parse, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8794
NAME = sys.argv[2] if len(sys.argv) > 2 else "reel"


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        n = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(n)
        ext = "mp4" if q.get("ext", ["webm"])[0] == "mp4" else "webm"
        os.makedirs(os.path.join(ROOT, "video"), exist_ok=True)
        out = os.path.join(ROOT, "video", NAME + "." + ext)
        with open(out, "wb") as f:
            f.write(data)
        print("saved", out, len(data), q.get("mime"), q.get("audio"), flush=True)
        self.send_response(200)
        self.end_headers()
        threading.Thread(target=self.server.shutdown, daemon=True).start()


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
