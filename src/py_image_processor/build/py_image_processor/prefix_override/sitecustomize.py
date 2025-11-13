import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/matthias/Desktop/code/ros2_code/camera_test/src/py_image_processor/install/py_image_processor'
