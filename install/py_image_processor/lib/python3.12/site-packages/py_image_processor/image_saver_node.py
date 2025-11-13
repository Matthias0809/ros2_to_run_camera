'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:54:36
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-13 00:05:02
FilePath: /py_image_processor/image_saver_node.py
Description: This is the default configuration. Please set `customMade` and open koroFileHeader to view configuration: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# ~/Desktop/code/ros2_code/camera_test/src/py_image_processor/py_image_processor/image_saver_node.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import os 
from ament_index_python.packages import get_package_share_directory

class ImageSaver(Node):
    """
    Subscribe to /image_edges topic and save images to disk at 0.2Hz frequency (1 image every 5 seconds).
    """
    def __init__(self):
        super().__init__('image_saver')
        
        self.bridge = CvBridge()
        
        # --- Path configuration ---
        try:
            pkg_share_dir = get_package_share_directory('py_image_processor')
            workspace_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(pkg_share_dir))))
            new_folder_name = "image_captures_folder"
            self.save_path_ = os.path.join(workspace_root, new_folder_name)
        except Exception as e:
            self.get_logger().error(f"Failed to auto-detect workspace path: {e}. Falling back to home directory.")
            self.save_path_ = os.path.join(os.path.expanduser('~'), 'ros2_images_fallback')
            
        if not os.path.exists(self.save_path_):
            os.makedirs(self.save_path_)
            self.get_logger().info(f'Created directory: {self.save_path_}')
            
        # --- Critical timer logic ---
        
        # 1. Variable to store the latest image frame
        self.latest_cv_image_ = None 
        
        # 2. Counter for filename
        self.image_count_ = 0

        # 3. Create subscription, callback function is now self.image_callback
        self.subscription = self.create_subscription(
            Image,
            '/image_edges', # Subscribe to topic published by edge detection node
            self.image_callback, # This callback only receives images, does not save
            10)
        
        # 4. Create a 5.0 second timer, callback function is self.save_timer_callback
        save_period = 5.0  # seconds
        self.save_timer = self.create_timer(save_period, self.save_timer_callback)
        
        self.get_logger().info(f'Image Saver started, saving one image every 5 seconds to: {self.save_path_}')

    def image_callback(self, msg):
        """
        [Subscription callback]: When a new image is received, convert it to OpenCV format and store it.
        """
        try:
            # Store the latest image frame in self.latest_cv_image_
            self.latest_cv_image_ = self.bridge.imgmsg_to_cv2(msg, 'mono8')
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge conversion failed: {e}')

    def save_timer_callback(self):
        """
        [Timer callback]: Executed every 5 seconds to save the image.
        """
        # Check if self.latest_cv_image_ has data (prevent attempting to save before receiving the first frame)
        if self.latest_cv_image_ is None:
            self.get_logger().warn('No image received yet, skipping save...')
            return

        # Define a unique filename, for example: edge_image_0000.png, edge_image_0001.png ...
        filename = os.path.join(self.save_path_, f'edge_image_{self.image_count_:04d}.png')
        
        try:
            # Use OpenCV to save the image
            cv2.imwrite(filename, self.latest_cv_image_)
            self.get_logger().info(f'Image successfully saved to: {filename}')
            # Increment the counter
            self.image_count_ += 1
        except Exception as e:
            self.get_logger().error(f'Image save failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    image_saver = ImageSaver()
    rclpy.spin(image_saver) 
    image_saver.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

    