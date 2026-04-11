# supervisor_avoid_fixed.py
from controller import Supervisor
import math

# ---------------- CONFIG ----------------
ROBOT_DEF = "RoBOAT"
LIDAR_NAME = "lidar"
CAMERA_NAME = "CAM"
GPS_NAME = "gps"

TIME_STEP = 32

# LIDAR window settings
WINDOW_RATIO = 0.06            # fraction of rays around center to inspect
OBSTACLE_DIST = 1.5            # immediate obstacle threshold (m)
CLEAR_DIST = 2.0               # distance considered "clear" (must be > OBSTACLE_DIST)
MIN_CLEAR_STEPS = 3            # require this many clear steps to stop turning (debounce)

# Motion / torque settings
FORWARD_FORCE_LOCAL = [0.0, -25.0, 0.0]  # forward push in robot local frame
TURN_TORQUE_MAG = 6.0                   # turning torque magnitude
MAX_TURN_STEPS = 60                     # safety limit: max timesteps to keep turning
BRAKE_TORQUE_MAG = 4.0                  # small opposite torque to brake rotation
BRAKE_STEPS = 4                         # how many steps to apply brake torque

# ----------------------------------------

supervisor = Supervisor()
timestep = int(supervisor.getBasicTimeStep())

# Get robot node
robot_node = supervisor.getFromDef(ROBOT_DEF)
if robot_node is None:
    print("ERROR: DEF '{}' not found in world.".format(ROBOT_DEF))
    exit(1)

# Devices (assume they exist as children)
lidar = supervisor.getDevice(LIDAR_NAME)
camera = supervisor.getDevice(CAMERA_NAME)
gps = supervisor.getDevice(GPS_NAME)

# Enable sensors
lidar.enable(TIME_STEP)
camera.enable(TIME_STEP)
try:
    camera.recognitionEnable(TIME_STEP)  # correct canonical call
except Exception:
    pass
gps.enable(TIME_STEP)

# warm up one step
supervisor.step(TIME_STEP)

# State variables
avoiding = False
turn_dir = 1         # 1 -> left, -1 -> right
turn_steps = 0
clear_count = 0
brake_steps_left = 0

def center_window_min(ranges):
    """Return (min_val, min_index, window_start, window_list)."""
    n = len(ranges)
    center = n // 2
    window = max(3, int(n * WINDOW_RATIO))
    start = max(0, center - window // 2)
    end = min(n, center + window // 2 + 1)
    window_vals = ranges[start:end]
    # filter invalids (inf or None)
    window_vals_valid = [v for v in window_vals if v is not None and not (isinstance(v, float) and math.isinf(v))]
    if not window_vals_valid:
        return float('inf'), center, start, window_vals
    min_val = min(window_vals_valid)
    # find index of min in the window_vals (first occurrence)
    min_idx_in_window = window_vals.index(min_val) if min_val in window_vals else 0
    global_min_idx = start + min_idx_in_window
    return min_val, global_min_idx, start, window_vals

print("Supervisor avoid controller started. Watching LIDAR + camera...")

while supervisor.step(TIME_STEP) != -1:
    # --- sensor read ---
    ranges = lidar.getRangeImage()
    front_min, min_idx_global, window_start, window_vals = center_window_min(ranges) if ranges else (float('inf'), 0, 0, [])
    # camera labels (optional, used to override obstacle classification)
    recognized = []
    if hasattr(camera, "getRecognitionObjects"):
        recs = camera.getRecognitionObjects()
        for o in recs:
            # try getModel; fallback to id
            label = None
            if hasattr(o, "getModel"):
                label = o.getModel()
            if label is None:
                try:
                    label = "id_" + str(o.getId())
                except Exception:
                    label = "unknown"
            recognized.append(label.lower())

    gps_vals = gps.getValues()

    # decide if lidar sees obstacle
    obstacle_by_lidar = front_min < OBSTACLE_DIST

    # decide if camera sees a large obstacle (user: cardboard/pallet/etc.)
    seen_large = any(
        ("cardboard" in l or "pallet" in l or "crate" in l or "box" in l or "wooden" in l)
        for l in recognized
    )

    # combined obstacle decision
    obstacle = obstacle_by_lidar or seen_large

    # ---------- Avoidance logic ----------
    if obstacle and not avoiding:
        # start avoidance
        avoiding = True
        turn_steps = 0
        clear_count = 0
        # pick turning direction based on where nearest reading sits relative to center
        center_idx = len(ranges) // 2 if ranges else 0
        if min_idx_global < center_idx:
            turn_dir = -1   # nearest ray left of center -> turn right (negative -> right)
        else:
            turn_dir = 1    # nearest ray right of center -> turn left
        print(f"[AVOID START] front_min={front_min:.2f}, turn_dir={'LEFT' if turn_dir==1 else 'RIGHT'}")
        # first action: stop forward force, then immediately start torque
        robot_node.addForce([0.0, 0.0, 0.0], True)
        robot_node.addTorque([0.0, turn_dir * TURN_TORQUE_MAG, 0.0], True)
        continue  # go next loop (we already issued commands)

    if avoiding:
        turn_steps += 1
        # re-evaluate front distance each loop; if clear, increment clear_count
        if front_min >= CLEAR_DIST:
            clear_count += 1
        else:
            clear_count = 0

        # Stop condition: require CLEAR_DIST for consecutive MIN_CLEAR_STEPS or safety timeout
        if clear_count >= MIN_CLEAR_STEPS or turn_steps >= MAX_TURN_STEPS:
            # stop turning
            print(f"[AVOID END] front_min={front_min:.2f}, clear_count={clear_count}, turn_steps={turn_steps}")
            avoiding = False
            # stop torque and apply brief opposite torque to brake angular velocity
            robot_node.addTorque([0.0, 0.0, 0.0], True)  # stop applied torque
            # apply braking torque opposite direction for BRAKE_STEPS
            brake_steps_left = BRAKE_STEPS
            # no forward force yet; let braking happen
        else:
            # continue turning: re-apply torque to keep turning
            robot_node.addTorque([0.0, turn_dir * TURN_TORQUE_MAG, 0.0], True)
            # ensure forward force is zero while turning
            robot_node.addForce([0.0, 0.0, 0.0], True)
            continue  # still avoiding, go next loop

    # braking phase: apply small opposite torque for a few steps
    if brake_steps_left > 0:
        robot_node.addTorque([0.0, -turn_dir * BRAKE_TORQUE_MAG, 0.0], True)
        robot_node.addForce([0.0, 0.0, 0.0], True)
        brake_steps_left -= 1
        if brake_steps_left == 0:
            # resume forward after braking
            robot_node.addTorque([0.0, 0.0, 0.0], True)
            robot_node.addForce(FORWARD_FORCE_LOCAL, True)
        continue

    # normal: no obstacle, not avoiding, not braking -> apply forward force
    robot_node.addTorque([0.0, 0.0, 0.0], True)
    robot_node.addForce(FORWARD_FORCE_LOCAL, True)

    # --- debug prints ---
    print(f"[GPS] {gps_vals}")
    print(f"[LIDAR] front_min={front_min:.2f}, window={['{:.2f}'.format(v) for v in window_vals]}")
    if recognized:
        for lab in recognized:
            print(f"[CAM] {lab}")