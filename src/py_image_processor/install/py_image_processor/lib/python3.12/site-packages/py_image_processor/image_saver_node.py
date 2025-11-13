'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:54:36
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-12 23:37:44
FilePath: /py_image_processor/py_image_processor/image_saver_node.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# ~/Desktop/code/ros2_code/camera_test/src/py_image_processor/py_image_processor/image_saver_node.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import os # 用于文件路径操作

# 导入这个新库来查找包路径
from ament_index_python.packages import get_package_share_directory

class ImageSaver(Node):
    """
    订阅 /image_edges 话题，并将接收到的第一张图像保存到工作空间根目录的新文件夹中。
    """
    def __init__(self):
        super().__init__('image_saver')
        
        self.bridge = CvBridge()
        
        # --- 自动查找工作空间路径 START ---
        try:
            # 1. 找到我们包的 "share" 目录的安装路径
            pkg_share_dir = get_package_share_directory('py_image_processor')
            # pkg_share_dir 路径示例: .../camera_test/install/py_image_processor/share/py_image_processor
            
            # 2. 从 share 目录向上导航 (4级)，找到工作空间的根目录
            # (install/pkg/share/pkg -> install/pkg/share -> install/pkg -> install -> camera_test)
            workspace_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(pkg_share_dir))))
            
            # 3. 定义你想要创建的新文件夹的名称
            new_folder_name = "image_captures_folder" # 你可以改成任何你喜欢的名字
            
            # 4. 组合最终路径
            self.save_path_ = os.path.join(workspace_root, new_folder_name)
            
        except Exception as e:
            # 如果查找失败 (例如包名错误)，则退回到主目录
            self.get_logger().error(f"自动查找工作空间路径失败: {e}. 将退回到主目录。")
            self.save_path_ = os.path.join(os.path.expanduser('~'), 'ros2_images_fallback')
        # --- 自动查找工作空间路径 END ---
            
        
        # 检查目录是否存在，如果不存在则创建
        if not os.path.exists(self.save_path_):
            os.makedirs(self.save_path_)
            self.get_logger().info(f'创建目录: {self.save_path_}')
            
        # 4. 创建一个 1.0 秒的定时器，回调函数是 self.save_timer_callback
            save_period = 5.0  # seconds
            self.save_timer = self.create_timer(save_period, self.save_timer_callback)

        self.subscription = self.create_subscription(
            Image,
            '/image_edges', # 订阅边缘检测节点发布的话题
            self.save_callback,
            10)
        
        self.get_logger().info(f'Image Saver 节点已启动，将保存到 {self.save_path_}')

    def save_callback(self, msg):
        # (这个函数无需修改，保持原样)
        
        # 如果已经保存过了，就直接返回
        if self.saved_once_:
            return
            
        self.get_logger().info('收到边缘图像，正在保存...')

        try:
            # 边缘图像是 mono8 格式
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'mono8')
        except CvBridgeError as e:
            self.get_logger().error(f'CvBridge 转换失败: {e}')
            return

        # 定义文件名
        filename = os.path.join(self.save_path_, 'saved_edge_image.png')
        
        try:
            # 6. 使用 OpenCV 保存图像
            cv2.imwrite(filename, cv_image)
            self.get_logger().info(f'图像成功保存到: {filename}')
            # 设置标志为 True
            self.saved_once_ = True
        except Exception as e:
            self.get_logger().error(f'图像保存失败: {e}')


def main(args=None):
    # (main 函数无需修改，保持原样)
    rclpy.init(args=args)
    image_saver = ImageSaver()
    rclpy.spin(image_saver) 
    image_saver.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()