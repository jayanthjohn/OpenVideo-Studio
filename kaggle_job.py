"""Submit one private script kernel and retrieve its result. Requires opt-in."""
import json, os, pathlib, subprocess, sys, time, shutil, re
def run(folder):
    if os.environ.get("ENABLE_KAGGLE")!="1":raise RuntimeError("Kaggle disabled")
    owner=os.environ["KAGGLE_USERNAME"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+",owner):raise ValueError("Invalid username")
    job=json.loads((folder/"status.json").read_text())
    slug="openvideo-"+folder.name[:20]; kernel=owner+"/"+slug
    src=folder/"kernel";src.mkdir()
    code=pathlib.Path(__file__).with_name("engine.py").read_text().split('if __name__=="__main__":')[0]
    code="import subprocess,sys\nsubprocess.run([sys.executable,'-m','pip','install','-q','diffusers==0.35.1','transformers','accelerate','imageio-ffmpeg','sentencepiece'],check=True)\n"+code
    code+="\nwan("+repr(job["prompt"])+","+str(job["frames"])+","+str(job["seed"])+",pathlib.Path('/kaggle/working/video.mp4'))\n"
    (src/"generate.py").write_text(code)
    (src/"kernel-metadata.json").write_text(json.dumps({"id":kernel,"title":slug,"code_file":"generate.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_internet":True,"dataset_sources":[],"competition_sources":[],"kernel_sources":[]}))
    pushed=subprocess.check_output(["kaggle","kernels","push","-p",str(src)],text=True,timeout=120)
    match=re.search(r"https://www\.kaggle\.com/code/([A-Za-z0-9_-]+/[A-Za-z0-9_-]+)",pushed)
    if not match: raise RuntimeError("Could not resolve submitted notebook URL")
    kernel=match.group(1)
    print("Submitted notebook:",kernel,flush=True)
    retrieve(folder,kernel)

def retrieve(folder,kernel):
    if not re.fullmatch(r"[A-Za-z0-9_-]+/openvideo-[a-f0-9]{20}",kernel):raise ValueError("Invalid notebook reference")
    for _ in range(110):
        result=subprocess.check_output(["kaggle","kernels","status",kernel],text=True,timeout=60).lower()
        print(result,flush=True)
        if re.search(r"\bcomplete\b",result):break
        if any(x in result for x in ("error","cancel","failed")):raise RuntimeError("Kaggle job failed: "+result)
        time.sleep(60)
    else:raise TimeoutError("Kaggle job timed out; inspect Kaggle directly")
    dest=folder/"download";dest.mkdir()
    subprocess.run(["kaggle","kernels","output",kernel,"-p",str(dest)],check=True,timeout=180)
    shutil.copyfile(dest/"video.mp4",folder/"video.mp4")
if __name__=="__main__":run(pathlib.Path(sys.argv[1]))
