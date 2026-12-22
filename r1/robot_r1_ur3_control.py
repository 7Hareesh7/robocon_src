#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
import threading
import tkinter as tk
from tkinter import ttk

class R1ArmGUI:
    def __init__(self, teleop_node):
        self.teleop = teleop_node
        self.root = tk.Tk()
        self.root.title("R1 Arm Control Panel")
        self.root.geometry("500x550")
        
        # Initialize sliders list FIRST (before add_slider is called)
        self.sliders = []
        
        # Title
        title = tk.Label(self.root, text="R1 Robot Arm Control", 
                        font=("Arial", 16, "bold"), bg="#2c3e50", fg="white", pady=10)
        title.pack(fill="x")
        
        # Subtitle
        subtitle = tk.Label(self.root, text="Use xterm window for base movement control", 
                           font=("Arial", 10, "italic"), fg="#7f8c8d", pady=5)
        subtitle.pack()
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Add sliders for arm joints only
        self.add_slider(main_frame, "Scissor Lift", 0.0, 0.5, self.teleop.pub_lift, "m")
        self.add_slider(main_frame, "Shoulder Pan", -3.14, 3.14, self.teleop.pub_s_pan, "rad")
        self.add_slider(main_frame, "Shoulder Lift", -3.14, 3.14, self.teleop.pub_s_lift, "rad")
        self.add_slider(main_frame, "Elbow Joint", -3.14, 3.14, self.teleop.pub_elbow, "rad")
        self.add_slider(main_frame, "Wrist 1", -3.14, 3.14, self.teleop.pub_w1, "rad")
        
        # Reset All button
        reset_frame = ttk.Frame(main_frame)
        reset_frame.pack(fill="x", pady=10)
        ttk.Button(reset_frame, text="Reset All Joints to Zero", 
                  command=self.reset_all).pack()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def add_slider(self, parent, name, min_v, max_v, callback, unit):
        group = ttk.LabelFrame(parent, text=f"{name} ({unit})", padding="10")
        group.pack(fill="x", padx=5, pady=5)
        
        value_label = tk.Label(group, text="0.00", font=("Arial", 10, "bold"))
        value_label.pack()
        
        def on_change(v):
            val = float(v)
            value_label.config(text=f"{val:.2f}")
            callback(val)
        
        s = ttk.Scale(group, from_=min_v, to=max_v, orient=tk.HORIZONTAL, command=on_change)
        s.set(0.0)
        s.pack(fill="x", pady=5)
        
        # Store slider reference
        self.sliders.append((s, callback))
        
        # Individual reset button
        ttk.Button(group, text="Reset to 0", 
                  command=lambda: [s.set(0.0), callback(0.0)]).pack()

    def reset_all(self):
        """Reset all sliders to zero"""
        for slider, callback in self.sliders:
            slider.set(0.0)
            callback(0.0)

    def on_close(self):
        self.teleop.running = False
        self.root.destroy()

class TeleopNode(Node):
    def __init__(self):
        super().__init__('r1_arm_gui_control')
        self.running = True
        self.p_lift = self.create_publisher(Float64, '/model/mobile_manipulator_r1/lift_cmd', 10)
        self.p_span = self.create_publisher(Float64, '/model/mobile_manipulator_r1/shoulder_pan_cmd', 10)
        self.p_slift = self.create_publisher(Float64, '/model/mobile_manipulator_r1/shoulder_lift_cmd', 10)
        self.p_elbow = self.create_publisher(Float64, '/model/mobile_manipulator_r1/elbow_cmd', 10)
        self.p_w1 = self.create_publisher(Float64, '/model/mobile_manipulator_r1/wrist_1_cmd', 10)

    def pub_lift(self, v): self.p_lift.publish(Float64(data=v))
    def pub_s_pan(self, v): self.p_span.publish(Float64(data=v))
    def pub_s_lift(self, v): self.p_slift.publish(Float64(data=v))
    def pub_elbow(self, v): self.p_elbow.publish(Float64(data=v))
    def pub_w1(self, v): self.p_w1.publish(Float64(data=v))

def main():
    rclpy.init()
    node = TeleopNode()
    
    # Spin ROS in background thread
    threading.Thread(target=lambda: rclpy.spin(node), daemon=True).start()
    
    # Run GUI in main thread
    gui = R1ArmGUI(node)
    gui.root.mainloop()
    
    # Cleanup
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
