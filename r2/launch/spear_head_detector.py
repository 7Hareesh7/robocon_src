import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO

class SpearHeadDetector(Node):
    def __init__(self):
        super().__init__('Spear_Head_Detection')
        
        # 1. Setup YOLOv12n
        self.model = YOLO('/home/hareesh/robocon/src/r2/launch/spear_detection/runs/detect/weight2/weights/best.pt')
        self.bridge = CvBridge()
        
        # 2. Subscribe to Gazebo Camera (adjust topic name if needed)
        self.subscription = self.create_subscription(
            Image,
            '/rgbd_camera/image',  # Change this to your actual topic from ros_gz_bridge
            self.image_callback,
            10)
        
        # 3. Publisher for the detection overlay (to see in RViz)
        self.publisher = self.create_publisher(Image, '/spear_head_detection/output', 10)
    
    def image_callback(self, msg):
        # Convert ROS Image to OpenCV format
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        
        # Run YOLO Inference
        results = self.model.predict(cv_image, conf=0.1, verbose=False)
        
        for r in results:
            for box in r.boxes:
                label = self.model.names[int(box.cls[0])]
                
                if label == "fist":
                    # Get coordinates
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                    
                    # Professional blue color (BGR format)
                    box_color = (255, 140, 0)  # Professional blue
                    
                    # Draw Bounding Box with reduced thickness (1 instead of 2)
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    cv2.putText(cv_image, f"fist: {cx}, {cy}", (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
                    
                    self.get_logger().info(f'Center: {cx}, {cy}')
                
                elif label == "palm":  # Replace with your second class name
                    # Get coordinates
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                    
                    # Different color for second class (e.g., green)
                    box_color = (0, 255, 0)  # Green
                    
                    # Draw Bounding Box with reduced thickness
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    cv2.putText(cv_image, f"palm: {cx}, {cy}", (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
                    
                    self.get_logger().info(f'Center: {cx}, {cy}')
                
                elif label == "spear":  # Replace with your third class name
                    # Get coordinates
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                    
                    # Different color for third class (e.g., orange)
                    box_color = (0, 165, 255)  # Orange
                    
                    # Draw Bounding Box with reduced thickness
                    cv2.rectangle(cv_image, (int(x1), int(y1)), (int(x2), int(y2)), box_color, 1)
                    cv2.circle(cv_image, (cx, cy), 5, (0, 0, 255), -1)
                    cv2.putText(cv_image, f"spear: {cx}, {cy}", (cx, cy - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)
                    
                    self.get_logger().info(f'Center: {cx}, {cy}')
        
        # Publish the annotated image back to ROS
        out_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
        self.publisher.publish(out_msg)
        
        # Optional: Separate Window (Local viewing)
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