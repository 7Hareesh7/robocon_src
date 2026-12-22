#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys, termios, tty, select

class BaseKeyboardControl(Node):
    def __init__(self):
        super().__init__('r1_base_keyboard_control')
        self.running = True
        self.vel_pub = self.create_publisher(Twist, '/r1/cmd_vel', 10)

    def run_keyboard(self):
        settings = termios.tcgetattr(sys.stdin)
        print("\n" + "="*50)
        print("     R1 BASE MOVEMENT - KEYBOARD CONTROL")
        print("="*50)
        print("\n  Controls:")
        print("  ┌─────────────────────────────────────┐")
        print("  │  W : Forward       S : Backward     │")
        print("  │  A : Turn Left     D : Turn Right   │")
        print("  │  Q : Strafe Left   E : Strafe Right │")
        print("  │  SPACE : Emergency Stop             │")
        print("  └─────────────────────────────────────┘")
        print("\n  Speed: 0.5 m/s linear, 1.0 rad/s angular")
        print("  Press CTRL+C to quit")
        print("="*50 + "\n")
        
        try:
            while self.running:
                tty.setraw(sys.stdin.fileno())
                r, _, _ = select.select([sys.stdin], [], [], 0.1)
                key = sys.stdin.read(1) if r else ''
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
                
                # Create twist message
                t = Twist()
                
                # Movement commands
                if key == 'w':
                    t.linear.x = 0.5
                    print("→ Moving Forward")
                elif key == 's':
                    t.linear.x = -0.5
                    print("→ Moving Backward")
                elif key == 'q':
                    t.linear.y = 0.5
                    print("→ Strafing Left")
                elif key == 'e':
                    t.linear.y = -0.5
                    print("→ Strafing Right")
                elif key == 'a':
                    t.angular.z = 1.0
                    print("→ Turning Left")
                elif key == 'd':
                    t.angular.z = -1.0
                    print("→ Turning Right")
                elif key == ' ':
                    # Stop
                    print("→ STOPPED")
                elif key == '\x03':
                    # Ctrl+C
                    break
                
                # Publish velocity command
                if key in 'wsqead ':
                    self.vel_pub.publish(t)
                    
        except KeyboardInterrupt:
            pass
        finally:
            # Stop the robot
            stop_msg = Twist()
            self.vel_pub.publish(stop_msg)
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
            print("\n\n→ Base control stopped. Robot halted.\n")

def main():
    rclpy.init()
    node = BaseKeyboardControl()
    try:
        node.run_keyboard()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
