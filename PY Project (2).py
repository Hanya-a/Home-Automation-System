import json
import os
from datetime import datetime


DATA_FILE = "home_data.json"



# ==================================================
# 1. Main Class
# This class starts the program and shows the menus.
# ==================================================
class Main:
    def __init__(self):
        self.controller = Controller()

    def start(self):
        while True:
            print("\n===== HOME AUTOMATION SYSTEM =====")
            print("1. Register")
            print("2. Login")
            print("3. Exit")

            choice = input("Choose: ").strip()

            if choice == "1":
                self.controller.register_user()

            elif choice == "2":
                user = self.controller.login_user()

                if user:
                    if user.access_level == "Admin":
                        self.admin_menu(user)
                    else:
                        self.user_menu(user)

            elif choice == "3":
                self.controller.save_data()
                print("Data saved. Goodbye.")
                break

            else:
                print("Invalid choice. Please choose 1, 2, or 3.")

    def admin_menu(self, user):
        while True:
            print("\n===== ADMIN MENU =====")
            print("1. Add Device")
            print("2. Remove Device")
            print("3. Show Devices")
            print("4. Modify Device Settings")
            print("5. Toggle Device ON/OFF")
            print("6. Schedule Event")
            print("7. Show Scheduled Events")
            print("8. Execute Scheduled Events")
            print("9. Logout")

            choice = input("Choose: ").strip()

            if choice == "1":
                print(user.send_command("Add device"))
                self.controller.add_device()

            elif choice == "2":
                print(user.send_command("Remove device"))
                self.controller.remove_device()

            elif choice == "3":
                print(user.send_command("Show devices"))
                self.controller.show_devices()

            elif choice == "4":
                print(user.send_command("Modify device settings"))
                self.controller.modify_device()

            elif choice == "5":
                print(user.send_command("Toggle device ON/OFF"))
                self.controller.toggle_device()

            elif choice == "6":
                print(user.send_command("Schedule event"))
                self.controller.schedule_event()

            elif choice == "7":
                print(user.send_command("Show scheduled events"))
                self.controller.show_tasks()

            elif choice == "8":
                print(user.send_command("Execute scheduled events"))
                self.controller.scheduler.execute_tasks(self.controller)
                self.controller.save_data()

            elif choice == "9":
                print("Logged out.")
                break

            else:
                print("Invalid choice.")

    def user_menu(self, user):
        while True:
            print("\n===== USER MENU =====")
            print("1. Show Devices")
            print("2. Modify Device Settings")
            print("3. Toggle Device ON/OFF")
            print("4. Logout")

            choice = input("Choose: ").strip()

            if choice == "1":
                print(user.send_command("Show devices"))
                self.controller.show_devices()

            elif choice == "2":
                print(user.send_command("Modify device settings"))
                self.controller.modify_device()

            elif choice == "3":
                print(user.send_command("Toggle device ON/OFF"))
                self.controller.toggle_device()

            elif choice == "4":
                print("Logged out.")
                break

            else:
                print("Invalid choice.")


# ==================================================
# 2. Device Class
# This is the parent class for all devices.
# ==================================================
class Device:
    def __init__(self, device_id, status, device_type, location):
        self.device_id = device_id
        self.status = status
        self.device_type = device_type
        self.location = location

    # Changes status from ON to OFF or OFF to ON
    def toggle_status(self):
        if self.status == "ON":
            self.status = "OFF"
        else:
            self.status = "ON"

    # This method is overridden by child classes
    def update_settings(self, settings):
        return "No settings available for this device."

    # Converts object data into dictionary for JSON saving
    def to_dict(self):
        return self.__dict__


# ==================================================
# 3. Light Class
# Child class that inherits from Device.
# ==================================================
class Light(Device):
    def __init__(self, device_id, status, location, brightness):
        super().__init__(device_id, status, "Light", location)
        self.brightness = brightness

    def adjust_brightness(self, level):
        self.brightness = level

    def update_settings(self, settings):
        if not isinstance(settings, dict):
            return "Settings must be a dictionary."

        if "brightness" not in settings:
            return "Brightness setting is missing."

        brightness = settings["brightness"]

        if not isinstance(brightness, int):
            return "Brightness must be a whole number."

        if brightness < 0 or brightness > 100:
            return "Brightness must be between 0 and 100."

        self.adjust_brightness(brightness)
        return "Brightness updated successfully."


