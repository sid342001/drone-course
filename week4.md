# Week 4 · Flying: control, PX4, planning, vision landing, capstone (Days 22–30)

**Goal by Day 30:** in Gazebo, a PX4 x500 takes off, localises itself from ArUco markers fused into EKF2, plans around obstacles with your A*/RRT*, flies the path from your Python offboard node, and lands on a marker pad. Everything is launched from one ROS 2 launch file and evaluated from a bag.

Frame conventions you'll fight with all week. Pin this table above your desk:

| | ROS (REP-103) | PX4 |
|---|---|---|
| World | **ENU** (x East, y North, z Up) | **NED** (x North, y East, z Down) |
| Body | **FLU** (x fwd, y left, z up) | **FRD** (x fwd, y right, z down) |
| ENU→NED position | `(x, y, z) → (y, x, −z)` | |
| Yaw | `ψ_ned = π/2 − ψ_enu` | |
| Quaternion order | x, y, z, w (`geometry_msgs`, scipy) | **w, x, y, z** (`px4_msgs`) |

HZ book and PDF page numbers for every reading: [HZ_READING_MAP.md](HZ_READING_MAP.md) (PDF page = book page + 18).

---

## Day 22 · Quadrotor dynamics and cascaded control (workshop S7 Lab 0)

**Read (40 min)**
- Mellinger & Kumar 2011, **§II** (model: thrust, moments, Newton–Euler, the motor mixing matrix) and **§III** skim (differential flatness: why `x, y, z, ψ` and their derivatives define the whole state).
- PX4 *Controller Diagrams* page: the cascade position → velocity → acceleration/attitude → rate → mixer. Compare with S7's diagram (xy → tilt → motors).
- S7 notebook Lab 0 text: the P/I/D table and the step-response metrics (rise time, overshoot, settling).

**Lab (70 min) · `labs/day22_control.py` + the S7 notebook**
1. **1D altitude sim** in numpy: `m z̈ = T − m g`, motor first-order lag `τ = 0.05 s`, thrust saturation `[0, 2mg]`, 250 Hz.
2. PID with: derivative **on measurement** (no kick on setpoint steps), integral **anti-windup** (clamp + conditional integration), output feed-forward `m g`. Step 0 → 1 m. Plot with/without each feature.
3. Add a payload (+20 % mass) and a 1 s gust force; tune for < 10 % overshoot, < 2 s settling.
4. Run **S7 Lab 0** again (`conda activate drones`, notebook in `~/Downloads/S7_code (2)/cv_workshop_complete/notebooks/`) without hints: z → roll/pitch → xy → yaw. Note in `notes/day22.md` why the inner loop must be tuned first and be ~5–10× faster.
5. ➕ 2D planar quad (y, z, φ) with an inner attitude loop and outer position loop. Watch it go unstable when the outer loop is as fast as the inner one.

**Acceptance:** your 1D controller meets the spec with payload + gust; your S7 gains pass `tuning.grade` for every loop.

**Checkpoint**
- Why can a quadrotor not accelerate sideways without first tilting? What does that do to the cascade's design?
- What does the I-term fix that P can't, and why does it cause overshoot?

---

## Day 23 · PX4 SITL with Gazebo: the autopilot from the outside

**Read (30 min)** PX4 user guide:
- *Development → Simulation → Gazebo Simulation* (the `gz_` targets, `PX4_GZ_WORLD`, `PX4_GZ_MODEL_POSE`, standalone mode),
- *Flight modes* (Position, Hold, Offboard), *Middleware → uORB*, *Parameters* (MPC_*, EKF2_*),
- *Log analysis → Flight Review* + `pyulog`.

**Lab (80 min)** (do the clone the evening before; the first build takes a while)
1. Install:
   ```bash
   git clone --recursive https://github.com/PX4/PX4-Autopilot.git ~/PX4-Autopilot
   ```
   Then in `~/PX4-Autopilot`: check out the **latest stable release tag** (`git tag -l 'v1.*' | tail`, then `git checkout <tag> && git submodule update --init --recursive`), run `bash ./Tools/setup/ubuntu.sh --no-nuttx`, log out and in, and build with `make px4_sitl gz_x500` (with `conda deactivate`d!).
   Gazebo Harmonic is already installed, so the script will mostly be adding Python deps.
