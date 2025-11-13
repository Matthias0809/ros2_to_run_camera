Image Processing & Edge Detection
A ROS 2 Python package that captures a live video stream from a USB camera, performs Canny edge detection using OpenCV, and saves the processed images to the disk periodically.

Built for Ubuntu 24.04 (Noble) and ROS 2 Jazzy Jellyfish.

📂 Project Structure
This project consists of three main components communicating via ROS 2 Topics:

Camera Driver (v4l2_camera): Publishes raw video frames.

Edge Detector (edge_detector): Subscribes to raw images, processes them using OpenCV (Canny), and publishes edge maps.

Image Saver (image_saver): Subscribes to the edge maps and saves them to a local folder every 5 seconds.

🛠️ Prerequisites
OS: Ubuntu 24.04 LTS (Noble Numbat)

ROS Version: ROS 2 Jazzy Jellyfish

Python Version: Python3.12

Hardware: A USB Webcam

# Installation
## 1. Install Dependencies
You need the ROS 2 camera driver, the CV Bridge, and the OpenCV Python library.


### Update system
```bash
sudo apt update
```

### Update system

### Install ROS 2 dependencies (Jazzy)
```bash
sudo apt install ros-jazzy-v4l2-camera
sudo apt install ros-jazzy-cv-bridge
```

### Install Python OpenCV

```bash
pip install opencv-python
```

## 2. Build the Package

Navigate to your workspace root (e.g., camera_test) and build the package:

```bash
cd ~/ros2_to_run_camera
colcon build --packages-select py_image_processor
```

## 3. Source the Environment

Before running any node, ensure you source the setup file in every new terminal:


```bash
source install/setup.bash
```

🚀 Usage
You will need 3 separate terminals to run the full pipeline.

### Terminal 1: Start the Camera
Starts the driver and publishes to /image_raw.
This is start your camera, you need your camera name
```bash
source /opt/ros/jazzy/setup.bash
ros2 run v4l2_camera v4l2_camera_node
```


now create a new terminal

### Terminal 2: Start Edge Detection

Subscribes to /image_raw, detects edges, and publishes to /image_edges.

```bash
cd ~/ros2_to_run_camera
source install/setup.bash
ros2 run py_image_processor edge_detector
```

now create a new terminal

### Terminal 3: Start Image Saver

Subscribes to /image_edges and saves a snapshot every 5 seconds.

```bash
cd ~/ros2_to_run_camera
source install/setup.bash
ros2 run py_image_processor image_saver
```

📂 Output
The processed images are saved automatically in a folder named image_captures_folder located in your workspace root.


Path: 

```bash
.../ros2_to_run_camera/image_captures_folder/
```

Format: edge_image_0000.png, edge_image_0001.png, etc.

🧩 Node Details
Node Name	Subscribed Topic	Published Topic	Description
v4l2_camera_node	N/A	/image_raw	Reads from /dev/video0 and outputs ROS images.
edge_detector	/image_raw	/image_edges	Converts ROS Img -> OpenCV -> Grayscale -> Canny -> ROS Img.
image_saver	/image_edges	N/A	Saves the current frame to disk every 5 seconds using a Timer.
🐛 Troubleshooting
Package 'py_image_processor' not found: Make sure you ran colcon build and source install/setup.bash in your current terminal.

ModuleNotFoundError: Ensure your Python file structure inside the src folder is correct (package name folder inside package name folder).

No images saved: Check if the edge_detector is actually receiving data by running ros2 topic echo /image_edges in a separate terminal.