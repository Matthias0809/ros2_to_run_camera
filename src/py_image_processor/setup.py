'''
Author: matthias matthias0809@outlook.com
Date: 2025-11-12 22:52:58
LastEditors: matthias matthias0809@outlook.com
LastEditTime: 2025-11-12 22:58:42
FilePath: /py_image_processor/setup.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
from setuptools import find_packages, setup

package_name = 'py_image_processor'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='matthias',
    maintainer_email='matthias0809@outlook.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
          'edge_detector = py_image_processor.edge_detector_node:main',
          'image_saver = py_image_processor.image_saver_node:main',  
        ],
    },
)