2. Download **QGroundControl** (AppImage from qgroundcontrol.com). It auto-connects on UDP 14550.
3. In the `pxh>` shell: `commander takeoff`, `commander land`, `listener vehicle_local_position`, `uorb top`, `param show MPC_XY_VEL_MAX`, `param set MPC_XY_VEL_MAX 3`.
4. Fly a mission in QGC (4 waypoints), then switch to Position mode and fly with the virtual joystick.
5. **Logs:** find the newest `.ulg` in `build/px4_sitl_default/rootfs/log/`, then in `~/venvs/ros`: `ulog_info`, `ulog_params`, and plot `vehicle_local_position.z` vs `vehicle_local_position_setpoint.z` with `pyulog` + matplotlib. Find the overshoot of your takeoff. Compare this cascade's gains (`MPC_Z_P`, `MPC_Z_VEL_P_ACC`) with yours from Day 22.

**Acceptance:** you flew a mission, changed a parameter and saw its effect in a log you plotted yourself.

**Checkpoint**
- What is uORB, and how is it different from ROS 2 topics?
- Name the PX4 module that estimates state and the one that turns attitude setpoints into motor commands.

---

## Day 24 · ROS 2 ↔ PX4: uXRCE-DDS and a Python offboard node

**Read (35 min)**
- PX4 *ROS 2 User Guide* (architecture, installing the **Micro XRCE-DDS Agent**, `px4_msgs`, **ROS 2 / PX4 frame conventions**, QoS),
- PX4 *ROS 2 Offboard Control Example* and *Offboard mode* (the ≥ 2 Hz `OffboardControlMode` heartbeat requirement and failsafe).

**Lab (80 min)**
1. **Agent** (once; use the tag the PX4 guide names, e.g. `v2.4.3`):
   ```bash
   git clone -b v2.4.3 https://github.com/eProsima/Micro-XRCE-DDS-Agent.git ~/Micro-XRCE-DDS-Agent
   ```
   then `mkdir build && cd build && cmake .. && make -j8 && sudo make install && sudo ldconfig /usr/local/lib/`. Run `MicroXRCEAgent udp4 -p 8888`.
2. **Messages:** clone `px4_msgs` into `ros2_ws/src` **on the branch matching your PX4 release** (e.g. `release/1.16` for v1.16.x; mismatched messages fail silently). `colcon build --packages-select px4_msgs` (slow the first time).
3. Start PX4 SITL + the agent; `ros2 topic list | grep fmu`. Note the exact names. Newer PX4 versions add suffixes like `_v1` (e.g. `/fmu/out/vehicle_status_v1`).
4. Package `dc_px4`, node `offboard_square.py`. Skeleton:
   ```python
   import math, rclpy
   from rclpy.node import Node
   from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
   from px4_msgs.msg import (OffboardControlMode, TrajectorySetpoint, VehicleCommand,
                             VehicleLocalPosition, VehicleStatus)

   QOS = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                    history=HistoryPolicy.KEEP_LAST, depth=1)

   class OffboardSquare(Node):
       def __init__(self):
           super().__init__('offboard_square')
           self.ocm = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', QOS)
           self.sp = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', QOS)
           self.cmd = self.create_publisher(VehicleCommand, '/fmu/in/vehicle_command', QOS)
           self.create_subscription(VehicleLocalPosition, '/fmu/out/vehicle_local_position', self.on_pos, QOS)
           self.create_subscription(VehicleStatus, '/fmu/out/vehicle_status', self.on_status, QOS)  # check suffix!
           self.pos, self.status, self.ticks, self.wp = None, None, 0, 0
           self.waypoints = [(0, 0, -2), (2, 0, -2), (2, 2, -2), (0, 2, -2), (0, 0, -2)]   # NED, z = -2 is 2 m up
           self.create_timer(0.05, self.tick)                                               # 20 Hz heartbeat

       def now_us(self):
           return self.get_clock().now().nanoseconds // 1000

       def on_pos(self, m): self.pos = m
       def on_status(self, m): self.status = m

       def send(self, command, p1=0.0, p2=0.0):
           m = VehicleCommand(command=command, param1=float(p1), param2=float(p2), target_system=1,
                              target_component=1, source_system=1, source_component=1, from_external=True)
           m.timestamp = self.now_us()
           self.cmd.publish(m)

       def tick(self):
           self.ocm.publish(OffboardControlMode(position=True, timestamp=self.now_us()))
           if self.ticks == 20:                       # 1 s of heartbeats first, then switch + arm
               self.send(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)          # custom mode 6 = OFFBOARD
               self.send(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
           x, y, z = self.waypoints[self.wp]
           self.sp.publish(TrajectorySetpoint(position=[float(x), float(y), float(z)], yaw=0.0,
                                              timestamp=self.now_us()))
           if self.pos and math.dist((self.pos.x, self.pos.y, self.pos.z), (x, y, z)) < 0.2:
               self.wp += 1
               if self.wp == len(self.waypoints):
                   self.send(VehicleCommand.VEHICLE_CMD_NAV_LAND)
                   raise SystemExit
           self.ticks += 1

   def main():
       rclpy.init(); node = OffboardSquare()
       try: rclpy.spin(node)
       except SystemExit: pass
       rclpy.shutdown()
   ```
