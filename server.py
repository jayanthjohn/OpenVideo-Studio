import json, pathlib, subprocess, sys, threading, uuid, os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from engine import validate
ROOT=pathlib.Path(__file__).resolve().parent
JOBS=ROOT/"jobs"; JOBS.mkdir(exist_ok=True)
def record(path,data):
    tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(data));tmp.replace(path)
def worker(jid,data):
    folder=JOBS/jid; status=folder/"status.json"
    data.update(status="running");record(status,data)
    try:
        if data["mode"]=="demo":
            subprocess.run([sys.executable,str(ROOT/"engine.py"),"--mode","demo","--prompt",data["prompt"],"--frames",str(data["frames"]),"--seed",str(data["seed"]),"--output",str(folder/"video.mp4")],check=True,timeout=120)
        elif data["mode"]=="wan_cpu":
            subprocess.run([sys.executable,str(ROOT/"wan_cpu.py"),"--prompt",data["prompt"],"--frames",str(data["frames"]),"--seed",str(data["seed"]),"--output",str(folder/"video.mp4")],check=True,timeout=1800)
        else:
            subprocess.run([sys.executable,str(ROOT/"kaggle_job.py"),str(folder)],check=True,timeout=7200)
        if not (folder/"video.mp4").is_file(): raise RuntimeError("Missing MP4")
        data.update(status="completed",video=f"/jobs/{jid}/video.mp4")
    except Exception as e: data.update(status="failed",error=str(e))
    record(status,data)
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def do_GET(self):
        if self.path=="/":self.path="/static/index.html"
        if self.path.startswith("/jobs/") or self.path.startswith("/static/"):return super().do_GET()
        self.send_error(404)
    def do_POST(self):
        if self.path!="/api/jobs":return self.send_error(404)
        try:
            if self.headers.get("Origin") and self.headers["Origin"] != "http://"+self.headers["Host"]:raise ValueError("Cross-origin request rejected")
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<8192:raise ValueError("Invalid body")
            d=json.loads(self.rfile.read(n));validate(d["prompt"],17 if d["mode"]=="wan_cpu" else d["frames"],d["seed"])
            if d["mode"]=="wan_cpu" and (os.environ.get("ENABLE_WAN_CPU")!="1" or type(d["frames"]) is not int or d["frames"] not in (5,9,13,17)):raise ValueError("CPU Wan must be enabled and use 5, 9, 13 or 17 frames")
            if d["mode"] not in ("demo","kaggle","wan_cpu"):raise ValueError("Invalid mode")
            if d["mode"]=="kaggle" and (os.environ.get("ENABLE_KAGGLE")!="1" or d.get("confirm") is not True):raise ValueError("Kaggle must be explicitly enabled and confirmed")
            jid=uuid.uuid4().hex;folder=JOBS/jid;folder.mkdir()
            data={k:d[k] for k in ("prompt","frames","seed","mode")};data.update(id=jid,status="queued")
            record(folder/"status.json",data)
            threading.Thread(target=worker,args=(jid,data.copy()),daemon=True).start()
            body=json.dumps(data).encode();self.send_response(202);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(body)
        except (ValueError, KeyError, TypeError) as e:
            self.send_response(400);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(json.dumps({"error":str(e)}).encode())
if __name__=="__main__":ThreadingHTTPServer(("127.0.0.1",8000),Handler).serve_forever()
