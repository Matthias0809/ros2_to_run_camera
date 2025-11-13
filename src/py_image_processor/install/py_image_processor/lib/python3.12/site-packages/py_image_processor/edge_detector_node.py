'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:53:52
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-12 22:54:03
FilePath: /py_image_processor/py_image_processor/edge_detector_node.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# ~/ros2_ws/src/py_image_processor/py_image_processor/edge_detector_node.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image  # 导入 Image 消息类型
from cv_bridge import CvBridge, CvBridgeError # 导入 CvBridge
import cv2 # 导入 OpenCV

class EdgeDetector(Node):
    """
    订阅 /image_raw 话题，执行Canny边缘检测，并将结果发布到 /image_edges
    """
    def __init__(self):
        super().__init__('edge_detector')
        
        # 1. 初始化 CvBridge
        self.bridge = CvBridge()

        # 2. 创建订阅者
        # (确保话题名称 '/image_raw' 与你的 v4l2_camera 节点发布的话题匹配)
        self.subscription = self.create_subscription(
            Image,
            '/image_raw',  # 订阅摄像头原始图像
            self.image_callback,
            10)
        
        # 3. 创建发布者
        self.publisher_ = self.create_publisher(
            Image,
            '/image_edges', # 发布边缘图像
            10)
        
        self.get_logger().info('Edge Detector 节点已启动，等待图像...')

    def image_callback(self, msg):
        """
        订阅者的回调函数。
        """
        self.get_logger().info('收到图像帧!')
        try:
            # 4. 将 ROS Image 消息转换为 OpenCV 图像 (BGR8 格式)
            # v4l2_camera 默认可能输出 yuv422，cv_bridge 可以帮我们转换
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge 转换失败: {e}')
            return

        # 5. 图像处理 (OpenCV)
        # 5a. 转换为灰度图
        gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        # 5b. 执行 Canny 边缘检测
        edges = cv2.Canny(gray_image, 100, 200) # 100 和 200 是阈值

        try:
            # 6. 将处理后的 OpenCV 图像 (边缘图) 转换回 ROS Image 消息
            # Canny 的输出是单通道灰度图 (mono8)
            edge_msg = self.bridge.cv2_to_imgmsg(edges, 'mono8')
            
            # 7. 复制原始消息的时间戳和坐标系
            edge_msg.header = msg.header
            
            # 8. 发布边缘图像
            self.publisher_.publish(edge_msg)
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge 转换失败: {e}')


def main(args=None):
    rclpy.init(args=args)
    edge_detector = EdgeDetector()
    rclpy.spin(edge_detector)
    edge_detector.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()