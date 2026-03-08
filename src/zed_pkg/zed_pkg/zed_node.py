import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import pyzed.sl as sl
import datetime
import os
import cv2

class ZedNode(Node):
    def __init__(self):
        super().__init__('zed_node')
        self.pub_left = self.create_publisher(Image, 'left/image_raw', 10)
        self.pub_right = self.create_publisher(Image, 'right/image_raw', 10)
        self.bridge = CvBridge()

        self.declare_parameter('serial_number', 0)
        serial = self.get_parameter('serial_number').value

        self.zed = sl.Camera()
        init_params = sl.InitParameters()
        init_params.camera_resolution = sl.RESOLUTION.HD1080
        init_params.camera_fps = 30
        self.get_logger().info(f'Serial number: {serial}')
        if serial != 0:
            init_params.set_from_serial_number(serial)
        if self.zed.open(init_params) != sl.ERROR_CODE.SUCCESS:
            self.get_logger().error('Failed to open ZED camera')
            return
        zed_serial_number = self.zed.get_camera_information().serial_number
        self.get_logger().info(f'ZED camera opened successfully with serial number: {zed_serial_number}')
        self.left_image = sl.Mat()
        self.right_image = sl.Mat()
        self.timer = self.create_timer(1.0 / 30.0, self.timer_callback)

    def timer_callback(self):
        if self.zed.grab() == sl.ERROR_CODE.SUCCESS:
            self.zed.retrieve_image(self.left_image, sl.VIEW.LEFT)
            self.zed.retrieve_image(self.right_image, sl.VIEW.RIGHT)
             # Convert to ROS Image messages
            left_cv = self.left_image.get_data()[:, :, :3]
            right_cv = self.right_image.get_data()[:, :, :3]

            left_msg = self.bridge.cv2_to_imgmsg(
                self.left_image.get_data()[:, :, :3], encoding='bgr8')
            left_msg.header.stamp = self.get_clock().now().to_msg()
            left_msg.header.frame_id = 'zed_left_camera'
            self.pub_left.publish(left_msg)

            right_msg = self.bridge.cv2_to_imgmsg(
                self.right_image.get_data()[:, :, :3], encoding='bgr8')
            right_msg.header.stamp = self.get_clock().now().to_msg()
            right_msg.header.frame_id = 'zed_right_camera'
            self.pub_right.publish(right_msg)
            
            # timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            # save_dir = "saved_images"
            # os.makedirs(save_dir, exist_ok=True)

            # left_filename = os.path.join(save_dir, f"left_{timestamp}.png")
            # right_filename = os.path.join(save_dir, f"right_{timestamp}.png")

            # cv2.imwrite(left_filename, left_cv)
            # cv2.imwrite(right_filename, right_cv)

            # self.get_logger().info(f"Saved images: {left_filename}, {right_filename}")

def main():
    rclpy.init()
    node = ZedNode()
    rclpy.spin(node)
    node.zed.close()
    rclpy.shutdown()

if __name__ == '__main__':
    main()