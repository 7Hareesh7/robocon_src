#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import PointStamped
from cv_bridge import CvBridge
import cv2
import numpy as np
from ultralytics import YOLO

class SpearHeadDetector(Node):
    def __init__(self):
        super().__init__('Spear_Head_Detection')
        
        # Setup YOLOv12n
        self.model = YOLO('/home/hareesh/robocon/src/r2/launch/spear_detection/runs/detect/weight2/weights/best.pt')
        self.bridge = CvBridge()
        
        # Store the latest depth image
        self.depth_image = None
        
        # Subscribe to RGB image
        self.rgb_subscription = self.create_subscription(
            Image,
            '/rgbd_camera/image',
            self.image_callback,
            10)
        
        # Subscribe to Depth image
        self.depth_subscription = self.create_subscription(
            Image,
            '/rgbd_camera/depth_image',  # Adjust this topic name to match your setup
            self.depth_callback,
            10)
        
        # Publisher for the detection overlay (to see in RViz)
        self.image_publisher = self.create_publisher(Image, '/spear_head_detection/output', 10)
        
        # Publisher for 3D position of spear head (optional)
        self.position_publisher = self.create_publisher(PointStamped, '/spear_head_detection/position', 10)
        
        self.get_logger().info('Spear Head Detector initialized')
    
    def depth_callback(self, msg):
        """Store the latest depth image"""
        try:
            # Depth images are typically 32FC1 (32-bit float, 1 channel)
            # or 16UC1 (16-bit unsigned int, 1 channel)
            if msg.encoding == '32FC1':
                self.depth_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='32FC1')
            elif msg.encoding == '16UC1':
                # Convert to meters (usually in mm)
                self.depth_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1') / 1000.0
            else:
                self.depth_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')
        except Exception as e:
            self.get_logger().error(f'Error processing depth image: {e}')
    
    def get_depth_at_point(self, x, y, window_size=5):
        """
        Get depth value at a specific pixel coordinate with averaging
        
        Args:
            x: X coordinate (column)
            y: Y coordinate (row)
            window_size: Size of window for averaging (to reduce noise)
        
        Returns:
            Depth value in meters, or None if not available
        """
        if self.depth_image is None:
            return None
        
        height, width = self.depth_image.shape
        
        # Ensure coordinates are within bounds
        if x < 0 or x >= width or y < 0 or y >= height:
            return None
        
        # Define window bounds
        half_window = window_size // 2
        y_min = max(0, y - half_window)
        y_max = min(height, y + half_window + 1)
        x_min = max(0, x - half_window)
        x_max = min(width, x + half_window + 1)
        
        # Extract window and filter out invalid values (0, NaN, inf)
        depth_window = self.depth_image[y_min:y_max, x_min:x_max]
        valid_depths = depth_window[(depth_window > 0) & 
                                     np.isfinite(depth_window)]
        
        if len(valid_depths) == 0:
            return None
        
        # Return median (more robust to outliers than mean)
        return np.median(valid_depths)
    
    def image_callback(self, msg):
        # Convert ROS Image to OpenCV format
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        
        # Run YOLO Inference
        results = self.model.predict(cv_image, conf=0.1, verbose=False)
        
        for r in results:
            for box in r.boxes:
                label = self.model.names[int(box.cls[0])]
                
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                
                # Get depth at center point
                depth = self.get_depth_at_point(cx, cy)
                
                if label == "fist":
                    # Professional blue color (BGR format)
                    box_color = (255, 140, 0)
                    
                    # Draw Bounding Box
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    
                    # Display with depth info
                    if depth is not None:
                        text = f"fist: ({cx}, {cy}) D:{depth:.3f}m"
                        self.get_logger().info(f'Fist - Center: ({cx}, {cy}), Depth: {depth:.3f}m')
                    else:
                        text = f"fist: ({cx}, {cy}) D:N/A"
                        self.get_logger().info(f'Fist - Center: ({cx}, {cy}), Depth: N/A')
                    
                    cv2.putText(cv_image, text, (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
                
                elif label == "palm":
                    # Green color
                    box_color = (0, 255, 0)
                    
                    # Draw Bounding Box
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    
                    # Display with depth info
                    if depth is not None:
                        text = f"palm: ({cx}, {cy}) D:{depth:.3f}m"
                        self.get_logger().info(f'Palm - Center: ({cx}, {cy}), Depth: {depth:.3f}m')
                    else:
                        text = f"palm: ({cx}, {cy}) D:N/A"
                        self.get_logger().info(f'Palm - Center: ({cx}, {cy}), Depth: N/A')
                    
                    cv2.putText(cv_image, text, (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
                
                elif label == "spear":
                    # Orange color
                    box_color = (0, 165, 255)
                    
                    # Draw Bounding Box
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    
                    # Display with depth info
                    if depth is not None:
                        text = f"spear: ({cx}, {cy}) D:{depth:.3f}m"
                        self.get_logger().info(f'Spear - Center: ({cx}, {cy}), Depth: {depth:.3f}m')
                        
                        # Publish 3D position (optional)
                        point_msg = PointStamped()
                        point_msg.header.stamp = self.get_clock().now().to_msg()
                        point_msg.header.frame_id = 'rgbd_camera_link'  # Adjust to your camera frame
                        point_msg.point.x = float(depth)  # Forward distance
                        point_msg.point.y = float(-(cx - cv_image.shape[1]/2) * depth / 500)  # Horizontal offset (approximate)
                        point_msg.point.z = float(-(cy - cv_image.shape[0]/2) * depth / 500)  # Vertical offset (approximate)
                        self.position_publisher.publish(point_msg)
                    else:
                        text = f"spear: ({cx}, {cy}) D:N/A"
                        self.get_logger().info(f'Spear - Center: ({cx}, {cy}), Depth: N/A')
                    
                    cv2.putText(cv_image, text, (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
        
        # Publish the annotated image back to ROS
        out_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
        self.image_publisher.publish(out_msg)
        
        # Optional: Display in separate window (local viewing)
        cv2.imshow("Spear_head_Detection", cv_image)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = SpearHeadDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
