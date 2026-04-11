### Project Overview

This project focuses on the design and simulation of an autonomous robot capable of detecting and collecting floating debris in a riverine environment. Developed during my Research Internship at IIT Jodhpur, the simulation is built using Webots and integrated with ROS 2 to bridge the gap between mechanical design and AI-driven autonomy.

<div align="center">
  <img src="images/Collage.png" width="250" title="Views of robot design used for simulation" >
</div>


#### Key Features-

* **Continuous Collection Mechanism:** Features an Inclined Conveyor Belt system. Unlike standard scoopers, this allows for high-throughput, continuous trash collection while utilizing gravity to dewater debris during transport to the onboard bin.

<div align="center">
  <img src="images/Collage (2).png" width="250" title="Inclined Conveyor Belt Mechanism used" >
</div>


* **High-Fidelity River Simulation:** Developed a custom Webots world featuring dynamic water surface physics and realistic current effects to test the robot's stability and collection efficiency under real-world constraints.



* **AI-Powered Detection**: Integrated a YOLOv8 model trained via Roboflow. The robot uses a camera feed to identify, classify, and target floating or partially submerged trash in real-time.



* **Full Sensor Suite:** \* LiDAR: For 360° obstacle detection and avoidance.



* **GPS:** For global positioning and waypoint navigation within the river simulation.



* **Camera:** For AI vision-based trash targeting. Integrated with YOLOv8, uses dataset of 10325 images to identify the trash and obstacles.

<div align="center">
  <img src="images/Screenshot 2025-08-19 123308.png" width="250" title="Roboflow Dashboard">
</div>




#### Tech Stack

* Simulator: Webots
* Middleware: ROS 2 (Humble/Foxy)
* Language: Python
* Vision: YOLOv8, OpenCV, Roboflow
* Packages: river\_bot\_sim (Custom ROS 2 package for robot kinematics and world launch)



#### How it Works

1. Detection: The YOLOv8 model scans the water surface for trash.
2. Targeting: The robot calculates a path to the detected object using sensor data.
3. Collection: The robot aligns its intake with the debris, and the Inclined Conveyor pulls the trash from the water surface into the storage container.
4. Navigation: The robot uses LiDAR to avoid riverbanks and large obstacles while maintaining its patrol route via GPS.

