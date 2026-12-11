import argparse, json, subprocess, pathlib, sys

def validate(prompt, frames, seed):
    if not isinstance(prompt,str) or not 1 <= len(prompt.strip()) <= 1000:
        raise ValueError("Prompt must be 1–1000 characters")
    if type(frames) is not int or frames not in (17,33,81):
        raise ValueError("Choose 17, 33 or 81 frames")
    if type(seed) is not int or not 0 <= seed <= 2147483647:
        raise ValueError("Invalid seed")

def demo(output, frames):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","testsrc2=size=832x480:rate=16","-frames:v",str(frames),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)],check=True)

def wan(prompt, frames, seed, output):
    import torch
    from diffusers import WanPipeline, AutoencoderKLWan
    from diffusers.utils import export_to_video
    if not torch.cuda.is_available(): raise RuntimeError("CUDA GPU required; no CPU fallback")
    model="Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
    vae=AutoencoderKLWan.from_pretrained(model,subfolder="vae",torch_dtype=torch.float32)
    pipe=WanPipeline.from_pretrained(model,vae=vae,torch_dtype=torch.float16)
    pipe.enable_model_cpu_offload()
    frames_out=pipe(prompt=prompt,height=480,width=832,num_frames=frames,num_inference_steps=30,guidance_scale=5.0,generator=torch.Generator(device="cpu").manual_seed(seed)).frames[0]
    export_to_video(frames_out,str(output),fps=16)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["demo","wan"],required=True)
    p.add_argument("--prompt",required=True);p.add_argument("--frames",type=int,default=33)
    p.add_argument("--seed",type=int,default=42);p.add_argument("--output",type=pathlib.Path,required=True)
    a=p.parse_args();validate(a.prompt,a.frames,a.seed);a.output.parent.mkdir(parents=True,exist_ok=True)
    if a.mode=="demo": demo(a.output,a.frames)
    else: wan(a.prompt,a.frames,a.seed,a.output)
