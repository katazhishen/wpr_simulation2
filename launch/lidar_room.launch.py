#!/usr/bin/env python3
#
# Copyright 2023 6-robot.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# 新增（非上游文件）：房间世界 + 带激光雷达 WPB 小车的一体化 launch。
# 一条命令启动「房间世界 + 带激光雷达的 WPB 小车」：
#   ros2 launch wpr_simulation2 lidar_room.launch.py
# 等价于手动跑：
#   ros2 launch wpr_simulation2 world.launch.py
#   ros2 launch wpr_simulation2 spawn_wpb_lidar.launch.py
# 可传参数：pose_x / pose_y / pose_theta 指定小车初始位姿，delay 指定等待世界加载的秒数。

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    launch_file_dir = os.path.join(get_package_share_directory('wpr_simulation2'), 'launch')

    pose_x = LaunchConfiguration('pose_x', default='0.0')
    pose_y = LaunchConfiguration('pose_y', default='0.0')
    pose_theta = LaunchConfiguration('pose_theta', default='0.0')
    delay = LaunchConfiguration('delay', default='6.0')

    # 1) 房间世界（robocup_home.world）
    world_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'world.launch.py')
        )
    )

    # 2) 带激光雷达的小车（wpb_home_lidar.model，会发布 /scan）
    #    世界加载需要几秒，延迟后再 spawn，避免 /spawn_entity 服务还没起来
    spawn_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(launch_file_dir, 'spawn_wpb_lidar.launch.py')
        ),
        launch_arguments={
            'pose_x': pose_x,
            'pose_y': pose_y,
            'pose_theta': pose_theta
        }.items()
    )

    ld = LaunchDescription()

    ld.add_action(DeclareLaunchArgument(
        'pose_x', default_value='0.0', description='小车初始 x 坐标（米）'))
    ld.add_action(DeclareLaunchArgument(
        'pose_y', default_value='0.0', description='小车初始 y 坐标（米）'))
    ld.add_action(DeclareLaunchArgument(
        'pose_theta', default_value='0.0', description='小车初始朝向（弧度）'))
    ld.add_action(DeclareLaunchArgument(
        'delay', default_value='6.0', description='等待世界加载的秒数'))

    ld.add_action(world_cmd)
    ld.add_action(TimerAction(period=delay, actions=[spawn_cmd]))

    return ld
