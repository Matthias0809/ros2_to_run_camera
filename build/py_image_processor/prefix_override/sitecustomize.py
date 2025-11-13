import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/matthias/Desktop/code/ros2_code/ros2_to_run_camera/install/py_image_processor'
