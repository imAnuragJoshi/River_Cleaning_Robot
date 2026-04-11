from controller import Robot
import cv2
import numpy as np

TIME_STEP = 32
robot = Robot()

# Camera setup
try:
    camera = robot.getDevice('CAM')
    camera.enable(TIME_STEP)
    width = camera.getWidth()
    height = camera.getHeight()
    cv2.namedWindow("Webots Camera Feed", cv2.WINDOW_AUTOSIZE)
    camera_enabled = True
except Exception as e:
    print("Camera initialization failed:", e)
    camera_enabled = False

# Physical properties
mass = 5.0
g = 9.81
buoyancy_force = mass * g
drag_coeff = 10.0
base_thrust = 3.06  # Move in x direction (across river)

print("Controller started. Camera enabled:", camera_enabled)

while robot.step(TIME_STEP) != -1:
    # Physics - apply buoyancy and drag
    robot.addForce([0, 0, buoyancy_force], False)
    velocity = robot.getVelocity()
    vertical_drag = -drag_coeff * velocity[2]
    robot.addForce([0, 0, vertical_drag], False)

    # Move in x direction (across river)
    robot.addForce([base_thrust, 0, 0], True)

    # Camera feed
    if camera_enabled:
        image = camera.getImage()
        if image is None:
            print("No image received from camera.")
        else:
            np_img = np.frombuffer(image, np.uint8).reshape((height, width, 4))
            bgr_img = cv2.cvtColor(np_img, cv2.COLOR_BGRA2BGR)
            cv2.imshow("Webots Camera Feed", bgr_img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

if camera_enabled:
    cv2.destroyAllWindows()


