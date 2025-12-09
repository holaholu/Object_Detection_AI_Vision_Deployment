# base image
FROM python:3.11

# specify working directory
WORKDIR /code

# copy package list
COPY ./requirements.txt /code/requirements.txt

# install packages
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# copy application code
COPY ./app /code/app

# copy pretrained models
COPY .cvlib /root/.cvlib

# expose port
EXPOSE 80

# run server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]

#build the command below
#docker build -t detection_api .

# Run a container
#docker run -d -p 80:80 --name detection_api detection_api

# Stop the container
#docker stop detection_api

# Remove the container
#docker rm detection_api

# Remove the image
#docker rmi detection_api
