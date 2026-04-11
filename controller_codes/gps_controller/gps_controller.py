from controller import Supervisor

# Create Supervisor instance
supervisor = Supervisor()

# Set timestep
timestep = int(supervisor.getBasicTimeStep())

# Get main robot node (change 'ROBOT' to your robot's actual DEF name)
robot_node = supervisor.getFromDef('RoBOAT')
if robot_node is None:
    print("Could not find robot with DEF name 'RoBOAT'. Check the scene tree.")
    exit(1)

while supervisor.step(timestep) != -1:
    # Get the position (translation) of the robot
    position = robot_node.getField('translation').getSFVec3f()
    print("Robot position: X = {:.3f}, Y = {:.3f}, Z = {:.3f}".format(
        position[0], position[1], position[2]
    ))