5. Make it yours: (a) a **velocity** mode (`OffboardControlMode(velocity=True)`, `TrajectorySetpoint(position=[nan]*3, velocity=[...])`) driven by your **S7 Lab A** P-controller with speed cap and yaw-wrap, (b) an `enu_to_ned()` helper so the rest of your code stays in ROS ENU, (c) a bridge that republishes `VehicleLocalPosition` as `nav_msgs/Odometry` in ENU + TF `map → base_link` for rviz2.
6. **Failsafe test:** kill the node mid-flight. What does PX4 do, after how long? (`COM_OF_LOSS_T`, `COM_OBL_RC_ACT`)

**Acceptance:** the square flies in Gazebo from your node; rviz2 shows it in ENU with the right handedness. The NED waypoints above (north, then east, then back) trace a **clockwise** square seen from above; if rviz2 shows it counter-clockwise, your ENU conversion is mirrored.

**Checkpoint**
- Why does PX4 insist on a steady `OffboardControlMode` stream *before* it accepts Offboard mode?
- Why BEST_EFFORT QoS for the PX4 bridge?

---

## Day 25 · Path planning I: grids, inflation, A* in 2D and 3D (workshop S6, S7 Lab B)

**Read (35 min)**
- LaValle, *Planning Algorithms*, **ch. 2.2** (discrete search: Dijkstra, A*, admissible heuristics) and **ch. 4.3** skim (configuration-space obstacles: why you inflate by the robot radius).
- S6 notebook P23 + `S6_code/.../labs/s6_path_planning.py` (`inflate`, `grid_search`, `free_line`, `shortcut`), S7 Lab B (26-neighbour A*, `simplify`).

**Lab (75 min) · `labs/day25_astar.py` → `dc_planning` package**
1. 3D occupancy grid class (resolution 0.1 m): `from_boxes(list_of_aabbs)`, `inflate(radius)` with a spherical structuring element (`scipy.ndimage.binary_dilation`), world↔cell conversion (S6 `to_cell`/`to_xy`).
2. A* with 26 neighbours, `heapq`, a `closed` set and Euclidean heuristic. Count expanded nodes; compare with Dijkstra (`h = 0`) and with weighted A* (`1.5·h`): path cost vs nodes expanded.
3. Line-of-sight shortcutting (3D Bresenham or dense sampling) → a few waypoints.
4. Add a **ceiling** and a **floor margin**; replicate S7 B5: lower the ceiling to force *around* instead of *over*.
5. ROS node `planner_node.py`: service `/plan` (`nav_msgs/GetPlan`-like custom srv, or `nav_msgs/srv/GetPlan`) returning a `nav_msgs/Path` in `map`; publish the inflated grid as a `MarkerArray` of cubes (or `sensor_msgs/PointCloud2`) for rviz2.

**Acceptance:** A* expands far fewer nodes than Dijkstra with the same cost; the shortcut path never enters the inflated grid.

**Checkpoint**
- When is the Euclidean heuristic admissible on a 26-connected grid, and when is octile/3D-diagonal distance tighter?
- What's the cost of too-large inflation in a narrow corridor?

---

## Day 26 · Path planning II: RRT*, smoothing, and flying the plan

**Read (35 min)**
- LaValle **ch. 5.5** (RRTs). Karaman & Frazzoli's RRT* idea (choose-parent + rewire within radius `γ (log n / n)^{1/d}`): any short summary.
- Mellinger & Kumar **§IV** skim (minimum-snap polynomials), or just the idea: piecewise polynomials through waypoints, continuous up to acceleration/jerk.

