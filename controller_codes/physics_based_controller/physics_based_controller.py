

from controller import Supervisor

TIME_STEP = 32
supervisor = Supervisor()

robot_node = supervisor.getFromDef('RoBOAT')

# Update these:
mass = 5.0
g = 9.81
buoyancy_force = mass * g  # precise

drag_coeff = 10.0  # tune between 2 - 10

base_thrust = 3.06  # your tuned value



while supervisor.step(TIME_STEP) != -1:
    # Buoyancy
    robot_node.addForce([0, 0, buoyancy_force], False)

    # Vertical drag stabilization
    velocity = robot_node.getVelocity()
    vertical_drag = -drag_coeff * velocity[2]
    robot_node.addForce([0, 0, vertical_drag], False)

    # Forward thrust
    robot_node.addForce([0, base_thrust, 0], True)



