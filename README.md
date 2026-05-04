# Home-Automation-System
This is a console-based Home Automation System built in Python using Object-Oriented Programming (OOP).
It simulates a smart home environment where users can register, log in, and control different smart devices such as lights, thermostats, and cameras.The system supports both Admin and User roles, allowing different levels of access and control.

Features:
 User registration and login system
 Role-based access (Admin / User)
 Control smart devices (Light, Thermostat, Camera)
 Modify device settings (brightness, temperature, camera angle)
 Toggle devices ON/OFF
 Schedule automated device actions
 Data persistence using JSON file storage
 Fully OOP-based architecture (inheritance + encapsulation)
OOP Concepts Used:
 Inheritance (Device → Light, Thermostat, Camera)
 Encapsulation (private control via Controller class)
 Polymorphism (update_settings method overridden in subclasses)
 Modular design (Controller, Scheduler, User, Main classes)
How to Run Locally:
pip install -r requirements.txt
python main.py
