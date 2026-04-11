from controller import Robot

robot = Robot()
TIME_STEP = 32

# Get and enable camera
camera = robot.getDevice("CAM")
camera.enable(TIME_STEP)
camera.recognitionEnable(TIME_STEP)


while robot.step(TIME_STEP) != -1:
    image = camera.getImage()
    width = camera.getWidth()
    height = camera.getHeight()

print(f"Captured image: {width}x{height}")

# Example: Access RGB values of center pixel
r = camera.imageGetRed(image, width, int(width/2), int(height/2))
g = camera.imageGetGreen(image, width, int(width/2), int(height/2))
b = camera.imageGetBlue(image, width, int(width/2), int(height/2))

print(f"Center Pixel RGB: R={r}, G={g}, B={b}") 
