# Base image
FROM nvidia/cuda:12.2.2-cudnn8-devel-ubuntu20.04

# Set environment variables for non-interactive installation
ENV DEBIAN_FRONTEND=noninteractive

# Update and install necessary packages
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    wget \
    curl \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Install Python and pip
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Set Python3 as default
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3 1

# Install project dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Dependincies
RUN apt-get update && apt-get install ffmpeg libsm6 libxext6  -y

RUN pip install protobuf==3.20.*

RUN pip3 install torch torchvision torchaudio

RUN apt install catimg

RUN pip3 install pandas
RUN pip3 install pytest-runner

RUN apt-get -y install lsb-release

RUN sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'

RUN apt install curl

RUN curl -s https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | apt-key add -

RUN apt update

RUN apt -y install ros-noetic-ros-base

RUN chmod 777 /opt/ros/noetic/setup.bash


RUN "/opt/ros/noetic/setup.bash"


RUN apt -y install python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool build-essential

RUN apt-get -y install ros-noetic-cv-bridge



# Copy project files
COPY . /data

# Set the working directory
#WORKDIR /data/lane_detection/lib/nms/



RUN apt-get update
RUN apt-get install -y software-properties-common
RUN apt-get install -y libgeos-dev

WORKDIR /data/

#RUN python3 /data/lane_detection/lib/nms/setup.py install
#RUN cd data/lane_detection/lib/nms
#RUN echo $(pwd)


#  ->>>>>    root@40b776dc4978:/data/lane_detection# cd /usr/local/lib/python3.10/dist-packages/p_tqdm/p_tqdm.py  -> collections.abc


# Command to run your application (modify according to your needs)
RUN chmod 777 setup.bash
RUN pip3 install -r /data/lanedet-main/requirements.txt
CMD ["sh", "-c", "bash -l -c /data/setup.bash && tail -f /dev/null"]

#CMD ["sh", "-c", "tail -f /dev/null"]

#RUN bash setup.bash
