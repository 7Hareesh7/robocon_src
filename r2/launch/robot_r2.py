#!/usr/bin/env python3

"""
R2 Robot GUI Control Panel
Tkinter-based GUI for controlling the robot arm and flippers
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Bool
from geometry_msgs.msg import Twist
import tkinter as tk
from tkinter import ttk
import threading
import math


class R2ControlGUI(Node):
    def __init__(self):
        super().__init__('r2_gui_control')
        
        # Publishers for arm joints
        self.pub_shoulder_pan = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/shoulder_pan_cmd', 10)
        self.pub_shoulder_lift = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/shoulder_lift_cmd', 10)
        self.pub_elbow = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/elbow_cmd', 10)
        self.pub_wrist = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/wrist_cmd', 10)
        
        # Publisher for Vacuum
        self.vacuum_pub = self.create_publisher(
            Bool, '/model/tracked_manipulator_r2/vacuum/enable', 10)
        
        # Publishers for flippers (both together)
        self.pub_flipper_left = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/rear_left_flipper_cmd', 10)
        self.pub_flipper_right = self.create_publisher(
            Float64, '/model/tracked_manipulator_r2/rear_right_flipper_cmd', 10)
        
        # Current joint positions
        self.shoulder_pan_pos = 0.0
        self.shoulder_lift_pos = 0.0
        self.elbow_pos = 0.0
        self.wrist_pos = 0.0
        self.flipper_pos = 0.0
        
        # Joint limits (from URDF)
        self.limits = {
            'shoulder_pan': (-3.14, 3.14),
            'shoulder_lift': (-3.14, 3.14),
            'elbow': (-3.14, 3.14),
            'wrist': (-3.14, 3.14),
            'flipper': (-3.14, 3.14)  
        }
        
        # Create GUI
        self.create_gui()
        
        self.get_logger().info('R2 Control GUI started')
    
    def create_gui(self):
        """Create the Tkinter GUI"""
        self.root = tk.Tk()
        self.root.title("R2 Robot Control Panel")
        self.root.geometry("800x800")
        self.root.configure(bg='#2b2b2b')
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#2b2b2b', foreground='white', font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('TButton', font=('Arial', 10))
        style.configure('TScale', background='#2b2b2b')
        
        # Main title
        title = ttk.Label(self.root, text="R2 TRACKED MANIPULATOR CONTROL", 
                         style='Title.TLabel')
        title.pack(pady=10)
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # ============ ARM CONTROL SECTION ============
        arm_frame = tk.LabelFrame(main_frame, text="ARM CONTROL", 
                                  bg='#3b3b3b', fg='white', 
                                  font=('Arial', 12, 'bold'), padx=10, pady=10)
        arm_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_joint_control(arm_frame, "Shoulder Pan", self.shoulder_pan_pos, self.limits['shoulder_pan'], self.on_shoulder_pan_change, row=0)
        self.create_joint_control(arm_frame, "Shoulder Lift", self.shoulder_lift_pos, self.limits['shoulder_lift'], self.on_shoulder_lift_change, row=1)
        self.create_joint_control(arm_frame, "Elbow", self.elbow_pos, self.limits['elbow'], self.on_elbow_change, row=2)
        self.create_joint_control(arm_frame, "Wrist", self.wrist_pos, self.limits['wrist'], self.on_wrist_change, row=3)
        
        # ============ VACUUM CONTROL SECTION ============
        vacuum_frame = tk.LabelFrame(main_frame, text="VACUUM CONTROL", 
                                     bg='#3b3b3b', fg='white', 
                                     font=('Arial', 12, 'bold'), padx=10, pady=10)
        vacuum_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(vacuum_frame, text="VACUUM ON", command=self.activate_vacuum, 
                  bg='green', fg='white', width=20, height=2).pack(side=tk.LEFT, padx=20, pady=10)
        tk.Button(vacuum_frame, text="VACUUM OFF", command=self.deactivate_vacuum, 
                  bg='red', fg='white', width=20, height=2).pack(side=tk.RIGHT, padx=20, pady=10)

        # ============ FLIPPER CONTROL SECTION ============
        flipper_frame = tk.LabelFrame(main_frame, text="FLIPPER CONTROL (Both Together)", 
                                      bg='#3b3b3b', fg='white', 
                                      font=('Arial', 12, 'bold'), padx=10, pady=10)
        flipper_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_joint_control(flipper_frame, "Flippers", self.flipper_pos, self.limits['flipper'], self.on_flipper_change, row=0)
        
        # ============ PRESET POSITIONS ============
        preset_frame = tk.LabelFrame(main_frame, text="PRESET POSITIONS", 
                                     bg='#3b3b3b', fg='white', 
                                     font=('Arial', 12, 'bold'), padx=10, pady=10)
        preset_frame.pack(fill=tk.BOTH, pady=5)
        
        btn_frame = tk.Frame(preset_frame, bg='#3b3b3b')
        btn_frame.pack()
        
        presets = [
            ("Home", self.preset_home),
            ("Ready", self.preset_ready),
            ("Reach Forward", self.preset_reach_forward),
            ("Reach High", self.preset_reach_high),
            ("Flippers Up", self.preset_flippers_up),
            ("Flippers Down", self.preset_flippers_down),
        ]
        
        for i, (name, command) in enumerate(presets):
            btn = tk.Button(btn_frame, text=name, command=command,
                           bg='#4a4a4a', fg='white', font=('Arial', 10),
                           width=15, height=2, relief=tk.RAISED, bd=2)
            btn.grid(row=i//3, column=i%3, padx=5, pady=5)
        
        # ============ STATUS ============
        status_frame = tk.Frame(main_frame, bg='#2b2b2b')
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="Ready to control", style='TLabel')
        self.status_label.pack()
        
        # Emergency stop
        stop_btn = tk.Button(self.root, text="EMERGENCY STOP", 
                            command=self.emergency_stop,
                            bg='#cc0000', fg='white', 
                            font=('Arial', 12, 'bold'),
                            width=20, height=2)
        stop_btn.pack(pady=10)
    
    def create_joint_control(self, parent, name, initial_value, limits, callback, row):
        """Create a joint control slider"""
        frame = tk.Frame(parent, bg='#3b3b3b')
        frame.grid(row=row, column=0, sticky='ew', pady=5)
        parent.grid_columnconfigure(0, weight=1)
        
        label = ttk.Label(frame, text=f"{name}:", width=15, anchor='w')
        label.grid(row=0, column=0, padx=5, sticky='w')
        
        value_var = tk.StringVar(value=f"{initial_value:.2f} rad ({math.degrees(initial_value):.1f}°)")
        value_label = ttk.Label(frame, textvariable=value_var, width=20, anchor='e')
        value_label.grid(row=0, column=1, padx=5)
        
        slider = tk.Scale(frame, from_=limits[0], to=limits[1], 
                         resolution=0.01, orient=tk.HORIZONTAL,
                         bg='#4a4a4a', fg='white', 
                         troughcolor='#5a5a5a',
                         highlightthickness=0,
                         command=lambda val: self.slider_callback(val, value_var, callback))
        slider.set(initial_value)
        slider.grid(row=0, column=2, sticky='ew', padx=5)
        frame.grid_columnconfigure(2, weight=1)
        
        btn_frame = tk.Frame(frame, bg='#3b3b3b')
        btn_frame.grid(row=0, column=3, padx=5)
        
        tk.Button(btn_frame, text="--", command=lambda: self.adjust_slider(slider, -0.2), bg='#4a4a4a', fg='white', width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="-", command=lambda: self.adjust_slider(slider, -0.05), bg='#4a4a4a', fg='white', width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="0", command=lambda: slider.set(0.0), bg='#4a4a4a', fg='white', width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="+", command=lambda: self.adjust_slider(slider, 0.05), bg='#4a4a4a', fg='white', width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="++", command=lambda: self.adjust_slider(slider, 0.2), bg='#4a4a4a', fg='white', width=3).pack(side=tk.LEFT, padx=2)

    def slider_callback(self, value, value_var, callback):
        val = float(value)
        value_var.set(f"{val:.2f} rad ({math.degrees(val):.1f}°)")
        callback(val)
     	
    def activate_vacuum(self):
        msg = Bool()
        msg.data = True
        self.vacuum_pub.publish(msg)
        self.update_status("Vacuum: ON")

    def deactivate_vacuum(self):
        msg = Bool()
        msg.data = False
        self.vacuum_pub.publish(msg)
        self.update_status("Vacuum: OFF")

    def adjust_slider(self, slider, delta):
        current = slider.get()
        slider.set(current + delta)
    
    def on_shoulder_pan_change(self, value):
        self.shoulder_pan_pos = float(value)
        msg = Float64()
        msg.data = self.shoulder_pan_pos
        self.pub_shoulder_pan.publish(msg)
    
    def on_shoulder_lift_change(self, value):
        self.shoulder_lift_pos = float(value)
        msg = Float64()
        msg.data = self.shoulder_lift_pos
        self.pub_shoulder_lift.publish(msg)
    
    def on_elbow_change(self, value):
        self.elbow_pos = float(value)
        msg = Float64()
        msg.data = self.elbow_pos
        self.pub_elbow.publish(msg)
    
    def on_wrist_change(self, value):
        self.wrist_pos = float(value)
        msg = Float64()
        msg.data = self.wrist_pos
        self.pub_wrist.publish(msg)
    
    def on_flipper_change(self, value):
        self.flipper_pos = float(value)
        msg = Float64()
        msg.data = self.flipper_pos
        self.pub_flipper_left.publish(msg)
        self.pub_flipper_right.publish(msg)
    
    def preset_home(self):
        self.set_all_joints(0.0, 0.0, 0.0, 0.0, 0.0)
        self.update_status("Preset: HOME position")
    
    def preset_ready(self):
        self.set_all_joints(0.0, 0.5, -0.8, 0.3, 0.0)
        self.update_status("Preset: READY position")
    
    def preset_reach_forward(self):
        self.set_all_joints(0.0, 0.3, -1.2, 0.0, 0.0)
        self.update_status("Preset: REACH FORWARD")
    
    def preset_reach_high(self):
        self.set_all_joints(0.0, 1.2, -0.5, 0.0, 0.0)
        self.update_status("Preset: REACH HIGH")
    
    def preset_flippers_up(self):
        msg = Float64()
        msg.data = 0.785
        self.pub_flipper_left.publish(msg)
        self.pub_flipper_right.publish(msg)
        self.flipper_pos = 0.785
        self.update_status("Preset: FLIPPERS UP")
    
    def preset_flippers_down(self):
        msg = Float64()
        msg.data = -0.785
        self.pub_flipper_left.publish(msg)
        self.pub_flipper_right.publish(msg)
        self.flipper_pos = -0.785
        self.update_status("Preset: FLIPPERS DOWN")
    
    def set_all_joints(self, pan, lift, elbow, wrist, flipper):
        msg_pan = Float64(); msg_pan.data = pan
        self.pub_shoulder_pan.publish(msg_pan)
        msg_lift = Float64(); msg_lift.data = lift
        self.pub_shoulder_lift.publish(msg_lift)
        msg_elbow = Float64(); msg_elbow.data = elbow
        self.pub_elbow.publish(msg_elbow)
        msg_wrist = Float64(); msg_wrist.data = wrist
        self.pub_wrist.publish(msg_wrist)
        msg_flipper = Float64(); msg_flipper.data = flipper
        self.pub_flipper_left.publish(msg_flipper)
        self.pub_flipper_right.publish(msg_flipper)
        
        self.shoulder_pan_pos = pan
        self.shoulder_lift_pos = lift
        self.elbow_pos = elbow
        self.wrist_pos = wrist
        self.flipper_pos = flipper
    
    def emergency_stop(self):
        self.preset_home()
        self.deactivate_vacuum()
        self.update_status("EMERGENCY STOP - Returned to HOME")
    
    def update_status(self, message):
        self.status_label.config(text=message)
        self.get_logger().info(message)
    
    def spin_gui(self):
        self.root.mainloop()


def main(args=None):
    rclpy.init(args=args)
    gui_node = R2ControlGUI()
    spin_thread = threading.Thread(target=rclpy.spin, args=(gui_node,), daemon=True)
    spin_thread.start()
    
    try:
        gui_node.spin_gui()
    except KeyboardInterrupt:
        pass
    finally:
        gui_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
