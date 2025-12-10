# Object Detection API (Detection Project)

This repository contains a simple computer-vision project for running YOLOv3-tiny object detection vision model via FastAPI.

There are three main ways to use it:

- **Deployed API on Hugging Face Spaces** (recommended public endpoint)
- **Gradio FrontEnd demo on Hugging Face Spaces**
- **Local development / Docker**

---

## 1. Public Spaces API

The project is deployed as a Docker Space on Hugging Face:

- **Base URL**: `https://OLA007-ObjectDetection.hf.space`
- **Health / root endpoint**: `GET /`
- **Detection endpoint**: `POST /detect?model=yolov3-tiny`

### Request format

- Method: `POST`
- URL: `https://OLA007-ObjectDetection.hf.space/detect?model=yolov3-tiny`
- Body: `multipart/form-data` with a single file field, e.g. `file=@image.jpg`

Example with `curl`:

```bash
curl -X POST \
  "https://OLA007-ObjectDetection.hf.space/detect?model=yolov3-tiny" \
  -F "file=@path/to/your_image.jpg" \
  -o output.jpg -D headers.txt
```

The response is a JPEG image stream. The API also sets a custom header:

- `X-Prediction`: a short text description of detected objects and confidence scores.

> Note: On the free **cpu-basic** tier, the Space may go to sleep after a period of inactivity. The first request after sleep may take longer or briefly fail with a timeout/5xx while the Space is starting. Implement retries in your client if you need robustness.

---

## 2. Gradio FrontEnd (Portfolio Demo)

For non-technical users, there is a separate Gradio Space that provides a simple drag-and-drop web UI on top of the API:

- **FrontEnd Space**: https://huggingface.co/spaces/OLA007/ObjectDetection-FrontEnd
- **Live demo URL**: https://OLA007-ObjectDetection-FrontEnd.hf.space

Features:

- Upload or drag-and-drop an image directly in the browser.
- The Gradio app calls the backend API at `https://OLA007-ObjectDetection.hf.space/detect?model=yolov3-tiny`.
- Displays the returned image with bounding boxes and the prediction summary text.


---

## 3. Local Development

### 3.1 Environment setup

From the `detection/` directory:

```bash
python -m venv detection_env
source detection_env/bin/activate  # On Windows: detection_env\\Scripts\\activate
pip install --upgrade pip
pip install -r ObjectDetection/requirements.txt
```

### 3.2 Run the local test API

There is a local FastAPI app mainly for development and experimentation:

- Entry file: `local_api.py`
- Endpoint: `POST /detect?model=yolov3-tiny` (similar interface)

Run it with Uvicorn:

```bash
uvicorn local_api:app --host 0.0.0.0 --port 8000
```

Then you can point `client.py` to:

```python
base_url = "http://localhost:8000"
```

### 3.3 Run the client script

The `client.py` file sends an image to the API and saves the predicted image locally.

From the `detection/` folder:

```bash
python client.py
```

Make sure the sample image path in `client.py` exists, for example:

```python
image_path = "images/my_image.jpg"
```

The processed image with detections will be saved into `images_predicted/`.

---

## 4. ObjectDetection (Hugging Face Space) Subproject

The subdirectory `ObjectDetection/` is a self-contained Space repository that is pushed directly to Hugging Face:

- `ObjectDetection/Dockerfile` – Docker image definition used by the Space.
- `ObjectDetection/app/main.py` – FastAPI application entry point.
- `ObjectDetection/README.md` – Space metadata and description used by Hugging Face.
- `ObjectDetection/requirements.txt` – Python dependencies for the Space.

The Dockerfile:

- Installs dependencies from `requirements.txt`.
- Downloads YOLOv3-tiny weights during build into the expected cvlib directory.
- Exposes port `7860` and starts Uvicorn with `uvicorn app.main:app`.

This folder is what Hugging Face pulls from when building the Space at `OLA007/ObjectDetection`.

---

## 5. Project Structure (simplified)

```text
./detection
├── ObjectDetection/           # Hugging Face Space repo (Docker-based)
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py            # FastAPI app used by Spaces
│   ├── Dockerfile
│   ├── README.md              # Space metadata and usage
│   └── requirements.txt
├── api/                       # Original/alternate API source (not pushed to Space)
├── client.py                  # Local client script to call /detect
├── local_api.py               # Local FastAPI app for testing
├── images/                    # Sample input images (local use)
├── images_uploaded/           # Uploaded images (generated)
├── images_predicted/          # Output images with detections (generated)
├── detection_env/             # Local virtual environment (should be ignored)
└── README.md                  # (this file) High-level project overview
```

---

## 6. Pushing to GitHub (top-level repo)

The `.gitignore` at the `detection/` level is configured so that:

- Only source code, configuration, and documentation are tracked.
- Large or generated files (envs, images, model weights, caches) are not committed.

Typical flow to push to GitHub from the `detection/` directory:

```bash
git init              # if not already a git repo
git remote add origin <YOUR_GITHUB_REMOTE_URL>

git add .
git commit -m "Initial commit: object detection API project"
git push -u origin main
```

Adjust the remote and branch names as needed for your GitHub setup.
