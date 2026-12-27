"""
Local model adapter. Uses Hugging Face Diffusers when available.
Text-to-video: damo-vilab/text-to-video-ms-1.7b
Image-to-video: stabilityai/stable-video-diffusion-img2vid-xt
Models download on first use and require substantial disk space and a capable GPU.
"""
import os, math, subprocess, shutil
from pathlib import Path
from PIL import Image

def split_prompt(prompt, count):
    # Turn a brief into sequential shot prompts while preserving the user's core idea.
    beats = [
        "Establishing wide shot, cinematic composition",
        "Medium shot, reveal the main action",
        "Close-up detail, expressive camera movement",
        "Dynamic action shot, dramatic lighting",
        "Wide cinematic conclusion"
    ]
    return [f"{prompt}. {beats[i % len(beats)]}. Consistent visual style and subject." for i in range(count)]

def generate_scene_clips(req, work, job):
    import torch
    from diffusers import TextToVideoSDPipeline, StableVideoDiffusionPipeline
    from diffusers.utils import export_to_video
    ff = shutil.which("ffmpeg")
    if not ff: raise RuntimeError("Install FFmpeg first.")
    # Model output is generated in short shots then joined to reach requested runtime.
    # Keep clips short to fit consumer GPU memory; long videos are a sequence of scenes.
    clip_seconds = 3
    count = max(1, math.ceil(req.duration / clip_seconds))
    prompts = split_prompt(req.prompt, count)
    clips = []
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32

    if req.mode == "text":
        if device == "cpu":
            raise RuntimeError("Text-to-video model generation needs a CUDA GPU with substantial VRAM. This project does not use a paid API. Try a GPU computer or use a local ComfyUI workflow.")
        pipe = TextToVideoSDPipeline.from_pretrained(
            "damo-vilab/text-to-video-ms-1.7b", torch_dtype=dtype, variant="fp16"
        ).to(device)
        pipe.enable_attention_slicing()
        for i, prompt in enumerate(prompts):
            job.update(progress=int(i / count * 90), status=f"Generating scene {i+1} of {count}")
            frames = pipe(prompt, num_frames=16, num_inference_steps=25).frames[0]
            clip = work / f"scene_{i:04d}.mp4"
            export_to_video(frames, str(clip), fps=8)
            clips.append(clip)
        del pipe
    else:
        if device == "cpu":
            raise RuntimeError("Image-to-video model generation needs a CUDA GPU with substantial VRAM. This project does not use a paid API. Try a GPU computer or use a local ComfyUI workflow.")
        image_path = Path(__file__).resolve().parent.parent / "uploads" / req.image_name
        image = Image.open(image_path).convert("RGB")
        pipe = StableVideoDiffusionPipeline.from_pretrained(
            "stabilityai/stable-video-diffusion-img2vid-xt", torch_dtype=dtype, variant="fp16"
        ).to(device)
        pipe.enable_attention_slicing()
        for i in range(count):
            job.update(progress=int(i / count * 90), status=f"Animating image scene {i+1} of {count}")
            frames = pipe(image, decode_chunk_size=2, motion_bucket_id=127).frames[0]
            clip = work / f"scene_{i:04d}.mp4"
            export_to_video(frames, str(clip), fps=7)
            clips.append(clip)
        del pipe

    # Normalize dimensions and durations, then create a concat list.
    target = work / "concat.txt"
    lines = []
    for i, clip in enumerate(clips):
        normalized = work / f"norm_{i:04d}.mp4"
        if req.aspect_ratio == "9:16":
            vf = "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2"
        else:
            vf = "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2"
        subprocess.run([ff, "-y", "-i", str(clip), "-vf", vf, "-an", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", str(normalized)], check=True, capture_output=True)
        lines.append(f"file '{normalized.as_posix()}'")
    target.write_text("\n".join(lines), encoding="utf-8")
    return target
