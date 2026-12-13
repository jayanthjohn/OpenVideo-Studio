#!/usr/bin/env python3
"""CPU-only Wan inference; no demo fallback."""
import argparse, json, os, pathlib, subprocess, shutil, time
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--prompt",required=True)
    p.add_argument("--output",type=pathlib.Path,required=True)
    p.add_argument("--cli",default=os.getenv("WAN_CPU_CLI","sd-cli"))
    p.add_argument("--models",type=pathlib.Path,default=pathlib.Path(os.getenv("WAN_CPU_MODELS","models")))
    p.add_argument("--frames",type=int,default=9,choices=[5,9,13,17])
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--steps",type=int,default=8,choices=range(1,31))
    p.add_argument("--size",type=int,default=256,choices=[128,192,256,320,480])
    a=p.parse_args()
    a.output=a.output.resolve()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    files=[a.models/x for x in ("Wan2.1-T2V-1.3B-Q4_K_S.gguf","umt5-xxl-encoder-Q4_K_M.gguf","wan_2.1_vae.safetensors")]
    for f in files:
        if not f.is_file(): raise FileNotFoundError(f)
    for executable in ("ffmpeg","ffprobe"):
        if not shutil.which(executable): raise RuntimeError(f"Required executable missing: {executable}")
    start=time.monotonic()
    raw=a.output.with_suffix(".avi")
    cmd=[a.cli,"-M","vid_gen","--diffusion-model",str(files[0]),"--t5xxl",str(files[1]),"--vae",str(files[2]),"-p",a.prompt,"-W",str(a.size),"-H",str(a.size),"--video-frames",str(a.frames),"--steps",str(a.steps),"--cfg-scale","6","--sampling-method","euler","--flow-shift","3","-t","4","-s",str(a.seed),"-o",str(raw)]
    subprocess.run(cmd,check=True,timeout=1500)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),"-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(a.output)],check=True)
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-select_streams","v:0","-show_streams","-show_format","-of","json",str(a.output)]))
    v=probe["streams"][0]
    assert v["codec_name"]=="h264" and int(v["nb_read_frames"])==a.frames and v["width"]==v["height"]==a.size, probe
    hashes=subprocess.check_output(["ffmpeg","-v","error","-i",str(a.output),"-f","framemd5","-"],text=True)
    assert len({line.split(",")[-1].strip() for line in hashes.splitlines() if not line.startswith("#")})>1,"All frames identical"
    report=dict(seconds=round(time.monotonic()-start,2),prompt=a.prompt,seed=a.seed,steps=a.steps,probe=probe)
    a.output.with_suffix(".json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
