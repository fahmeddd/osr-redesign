from glob import glob
from setuptools import setup

name = 'osr_playground'
setup(
    name=name,
    version='0.1.0',
    packages=[name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + name]),
        ('share/' + name, ['package.xml']),
        ('share/' + name + '/launch', glob('launch/*.py')),
        ('share/' + name + '/urdf', glob('urdf/*')),
        ('share/' + name + '/rviz', glob('rviz/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Fahim Ahmed',
    maintainer_email='9075373+fahmeddd@users.noreply.github.com',
    description="Drive JPL's Open Source Rover software with no hardware.",
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'virtual_board = osr_playground.virtual_board:main',
        'joint_relay = osr_playground.joint_relay:main',
        'scrape = osr_playground.scrape:main',
        'drive_square = osr_playground.drive_square:main',
    ]},
)
