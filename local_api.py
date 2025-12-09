import io
import cv2 #cv2 is a Python library for computer vision tasks.
import os
import uvicorn #uvicorn is a Python library for running FastAPI applications.
import numpy as np #numpy is a Python library for numerical operations.
import nest_asyncio #nest_asyncio is a Python library for running async functions.
from enum import Enum
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
import cvlib as cv #cvlib is a Python library for computer vision tasks.
from cvlib.object_detection import draw_bbox #draw_bbox is a function from cvlib that draws bounding boxes and labels on an image.

# suppress Tensorflow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'


dir_name = "images_uploaded"
if not os.path.exists(dir_name):
    os.mkdir(dir_name)


app = FastAPI(title='Deploying an ML Object Detection Model with FastAPI')

#Model Options
class Model(str, Enum):
    yolov3tiny = 'yolov3-tiny'
    yolov3 = 'yolov3'

@app.get("/")
def home():
    return 'Congratulations! Your API is working as expected.'

@app.post("/detect")
def detect(model: Model, file: UploadFile = File(...)): 

    # 1. VALIDATE INPUT FILE
    filename = file.filename
    fileExtension = filename.split(".")[-1] in ("jpg", "jpeg", "png")
    if not fileExtension:
        raise HTTPException(status_code=415, detail="Unsupported file provided.")
    
    # 2. TRANSFORM RAW IMAGE INTO CV2 image
    
    # Read image as a stream of bytes
    image_stream = io.BytesIO(file.file.read())
    print(image_stream)
    
    # Start the stream from the beginning (position zero)
    image_stream.seek(0)
    
    # Write the stream of bytes into a numpy array
    file_bytes = np.asarray(bytearray(image_stream.read()), dtype=np.uint8)
    print(file_bytes)

    # Decode the numpy array as an image
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    
    # 3. RUN OBJECT DETECTION MODEL
    
    # Run object detection
    bbox, label, conf = cv.detect_common_objects(image, model=model, confidence=0.1)
    
   
    
    
    # Create image that includes bounding boxes and labels
    output_image = draw_bbox(image, bbox, label, conf)
    
    # Save it in a folder within the server
    cv2.imwrite(f'images_uploaded/{filename}', output_image)
    
    
    # 4. STREAM THE RESPONSE BACK TO THE CLIENT
    
    # Open the saved image for reading in binary mode
    file_image = open(f'images_uploaded/{filename}', mode="rb")
    
    # Return the image as a stream specifying media type

    
    prediction = "Detected object: " + str(label) + " with confidence level of " + str(conf)
    response = StreamingResponse(file_image, media_type="image/jpeg")
    response.headers["X-Prediction"] = prediction
    return response
   


nest_asyncio.apply() #This is required to run FastAPI and TensorFlow at the same time.

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)
