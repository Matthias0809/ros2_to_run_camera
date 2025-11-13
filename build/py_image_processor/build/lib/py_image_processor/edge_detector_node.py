'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:53:52
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-12 22:54:03
FilePath: /py_image_processor/py_image_processor/edge_detector_node.py
Description: This is the default configuration. Please set `customMade` and open koroFileHeader to view configuration: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# ~/ros2_ws/src/py_image_processor/py_image_processor/edge_detector_node.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image  # Import Image message type
from cv_bridge import CvBridge, CvBridgeError # Import CvBridge
import cv2 # Import OpenCV

class EdgeDetector(Node):

    def __init__(self):
        super().__init__('edge_detector')
        
        # 1. Initialize CvBridge
        self.bridge = CvBridge()

        # 2. Create subscriber
        # (Make sure the topic name '/image_raw' matches the topic published by your v4l2_camera node)
        self.subscription = self.create_subscription(
            Image,
            '/image_raw',  # Subscribe to raw camera image
            self.image_callback,
            10)
        
        # 3. Create publisher
        self.publisher_ = self.create_publisher(
            Image,
            '/image_edges', # Publish edge image
            10)
        
        self.get_logger().info('Edge Detector node started, waiting for images...')

    def image_callback(self, msg):
      
        self.get_logger().info('Received image frame!')
        try:
            # 4. Convert ROS Image message to OpenCV image (BGR8 format)
            # v4l2_camera may output yuv422 by default, cv_bridge can convert it for us
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge conversion failed: {e}')
            return

        # 5. Image processing (OpenCV)
        # 5a. Convert to grayscale image
        gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        # 5b. Perform Canny edge detection
        edges = cv2.Canny(gray_image, 100, 200) # 100 and 200 are thresholds

        try:
            # 6. Convert processed OpenCV image (edge image) back to ROS Image message
            # Canny output is single-channel grayscale image (mono8)
            edge_msg = self.bridge.cv2_to_imgmsg(edges, 'mono8')
            
            # 7. Copy timestamp and frame id from original message
            edge_msg.header = msg.header
            
            # 8. Publish edge image
            self.publisher_.publish(edge_msg)
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge conversion failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    edge_detector = EdgeDetector()
    rclpy.spin(edge_detector)
    edge_detector.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()