**Lab (80 min)**
1. **RRT and RRT\*** in 3D on your Day 25 grid (collision check = sample the segment at 0.05 m). Compare path length vs iterations for RRT and RRT*. Seeds fixed for repeatability (S6 does `seed=0`).
2. **Smoothing:** shortcut → fit a cubic spline per axis (`scipy.interpolate.CubicSpline` on cumulative length), re-check collisions, then **time-parameterise** with a trapezoidal speed profile (v_max 1 m/s, a_max 1 m/s²).
3. **Fly it.** In a PX4 Gazebo world with two boxes (add them to a copy of `default.sdf` in `Tools/simulation/gz/worlds/`, launch with `PX4_GZ_WORLD=<name> make px4_sitl gz_x500`): the planner returns a path; your offboard node streams `TrajectorySetpoint(position, velocity)` along the timed trajectory at 20 Hz (feed-forward velocity reduces lag).
4. Plot commanded vs flown path (from `/fmu/out/vehicle_local_position`) and the minimum distance to each box.

**Acceptance:** 0 collisions over 5 random start/goal pairs; tracking error < 15 cm at 1 m/s.

**Checkpoint**
- Why is RRT* asymptotically optimal and RRT not?
- Why does sending only positions (no feed-forward velocity) make the drone lag behind a moving setpoint?

---

## Day 27 · Vision-based precision landing (S4 meets PX4)

**Read (30 min)**
- HZ **8.1.1** and **13.1** (homography induced by a plane): the pad is a plane, so one marker (or a grid) gives full pose.
- S4 P19 again (height from marker width, σ_Z ∝ Z²) and S5's landing pad (`S5/labs/pad.png`: big marker for high altitude, small markers for the last metre).
- PX4 docs on the downward camera models in Gazebo (`gz_x500_mono_cam_down`). If your PX4 version lacks it, copy `x500_mono_cam` and pitch the camera −90°.

**Lab (90 min)**
1. World: add a landing-pad model with the S5 pad texture 3 m from the take-off point. Launch `PX4_GZ_WORLD=<yours> make px4_sitl gz_x500_mono_cam_down`; bridge the camera image (+ camera_info) with `ros_gz_bridge` (find names with `gz topic -l`).
2. Reuse your **Day 7/12** detector on the downward image: pad pose in the camera frame → in body FRD (camera mount transform) → pad position relative to the drone in NED (rotate by the attitude from `VehicleAttitude` or `VehicleOdometry`).
3. State machine node `precision_land.py`: `SEARCH` (fly a small square at 4 m until the pad is seen) → `ALIGN` (velocity P-controller on horizontal offset, hold altitude, until |offset| < 10 cm for 1 s) → `DESCEND` (descend at 0.4 m/s while keeping alignment; slow to 0.2 m/s below 1 m) → `LAND` (`VEHICLE_CMD_NAV_LAND` below 0.3 m, or when the marker gets too big to see) → `DONE`. Lost marker > 1 s → climb 0.5 m and re-search.
4. Run Day 18's KF on the relative pad position so a missed frame doesn't jerk the controller.
5. Ten landings with random start offsets: report the landing error (drone final position vs pad centre from Gazebo ground truth).

**Acceptance:** median landing error < 10 cm over 10 runs, no landings off the pad.

**Checkpoint**
- Why switch to a smaller marker in the last metre?
- What happens to the pad estimate if you forget to compensate for the drone's tilt?

---

## Day 28 · Vision-only flight: feeding your localiser into PX4 EKF2 (the workshop's "Session 8" idea)

**Read (35 min)**
- PX4 *Using Vision or Motion Capture Systems* (external position estimation) and *ECL/EKF overview & tuning*: the `EKF2_EV_CTRL` bitmask (horizontal position, vertical position, velocity, yaw), `EKF2_HGT_REF`, `EKF2_EV_DELAY`, `EKF2_EVP_NOISE`, `EKF2_GPS_CTRL`. Check the exact parameter names in your version's parameter reference.
- `px4_msgs/msg/VehicleOdometry` definition (`ros2 interface show`): `pose_frame`, `q` (w first!), variances.
- Workshop: Session 7 *Wrap-up* text (replace `drone.truth` with marker localisation + KF): today you do exactly that, inside PX4.

