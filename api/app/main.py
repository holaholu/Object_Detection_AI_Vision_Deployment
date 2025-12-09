import os
import cv2
import cvlib as cv
from cvlib.object_detection import draw_bbox
import io
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

dir_name = "images_uploaded"
if not os.path.exists(dir_name):
    os.mkdir(dir_name)

# Assign an instance of the FastAPI class to the variable "app".
# You will interact with your api using this instance.
app = FastAPI(title='Deploying an ML Object Detection Model with FastAPI')


@app.get("/")
def home():
    return "Congratulations! Your API is working as expected."



@app.post("/detect") 
def detect(file: UploadFile = File(...)):

    # 1. VALIDATE INPUT FILE
    filename = file.filename
    fileExtension = filename.split(".")[-1] in ("jpg", "jpeg", "png")
    if not fileExtension:
        raise HTTPException(status_code=415, detail="Unsupported file provided.")
    
    # 2. TRANSFORM RAW IMAGE INTO CV2 image
    
    # Read image as a stream of bytes
    image_stream = io.BytesIO(file.file.read())
    
    # Start the stream from the beginning (position zero)
    image_stream.seek(0)
    
    # Write the stream of bytes into a numpy array
    file_bytes = np.asarray(bytearray(image_stream.read()), dtype=np.uint8)
    
    # Decode the numpy array as an image
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    
    # 3. RUN OBJECT DETECTION MODEL
    
    # Run object detection
    bbox, label, conf = cv.detect_common_objects(image, model='yolov3-tiny', confidence=0.1)
    
    # Create image that includes bounding boxes and labels
    output_image = draw_bbox(image, bbox, label, conf)
    
    # Save it in a folder within the server
    cv2.imwrite(f'{dir_name}/{filename}', output_image)
    
    
    # 4. STREAM THE RESPONSE BACK TO THE CLIENT
    
    # Open the saved image for reading in binary mode
    file_image = open(f'{dir_name}/{filename}', mode="rb")
    
    # Return the image as a stream specifying media type
   
    prediction = "Detected object: " + str(label) + " with confidence level of " + str(conf)
    response = StreamingResponse(file_image, media_type="image/jpeg")
    response.headers["X-Prediction"] = prediction
    return response

  

