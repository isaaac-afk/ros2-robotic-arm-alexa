from setuptools import find_packages, setup

package_name = 'arduinobot_firmware'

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
    maintainer='isaacg',
    maintainer_email='isaacglenu@gmail.com',
    description='Serial communication between ROS 2 and the Arduino',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'simple_serial_transmitter = arduinobot_firmware.simple_serial_transmitter:main',
            'simple_serial_receiver = arduinobot_firmware.simple_serial_receiver:main',
        ],
    },
)