**Lab (85 min)**
1. World: a floor "carpet" of 16 ArUco markers (4×4 grid, 0.3 m, known positions) plus the Day 26 boxes. Downward camera from Day 27. Save the carpet as a map JSON in your Day 14 format.
2. `vision_to_px4.py`: run your Day 14 map localiser on the downward camera → `map → base_link` (ENU/FLU) → convert to NED/FRD (position *and* orientation: `q_ned_frd = q_ENU→NED · q_enu_flu · q_FLU→FRD`). Publish `VehicleOdometry` on `/fmu/in/vehicle_visual_odometry` with `pose_frame = POSE_FRAME_NED`, velocities = NaN, `position_variance` from your covariance.
3. **Sanity before flight:** with the drone on the ground, compare `/fmu/out/vehicle_local_position` vs your vision pose while GPS is still on. Rotate the drone in Gazebo (or `PX4_GZ_MODEL_POSE` with a yaw) and check the yaw follows.
4. Set EKF2 to use vision for horizontal + vertical position and yaw, turn off GPS (and baro height if you use vision height), set `EKF2_EV_DELAY` to your measured image→publish latency. Reboot SITL.
5. Fly the Day 24 square on vision only. Plot EKF2 innovations from the `.ulg` (`estimator_innovations`, `estimator_innovation_test_ratios`) and the ground-truth error.
6. **Break it:** cover markers (move the drone over a region without carpet). What does EKF2 report, and what failsafe triggers?

**Acceptance:** the square flies with GPS disabled, position error vs ground truth < 10 cm; you can read the vision innovation test ratios and explain a rejection.

**Checkpoint**
- Why tell EKF2 the measurement delay instead of compensating it yourself (compare with Day 18 step 5)?
- Which frame mistake makes the drone fly a mirrored square, and which makes it spiral?

---

## Day 29 · Capstone: the full mission

**Mission (all in Gazebo + PX4 SITL, all Python):**
take off on vision-only EKF → localise from markers → plan around the boxes to a goal (A* or RRT*, smoothed + timed) → fly → find the landing pad → precision-land.

**Build (2 h)**
1. `dc_bringup/launch/mission.launch.py`: `ExecuteProcess` for `MicroXRCEAgent udp4 -p 8888`, `ros_gz_bridge` nodes, `vision_to_px4`, `planner_node`, `mission_node`, rviz2 with a saved config, and `ros2 bag record` of everything you'll evaluate (`-o ~/drone-course/bags/capstone_<n>`). Start PX4 SITL in its own terminal (or `ExecuteProcess` with `cwd=~/PX4-Autopilot`).
2. `mission_node.py`: one explicit state machine: `WAIT_EKF → TAKEOFF → PLAN → FOLLOW → SEARCH_PAD → ALIGN → DESCEND → LAND → DONE`, plus `ABORT → HOLD/LAND` on lost localisation or a timeout. Log every transition with its reason (the Tello `obstacle_nav.py` event log is a good model).
3. Parameters in one YAML file: goal, speeds, inflation radius, marker sizes, thresholds.
4. Run it 5 times with different box layouts and start poses.

**Acceptance:** at least 4/5 runs complete with no collisions.

---

## Day 30 · Evaluation, write-up, and what's next

**Evaluate (70 min)**
1. Read your bags in Python with `rosbags` (no ROS needed): ground truth vs vision vs EKF2 position; planned vs flown path; state-machine timeline.
2. **Metrics:** ATE RMSE of EKF2 vs ground truth (`evo_ape`), max tracking error, min obstacle clearance, landing error, mission time. One table over the 5 runs.
3. From one `.ulg`: EKF2 innovations and test ratios; position controller setpoint vs response.

**Write-up (30 min) · `notes/capstone.md`**
- System diagram (nodes, topics, frames).
- For each block, the theory it rests on and where you learned it (HZ section, workshop session, day).
- Three failure cases you saw and how you'd fix them.

**What's next (pick for December)**
- **Real hardware:** the workshop's Tello code (`tello_drone/`) runs the same pipeline on a real Tello; your PX4 skills transfer to a Pixhawk/Holybro x500 with a companion computer.
- **Deeper vision:** HZ 13–17 (planes, trifocal), then ORB-SLAM3 or VINS-Fusion (visual-inertial). Read Forster et al., *On-Manifold Preintegration* (IMU factors in GTSAM).
- **Better control/planning:** minimum-snap trajectories, MPC (`acados` has Python bindings), Nav2-style behaviour trees, Aerostack2 (ROS 2 aerial framework).
- **Perception for obstacles:** depth camera (`gz_x500_depth`) → OctoMap/voxel map → replanning online.
