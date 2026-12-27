# Free AI Video Studio

A self-hosted website project for generating short AI video shots from text prompts or reference images, then joining those shots into an MP4. It supports requested project lengths from **10 seconds to 20 minutes**.

## Important: what "free" means

- The application source is free and open source.
- It does not call a paid video-generation API or require an API key.
- AI models are downloaded from Hugging Face on first use. Model weights can take several GB and are subject to their own licenses.
- Real video generation is computationally expensive. The included Diffusers engines generally need a compatible NVIDIA CUDA GPU and substantial VRAM. CPU-only video generation is not supported by this starter.
- There is no promise of unlimited, instant, free cloud generation. You provide the computer, GPU, storage and electricity.

## Supported generation modes

1. **Text-to-video** using `damo-vilab/text-to-video-ms-1.7b`.
2. **Image-to-video** using `stabilityai/stable-video-diffusion-img2vid-xt`.
3. Multiple short shots are generated and concatenated to create a longer MP4. A 20-minute output is a sequence of generated shots, not one continuous 20-minute model generation.

The included models are older research models; output quality, prompt adherence, stability and model availability may vary. Check each model's Hugging Face model card and license before commercial use.

## Requirements

- Windows, Linux or macOS computer (a CUDA-capable NVIDIA GPU is strongly recommended; CPU is not supported by the current generation adapter).
- Python 3.10 or 3.11 recommended.
- FFmpeg installed and available as `ffmpeg` in PATH.
- Several GB of free storage for dependencies and model weights; more is recommended.
- Internet for initial package/model downloads. Generation itself runs locally after downloads.

## Install

### Windows
1. Install Python 3.10/3.11.
2. Install FFmpeg and add it to PATH.
3. Extract this ZIP.
4. Double-click `run_windows.bat` (or run it in Command Prompt).
5. Start the server:
   ```bat
   .venv\Scripts\activate
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
6. Open `http://127.0.0.1:8000` in your browser.

### Linux / macOS
1. Install Python 3.10/3.11 and FFmpeg.
2. Run `bash run_linux_mac.sh`.
3. Start the server:
   ```bash
   source .venv/bin/activate
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
4. Open `http://127.0.0.1:8000`.

## Using the website

- Choose Text-to-video and enter a detailed prompt, or choose Image-to-video and upload a PNG/JPG/WEBP reference image.
- Select 10 seconds through 20 minutes.
- Choose landscape 16:9 or vertical 9:16.
- Press Generate and wait. Large projects may take a long time.
- Download the MP4 when the job completes.

## Android phone note

This is a website that runs on a computer/server and can be opened from Chrome on Android. It is not designed to run the video diffusion models directly on a low-memory Android phone. To use it from your phone, host the app on a capable computer on the same Wi-Fi network and open that computer's local IP address with port `8000`. Do not expose the server publicly without adding authentication and security controls.

## Limitations and next steps

- The current adapter uses one prompt-derived shot sequence; it does not yet include a full script editor, voice narration, subtitles, accounts, cloud hosting or GPU queue.
- Long-duration generation is resource-intensive. The 20-minute setting is a maximum project duration, not a guarantee that every machine can finish it.
- For production deployment, add authentication, job persistence, per-user quotas, storage cleanup, rate limiting, HTTPS and a proper background worker.
- Review the model licenses and terms before redistributing model weights or using generated media commercially.

## License

The application code in this starter is provided under the MIT License. Third-party model weights, Python packages and FFmpeg have their own licenses and terms.
