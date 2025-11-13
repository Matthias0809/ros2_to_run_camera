'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:54:36
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-13 00:05:02
FilePath: /py_image_processor/image_saver_node.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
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
    订阅 /image_edges 话题，并以 0.2Hz (每5秒1张) 的频率将图像保存到磁盘。
    """
    def __init__(self):
        super().__init__('image_saver')
        
        self.bridge = CvBridge()
        
        # --- 路径设置 ---
        try:
            pkg_share_dir = get_package_share_directory('py_image_processor')
            workspace_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(pkg_share_dir))))
            new_folder_name = "image_captures_folder"
            self.save_path_ = os.path.join(workspace_root, new_folder_name)
        except Exception as e:
            self.get_logger().error(f"自动查找工作空间路径失败: {e}. 将退回到主目录。")
            self.save_path_ = os.path.join(os.path.expanduser('~'), 'ros2_images_fallback')
            
        if not os.path.exists(self.save_path_):
            os.makedirs(self.save_path_)
            self.get_logger().info(f'创建目录: {self.save_path_}')
            
        # --- 关键的定时器逻辑 ---
        
        # 1. 用于存储最新图像帧的变量
        self.latest_cv_image_ = None 
        
        # 2. 用于文件名的计数器
        self.image_count_ = 0

        # 3. 创建订阅者，回调函数现在是 self.image_callback
        self.subscription = self.create_subscription(
            Image,
            '/image_edges', # 订阅边缘检测节点发布的话题
            self.image_callback, # 这个回调只接收图像，不保存
            10)
        
        # 4. 创建一个 5.0 秒的定时器，回调函数是 self.save_timer_callback
        save_period = 5.0  # seconds
        self.save_timer = self.create_timer(save_period, self.save_timer_callback)
        
        self.get_logger().info(f'Image Saver 启动，每5秒保存一张图片到: {self.save_path_}')

    def image_callback(self, msg):
        """
        [订阅回调]：当收到新图像时，将其转换为 OpenCV 格式并存储。
        """
        try:
            # 将最新的图像帧存储在 self.latest_cv_image_ 中
            self.latest_cv_image_ = self.bridge.imgmsg_to_cv2(msg, 'mono8')
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge 转换失败: {e}')

    def save_timer_callback(self):
        """
        [定时器回调]：每5秒执行一次，用于保存图像。
        """
        # 检查 self.latest_cv_image_ 是否有数据 (防止在收到第一帧图像前就尝试保存)
        if self.latest_cv_image_ is None:
            self.get_logger().warn('尚未收到图像，跳过保存...')
            return

        # 定义一个唯一的文件名，例如: edge_image_0000.png, edge_image_0001.png ...
        filename = os.path.join(self.save_path_, f'edge_image_{self.image_count_:04d}.png')
        
        try:
            # 使用 OpenCV 保存图像
            cv2.imwrite(filename, self.latest_cv_image_)
            self.get_logger().info(f'图像成功保存到: {filename}')
            # 计数器自增
            self.image_count_ += 1
        except Exception as e:
            self.get_logger().error(f'图像保存失败: {e}')


def main(args=None):
    rclpy.init(args=args)
    image_saver = ImageSaver()
    rclpy.spin(image_saver) 
    image_saver.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()