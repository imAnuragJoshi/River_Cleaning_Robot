from controller import Robot
import cv2
import numpy as np

# Create the Robot instance
robot = Robot()

# Get the time step of the current world.
timestep = int(robot.getBasicTimeStep())

# Get and enable the camera named "CAM"
camera = robot.getDevice('CAM')
camera.enable(timestep)

# Main control loop
while robot.step(timestep) != -1:
    # Get the raw image from the camera (as a byte array)
    image = camera.getImage()
    width = camera.getWidth()
    height = camera.getHeight()

    # Convert raw Webots image (BGRA) to numpy array (OpenCV uses BGR)
    img_array = np.frombuffer(image, np.uint8).reshape((height, width, 4))
    bgr_image = img_array[:, :, :3]  # Ignore the alpha channel

    # Show in OpenCV window
    cv2.imshow("Webots Camera Live Feed", bgr_image)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

cv2.destroyAllWindows()

