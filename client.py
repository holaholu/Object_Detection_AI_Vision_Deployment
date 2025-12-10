import os
import io
import requests
from IPython.display import display
from PIL import Image
import numpy as np
import cv2

base_url = 'https://OLA007-ObjectDetection.hf.space/' # use http://localhost:8000 if you are using the local_api.py, https://OLA007-ObjectDetection.hf.space/ if you are using the spaces_api.py, http://localhost:80 if using docker locally
endpoint = '/detect'
model = 'yolov3-tiny'
url = f"{base_url}{endpoint}?model={model}"

# Function to display image from response
def display_image_from_response(response):
    """Display image within server's response."""
    image_stream = io.BytesIO(response.content)
    image_stream.seek(0)
    file_bytes = np.asarray(bytearray(image_stream.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    # Convert from BGR (OpenCV) to RGB (PIL)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Create PIL Image from numpy array
    pil_image = Image.fromarray(image_rgb)
    
    # Display the image
    pil_image.show()
    
    # Save the image
    filename = "image_with_objects.jpeg"
    output_path = f'images_predicted/{filename}'
    cv2.imwrite(output_path, image)
    print(f"Image saved to {output_path}")


# Function to make POST request to server and return response
def response_from_server(url, image_file, verbose=True):
    """Makes a POST request to the server and returns the response text."""
    files = {'file': image_file}
    response = requests.post(url, files=files)
    
    if verbose:
        if response.status_code == 200:
            print("Request successful!")
            prediction = response.headers.get("X-Prediction")
            print("Prediction:", prediction)
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
    
    return response

# Make sure the images directory exists
if not os.path.exists("images"):
    os.makedirs("images")

# Make sure the images_predicted directory exists
dir_name = "images_predicted"
if not os.path.exists(dir_name):
    os.mkdir(dir_name)

# Example usage
image_path = "images/horse2.jpg"
if os.path.exists(image_path):
    with open(image_path, "rb") as image_file:
        response = response_from_server(url, image_file)
        display_image_from_response(response)
else:
    print(f"Error: Image file not found at {image_path}")
    print("Please make sure the image exists at the specified path.")