# ==================================================
# 4. Thermostat Class
# Child class that inherits from Device.
# Temperature is in Celsius.
# ==================================================
class Thermostat(Device):
    # Constructor for Thermostat, takes device_id, status, location, and temperature
    def __init__(self, device_id, status, location, temperature):
        # Call the parent Device constructor, passing "Thermostat" as the device_type
        super().__init__(device_id, status, "Thermostat", location)
        # Store the thermostat's temperature value in Celsius
        self.temperature = temperature

    # Sets the thermostat's temperature to a new value
    def set_temperature(self, temp):
        # Update the temperature attribute with the new value
        self.temperature = temp

    # Overrides the parent update_settings method to handle thermostat-specific settings
    def update_settings(self, settings):
        # Check that the settings argument is a dictionary
        if not isinstance(settings, dict):
            return "Settings must be a dictionary."

        # Check that the dictionary contains the "temperature" key
        if "temperature" not in settings:
            return "Temperature setting is missing."

        # Extract the temperature value from the settings dictionary
        temperature = settings["temperature"]

        # Validate that the temperature is a number (int or float)
        if not isinstance(temperature, (int, float)):
            return "Temperature must be a number."

        # Validate that the temperature is within the allowed range (16–30°C)
        if temperature < 16 or temperature > 30:
            return "Temperature must be between 16°C and 30°C."

        # Apply the new temperature using the set_temperature method
        self.set_temperature(temperature)
        # Return a success message
        return "Temperature updated successfully in Celsius."


# ==================================================
# 5. Camera Class
# Child class that inherits from Device.
# ==================================================
class Camera(Device):
    def __init__(self, device_id, status, location, angle):
        super().__init__(device_id, status, "Camera", location)
        self.angle = angle

    def adjust_angle(self, new_angle):
        self.angle = new_angle

    def update_settings(self, settings):
        if not isinstance(settings, dict):
            return "Settings must be a dictionary."

        if "angle" not in settings:
            return "Angle setting is missing."

        angle = settings["angle"]

        if not isinstance(angle, int):
            return "Angle must be a whole number."

        if angle < 0 or angle > 360:
            return "Angle must be between 0 and 360."

        self.adjust_angle(angle)
        return "Camera angle updated successfully."


# ==================================================
# 6. User Class
# Represents a system user.
# User can be Admin or User.
# ==================================================
class User:
    # Constructor for User, takes user_id, name, password, and access_level
    def __init__(self, user_id, name, password, access_level):
        # Store the unique numeric ID for this user
        self.user_id = user_id
        # Store the user's display name
        self.name = name
        # Store the user's 6-digit password
        self.password = password
        # Store the access level, either "Admin" or "User"
        self.access_level = access_level

    # Checks if entered password matches the saved password
    def authenticate(self, password):
        # Compare the given password with the stored password and return True or False
        return self.password == password

    # Represents sending a command to the system
    def send_command(self, command):
        # Return a formatted string showing who sent the command
        return f"{self.name} sent command: {command}"

    # Converts the User object into a dictionary for JSON saving
    def to_dict(self):
        # Return all attributes as a dictionary using the built-in __dict__ property
        return self.__dict__


# ==================================================
# 7. Scheduler Class
# Stores and executes scheduled tasks.
# ==================================================
class Scheduler:
    def __init__(self):
        self.scheduled_tasks = []

    def add_task(self, task):
        self.scheduled_tasks.append(task)

    def remove_task(self, task_id):
        for task in self.scheduled_tasks:
            if task["task_id"] == task_id:
                self.scheduled_tasks.remove(task)
                return "Task removed successfully."

        return "Task not found."

    # Executes tasks if the current time matches the task time
    def execute_tasks(self, controller):
        current_time = datetime.now().strftime("%H:%M")
        executed_any = False

        for task in self.scheduled_tasks:
            if task["time"] == current_time and task["done"] is False:
                device = controller.find_device(task["device_id"])

                if device:
                    result = device.update_settings(task["settings"])
                    task["done"] = True
                    executed_any = True
                    print(f"Executed task {task['task_id']}: {result}")

        if not executed_any:
            print("No scheduled tasks to execute now.")

    def to_list(self):
        return self.scheduled_tasks


# ==================================================
# 8. Controller Class
# Controls users, devices, scheduler, and JSON data.
# ==================================================
class Controller:
    def __init__(self):
        self.devices = []
        self.users = []
        self.scheduler = Scheduler()
        self.load_data()

    # Saves all devices, users, and tasks to JSON file
    def save_data(self):
        # Build a dictionary containing all the system data to be saved
        data = {
            # Convert each Device object into a dictionary using to_dict()
            "devices": [device.to_dict() for device in self.devices],
            # Convert each User object into a dictionary using to_dict()
            "users": [user.to_dict() for user in self.users],
            # Get the list of scheduled tasks from the Scheduler
            "tasks": self.scheduler.to_list()
        }

        # Open the JSON file in write mode (creates the file if it doesn't exist)
        with open(DATA_FILE, "w") as file:
            # Write the data dictionary to the file as formatted JSON with 4-space indentation
            json.dump(data, file, indent=4)

    # Loads saved data from JSON file
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return

        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        for item in data.get("devices", []):
            if item["device_type"] == "Light":
                device = Light(
                    item["device_id"],
                    item["status"],
                    item["location"],
                    item["brightness"]
                )

            elif item["device_type"] == "Thermostat":
                device = Thermostat(
                    item["device_id"],
                    item["status"],
                    item["location"],
                    item["temperature"]
                )

            elif item["device_type"] == "Camera":
                device = Camera(
                    item["device_id"],
                    item["status"],
                    item["location"],
                    item["angle"]
                )

            else:
                continue

            self.devices.append(device)

        for item in data.get("users", []):
            user = User(
                item["user_id"],
                item["name"],
                item["password"],
                item["access_level"]
            )
            self.users.append(user)

        self.scheduler.scheduled_tasks = data.get("tasks", [])

    # Makes sure text input is not empty
    def input_not_empty(self, message):
        while True:
            value = input(message).strip()

            if value != "":
                return value

            print("Input cannot be empty.")

    # Gets a valid integer input
    def input_int(self, message, minimum=None, maximum=None):
        while True:
            try:
                value = int(input(message).strip())

                if minimum is not None and value < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue

                if maximum is not None and value > maximum:
                    print(f"Value must be at most {maximum}.")
                    continue

                return value

            except ValueError:
                print("Please enter a valid whole number.")

    # Gets a valid float input
    def input_float(self, message, minimum=None, maximum=None):
        while True:
            try:
                value = float(input(message).strip())

                if minimum is not None and value < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue

                if maximum is not None and value > maximum:
                    print(f"Value must be at most {maximum}.")
                    continue

                return value

            except ValueError:
                print("Please enter a valid number.")

    # Validates time format HH:MM
    def input_time(self, message):
        while True:
            value = input(message).strip()

            try:
                datetime.strptime(value, "%H:%M")
                return value

            except ValueError:
                print("Invalid time format. Use HH:MM, for example 07:30 or 18:45.")

    # Validates 6-digit password
    def input_password(self, message):
        while True:
            password = input(message).strip()

            if password.isdigit() and len(password) == 6:
                return password

            print("Password must be exactly 6 digits and numbers only.")

    # Registers a new user and gives them a generated user ID
    def register_user(self):
        name = self.input_not_empty("Enter name: ")
        password = self.input_password("Enter 6-digit password: ")

        print("Choose access level:")
        print("1. Admin")
        print("2. User")

        while True:
            choice = input("Choose: ").strip()

            if choice == "1":
                access_level = "Admin"
                break
            elif choice == "2":
                access_level = "User"
                break
            else:
                print("Invalid choice. Choose 1 or 2.")

        if len(self.users) == 0:
            user_id = 1
        else:
            user_id = max(user.user_id for user in self.users) + 1

        user = User(user_id, name, password, access_level)
        self.users.append(user)
        self.save_data()

        print(f"User registered successfully as {access_level}.")
        print(f"Your User ID is: {user_id}")
        print("Please remember your User ID because you need it for login.")

    # Logs in using user ID and 6-digit password
    def login_user(self):
        user_id = self.input_int("Enter User ID: ", 1)
        password = self.input_password("Enter 6-digit password: ")

        for user in self.users:
            if user.user_id == user_id and user.authenticate(password):
                print(f"Login successful. Welcome {user.name}.")
                return user

        print("Invalid User ID or password.")
        return None

    # Adds a new device with validation
    def add_device(self):
        if len(self.devices) == 0:
            device_id = 1
        else:
            device_id = max(device.device_id for device in self.devices) + 1

        print("Choose device type:")
        print("1. Light")
        print("2. Thermostat")
        print("3. Camera")

        while True:
            choice = input("Choose: ").strip()

            if choice in ["1", "2", "3"]:
                break

            print("Invalid choice. Choose 1, 2, or 3.")

        location = self.input_not_empty("Enter location: ")

        if choice == "1":
            brightness = self.input_int("Enter brightness 0-100: ", 0, 100)
            device = Light(device_id, "OFF", location, brightness)

        elif choice == "2":
            temperature = self.input_float("Enter temperature in Celsius 16-30: ", 16, 30)
            device = Thermostat(device_id, "OFF", location, temperature)

        else:
            angle = self.input_int("Enter camera angle 0-360: ", 0, 360)
            device = Camera(device_id, "OFF", location, angle)

        self.devices.append(device)
        self.save_data()

        print("Device created successfully.")
        print(f"Device ID is: {device_id}")

    # Finds a device using device ID
    def find_device(self, device_id):
        for device in self.devices:
            if device.device_id == device_id:
                return device

        return None

    # Removes a device
    def remove_device(self):
        device_id = self.input_int("Enter device ID to remove: ", 1)
        device = self.find_device(device_id)

        if device:
            self.devices.remove(device)
            self.save_data()
            print("Device removed successfully.")
        else:
            print("Device not found.")

    # Shows all devices
    def show_devices(self):
        if len(self.devices) == 0:
            print("No devices found.")
            return

        for device in self.devices:
            print(device.to_dict())

    # Modifies device settings based on device type
    def modify_device(self):
        device_id = self.input_int("Enter device ID: ", 1)
        device = self.find_device(device_id)

        if not device:
            print("Device not found.")
            return

        if device.device_type == "Light":
            brightness = self.input_int("Enter new brightness 0-100: ", 0, 100)
            result = device.update_settings({"brightness": brightness})

        elif device.device_type == "Thermostat":
            temperature = self.input_float("Enter new temperature in Celsius 16-30: ", 16, 30)
            result = device.update_settings({"temperature": temperature})

        elif device.device_type == "Camera":
            angle = self.input_int("Enter new angle 0-360: ", 0, 360)
            result = device.update_settings({"angle": angle})

        else:
            result = "Unknown device type."

        print(result)
        self.save_data()

    # Turns device ON or OFF
    def toggle_device(self):
        device_id = self.input_int("Enter device ID: ", 1)
        device = self.find_device(device_id)

        if device:
            device.toggle_status()
            self.save_data()
            print(f"Device {device_id} status is now {device.status}.")
        else:
            print("Device not found.")

    # Adds a scheduled event
    def schedule_event(self):
        if len(self.scheduler.scheduled_tasks) == 0:
            task_id = 1
        else:
            task_id = max(task["task_id"] for task in self.scheduler.scheduled_tasks) + 1

        time = self.input_time("Enter time in 24-hour format HH:MM: ")
        device_id = self.input_int("Enter device ID: ", 1)

        device = self.find_device(device_id)

        if not device:
            print("Device not found.")
            return

        if device.device_type == "Light":
            brightness = self.input_int("Enter brightness 0-100: ", 0, 100)
            settings = {"brightness": brightness}

        elif device.device_type == "Thermostat":
            temperature = self.input_float("Enter temperature in Celsius 16-30: ", 16, 30)
            settings = {"temperature": temperature}

        elif device.device_type == "Camera":
            angle = self.input_int("Enter angle 0-360: ", 0, 360)
            settings = {"angle": angle}

        else:
            print("Unknown device type.")
            return

        task = {
            "task_id": task_id,
            "time": time,
            "device_id": device_id,
            "settings": settings,
            "done": False
        }

        self.scheduler.add_task(task)
        self.save_data()

        print("Event scheduled successfully.")
        print(f"Task ID is: {task_id}")

    # Shows all scheduled tasks
    def show_tasks(self):
        if len(self.scheduler.scheduled_tasks) == 0:
            print("No scheduled tasks.")
            return

        for task in self.scheduler.scheduled_tasks:
            print(task)


# ==================================================
# Program starts here
# ==================================================
program = Main()
program.start()