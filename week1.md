# Week 1 · One camera, one marker, and ROS 2 from zero

**Goal by Sunday:** a ROS 2 node that turns your webcam/phone image into a live 6-DoF pose of an ArUco marker, shown in rviz2, and you can derive every line of math it uses.

Workshop shorthand: `S1 = ~/Downloads/S1_code/cv_workshop_complete`, and so on.

HZ book and PDF page numbers for every reading: [HZ_READING_MAP.md](HZ_READING_MAP.md) (PDF page = book page + 18).

---

## Day 1 · Setup + rigid-body transforms

**Read (40 min)**
- HZ **2.1–2.2**: homogeneous points and lines in P², point at infinity, line at infinity. *Derive:* the line through two points is `l = x × x'`.
- HZ **2.4**: hierarchy of transformations (Euclidean ⊂ similarity ⊂ affine ⊂ projective) and what each preserves. Make a 4-row table in your notes.
- HZ **3.1**: points and transforms in P³; the 4×4 Euclidean transform.
- Your S1 notebook P1 and the S2 Olympics `invert_T` cell: re-read the notation `T_A_from_B`.
- ➕ Solà, *Micro Lie theory*, §I–II: SO(3)/SE(3) as groups, exp/log maps.

**Lab (70 min) · `labs/day01_se3.py`**
1. **Environment (20 min).** Do the README *Environment* section: create `~/venvs/ros`, install the apt packages. Verify:
   `conda deactivate; source /opt/ros/jazzy/setup.bash; python3 -c "import rclpy, cv_bridge, numpy; print(numpy.__version__)"` prints `1.26.x`.
2. **Write a tiny SE(3) library** (no `np.linalg.inv` for poses):
   `make_T(R, t)`, `inv_T(T)` (use Rᵀ, −Rᵀt), `compose(*Ts)`, `transform(T, pts_Nx3)`,
   `Rx/Ry/Rz(deg)`, `rotvec_to_R` (implement Rodrigues yourself: `R = I + sinθ K + (1−cosθ)K²`).
3. **Rotation representations.** For 1000 random rotations (`scipy.spatial.transform.Rotation.random`) check your Rodrigues matches `cv2.Rodrigues` and `Rotation.from_rotvec`. Convert each to quaternion (x,y,z,w — scipy order!) and back.
4. **Gimbal lock demo.** Build R from ZYX Euler (yaw, pitch=89.9°, roll), convert back with `as_euler('ZYX')` and print how yaw/roll trade off. Then pitch=90°: what breaks?
5. **Frame-chain test** (Olympics, by hand): given `T_cam_A`, `T_cam_B` from two random poses, compute `T_A_B` and check `‖t_A_B‖` equals the distance between the marker centres in the camera frame.

**Acceptance:** all asserts pass; you can explain why `inv_T` is cheaper and more accurate than `np.linalg.inv`.

**Checkpoint (`notes/day01.md`)**
- What does the bottom row `[0 0 0 1]` buy you? What happens to a *direction* `(x,y,z,0)` under T?
- Why do aerospace people prefer quaternions on board, and why does the optimiser in GTSAM still use a 3-vector?

---

## Day 2 · The pinhole camera and P = K[R | t]

**Read (40 min)**
- HZ **6.1** (finite projective camera): the K matrix, principal point, skew, camera centre `C = −Rᵀt`, `P = K R [I | −C]`.
- HZ **6.2.1–6.2.4**: anatomy of P: columns are vanishing points of the axes, rows are planes, `PC = 0`, and **6.2.4 decomposition of P** via RQ.
- HZ **A4.1.1** (Givens rotations and RQ decomposition), skim.
- Workshop: S1 P9, P21 and S2 P2. Do them again *without* the HELP cells.

**Lab (70 min) · `labs/day02_camera.py`**
1. `project(K, R, t, Xw) -> (uv, in_front_mask)` and `backproject(K, uv, depth)`; reproduce S1 P9/P21 numbers.
2. **Synthetic camera rig:** a 20 cm wireframe cube at the origin, a camera orbiting at 1 m and looking at it (write `look_at(eye, target, up)` returning R, t). Render 36 frames with `cv2.line` into a 1280×720 image and save a GIF/MP4.
3. **Decompose P.** Build `P = K[R|t]` from known values, then recover K, R, t with your own RQ (`scipy.linalg.rq` is fine, but **fix signs** so diag(K) > 0 and det R = +1). Compare with `cv2.decomposeProjectionMatrix`.
4. **FOV and focal length:** for your phone resolution, plot horizontal FOV vs fx (S1 P21a formula) and mark your phone's calibrated fx (S2 `calib_main.npz`).

**Acceptance:** recovered K, R, C match the ground truth to 1e-9; the orbit video shows no "behind the camera" artefacts (you masked Z ≤ 0).

**Checkpoint**
- Why is `C` the right null-vector of P? Prove it in one line.
- What do the first three columns of P mean geometrically (HZ 6.2.1)?

---

## Day 3 · Camera resection (DLT), distortion and calibration

**Read (40 min)**
- HZ **4.1**: DLT. Learn the trick: each correspondence gives 2 rows of `A h = 0`, solve by SVD (last column of V).
- HZ **4.4**: **normalisation** (centroid to origin, mean distance √2). This is not optional; Day 8 shows why.
- HZ **7.1–7.2**: computing P from 3D↔2D points (≥6 points), algebraic vs geometric error.
- HZ **7.4**: radial distortion. Map it to the S2 P3 formula `1 + k₁r² + k₂r⁴`.
- HZ **8.5.1** (the image of the absolute conic ω = (KKᵀ)⁻¹, pp. 209–210) and **Example 8.18** "A simple calibration device" (p. 211): homographies of squares → points on ω → K by Cholesky. This *is* Zhang's method, in HZ notation.
- ➕ Zhang 1998, sections 2–3 (closed-form from plane homographies + LM refinement = exactly what `cv2.calibrateCamera` does).

**Lab (70 min) · `labs/day03_resection.py`**
1. **DLT resection from scratch.** 3D points on two orthogonal planes (a calibration "corner"), project with yesterday's camera, add 0.5 px noise. Estimate P with DLT (normalised and unnormalised), decompose to K (Day 2). Plot error in fx vs noise level for both. Normalisation should win by a lot.
2. **Distortion.** Implement `distort(xn, k1, k2, p1, p2, k3)` (OpenCV's model, incl. tangential) and `undistort_points` by fixed-point iteration (5–10 iterations). Check against `cv2.undistortPoints`.
3. **Real calibration.** Re-run the S2 *Live* section with your phone (or a USB webcam via `cv2.VideoCapture(0)`) and 20+ photos covering the corners of the image with tilts. Then:
   - Print per-view RMS; drop views > 2× median and recalibrate (this answers S2 P22c).
   - Try `flags=cv2.CALIB_FIX_K3` and with/without `CALIB_ZERO_TANGENT_DIST`: which RMS changes, and does K change?
   - Save `labs/calib.npz` (K, dist, size). You'll reuse it all month.

4. ➕ **HZ Example 8.18 in code:** from your board photos compute one homography per view (Day 8 preview: `cv2.findHomography` is fine today), map the circular points `H(1, ±i, 0)ᵀ` and stack the constraints `h₁ᵀωh₂ = 0`, `h₁ᵀωh₁ = h₂ᵀωh₂` into `A w = 0` (6 unknowns of symmetric ω). SVD → ω → `K = chol(ω)⁻¹` (normalised so K₃₃ = 1). Compare with the OpenCV K: this is the closed-form initial guess that `calibrateCamera` then refines with LM.

**Acceptance:** RMS < 0.5 px on a webcam/phone, and your DLT-K is within ~2 % of the OpenCV K on the synthetic rig.

**Checkpoint**
- Count the unknowns in calibration for 15 views of a 9×6 board (S2 P22a), and say why you need ≥3 views of a plane for Zhang.
- Why does distortion act on **normalised** coordinates, before K?

---

## Day 4 · ROS 2 core I: workspace, nodes, topics, QoS

**Read (35 min)** in the Jazzy docs, *Tutorials → Beginner: CLI tools* (skim; type every command) and *Beginner: Client libraries*:
- *Using colcon to build packages*, *Creating a workspace*, *Creating a package* (choose `ament_python`),
- *Writing a simple publisher and subscriber (Python)*,
- *Concepts → About Quality of Service settings* (reliability, durability, history/depth). You'll need BEST_EFFORT for PX4 on Day 24.

**Lab (75 min)**
1. Workspace:
   ```bash
   mkdir -p ~/drone-course/ros2_ws/src && cd ~/drone-course/ros2_ws/src
   ros2 pkg create --build-type ament_python dc_basics --dependencies rclpy std_msgs geometry_msgs
   ```
2. Write `dc_basics/heartbeat.py`: publishes `geometry_msgs/PoseStamped` on `/fake_pose` at 20 Hz along a circle of radius 1 m, with `header.stamp = self.get_clock().now().to_msg()` and `frame_id='map'`.
3. Write `dc_basics/monitor.py`: subscribes, prints the **measured rate** and the **latency** (now − stamp) every second.
4. Register both in `setup.py` `entry_points`, then `colcon build --symlink-install`, `source install/setup.bash`, `ros2 run dc_basics heartbeat`.
5. **QoS experiment:** set the publisher to BEST_EFFORT and keep the subscriber RELIABLE. Nothing arrives. Read the warning (`ros2 topic info -v /fake_pose`) and fix it. Write down the compatibility rule.
6. CLI drills: `ros2 topic hz`, `ros2 topic echo --once`, `ros2 node info`, `rqt_graph`, `ros2 bag record /fake_pose` → `ros2 bag play`.

**Acceptance:** monitor reports ~20 Hz; you can reproduce and explain the QoS mismatch.

**Checkpoint**
- Difference between a node, an executable, a package, and a workspace overlay?
- When would you choose BEST_EFFORT + KEEP_LAST(1)? (Hint: sensor streams.)

---

## Day 5 · ROS 2 core II: parameters, services, actions, launch, executors

**Read (35 min)** Jazzy docs:
- *Understanding parameters*, *Using parameters in a class (Python)*,
- *Writing a simple service and client (Python)*,
- *Writing an action server and client (Python)*,
- *Creating a launch file* + *Using substitutions* (Python launch files),
- *Concepts → Executors* (single-threaded vs multi-threaded, callback groups).

**Lab (75 min) · package `dc_basics`**
1. Make `heartbeat` read `radius`, `rate_hz`, `frame_id` as parameters; add an `add_on_set_parameters_callback` that rejects `radius <= 0`. Change it live with `ros2 param set`.
2. Service `/reset_phase` (`std_srvs/Trigger`) that restarts the circle at angle 0.
3. **Action `/fly_to`.** Define your own interface package `dc_interfaces` (it must be `ament_cmake`: Python packages can't generate interfaces) with `action/FlyTo.action`: goal `geometry_msgs/Point target`, result `bool success`, feedback `float32 distance`. The server "flies" a simulated point toward the target at 0.5 m/s, publishes feedback at 10 Hz, supports **cancel**.
4. A Python launch file `bringup.launch.py` that starts heartbeat (with params from a YAML file), monitor and the action server, with a `LaunchArgument` for `radius`.
5. Put a deliberate 2 s `time.sleep` in a service callback, see the publisher stall under the default executor, then fix it with a `MultiThreadedExecutor` + `ReentrantCallbackGroup`.

**Acceptance:** `ros2 action send_goal /fly_to dc_interfaces/action/FlyTo "{target: {x: 2, y: 0, z: 1}}" --feedback` streams feedback and succeeds; cancel works.

**Checkpoint**
- Topic vs service vs action: give a drone example of each.
- Why can one blocking callback freeze a whole node?

---

## Day 6 · ROS 2 core III: tf2, images and camera info

**Read (35 min)**
- Jazzy docs *Intermediate → tf2*: introduction, static broadcaster, broadcaster, listener (Python).
- REP-103 (units, ENU/FLU conventions) and REP-105 (`map → odom → base_link`). Search "REP 103" / "REP 105". **Memorise ENU/FLU now**: PX4 uses NED/FRD (Day 24).
- `sensor_msgs/Image`, `sensor_msgs/CameraInfo` message definitions (`ros2 interface show`), and the `cv_bridge` Python tutorial.

**Lab (75 min) · new package `dc_vision` (deps: rclpy sensor_msgs cv_bridge tf2_ros geometry_msgs)**
1. `camera_node.py`: opens `cv2.VideoCapture(0)` (or your S2 `phonecam`), publishes `/camera/image_raw` (`bgr8`) and `/camera/camera_info` filled from Day 3 `calib.npz` (K → `k`, dist → `d`, `distortion_model='plumb_bob'`, P = [K|0]). Use a timer at 30 Hz.
2. Static TF `base_link → camera_link → camera_optical_frame`: the optical frame is z-forward, x-right, y-down; it's rotated from the body FLU frame by `(roll=-90°, pitch=0, yaw=-90°)`, i.e. `Rotation.from_euler('xyz', [-90, 0, -90], degrees=True)`. Get the quaternion with scipy and **verify** by transforming the optical z-axis: it must come out as body +x.
3. `ros2 run rqt_image_view rqt_image_view`, `rviz2` with the Image and TF displays.
4. ➕ Calibrate again with the ROS tool and compare to Day 3:
   `ros2 run camera_calibration cameracalibrator --size 9x6 --square 0.02 --ros-args -r image:=/camera/image_raw`.

**Acceptance:** rviz2 shows the camera image and the 3 frames, with the optical frame's blue (z) axis pointing forward along the red (x) axis of `base_link`.

**Checkpoint**
- Why does vision use z-forward optical frames while robotics uses x-forward body frames?
- What does `tf2` do if you ask for a transform at a time older than its buffer?

---

## Day 7 · Integration: ArUco pose node (workshop S4)

**Read (40 min)**
- HZ **8.1.1**: action of a camera on a plane. A plane maps to the image by a **homography** `H = K[r₁ r₂ t]`. That is why 4 coplanar corners are enough.
- HZ **5.1–5.2** skim: error/covariance propagation. Connect to S4 P19(b) `σ_Z = Z² σ_w /(f L)`: derive it by differentiating `Z = fL/w`.
- S4 notebook top to bottom, including the P19(d) question: *why is height better than sideways position?*
- OpenCV ArUco detection tutorial. ➕ IPPE paper, intro + §3.

**Lab (70 min) · `dc_vision/aruco_pose_node.py`**
1. Subscribe `/camera/image_raw` + `/camera/camera_info` (cache K, dist from CameraInfo; don't reload the npz).
2. Detect with `cv2.aruco.ArucoDetector(getPredefinedDictionary(DICT_4X4_50), params)` with `CORNER_REFINE_SUBPIX`.
3. For each marker: `solvePnP(obj_corners, img_corners, K, dist, flags=SOLVEPNP_IPPE_SQUARE)` with corner order `(-L/2, L/2), (L/2, L/2), (L/2,-L/2), (-L/2,-L/2)` (S4 slide).
4. Publish TF `camera_optical_frame → marker_<id>` and a `PoseStamped` on `/aruco/marker_<id>`. Draw the axes (`cv2.drawFrameAxes`) on a debug image topic.
5. **Experiment (the S4 lesson):** hold the marker still at 0.5, 1.0, 1.5, 2.0 m. `ros2 bag record` 10 s at each; compute the std-dev of x, y, z and of the tilt angles. Plot σ_z vs Z on a log-log scale: slope ≈ 2? Compare with the formula.
6. **Flip ambiguity:** view a small marker almost face-on from far away and watch the axes occasionally flip. Use `cv2.solvePnPGeneric(..., SOLVEPNP_IPPE_SQUARE)` to get *both* solutions and print their reprojection errors when it flips. (This is the S3 Relay Rematch "flip".)

**Acceptance:** live axes on the marker in rviz2; a σ_z vs Z plot with slope close to 2; a screenshot of a flip with the two candidate errors.

**Week 1 review (if time):** redo S2's Olympics Event 2 (relay) with your node and `tf2_echo marker_3 marker_5`. You just replaced the notebook's `invert_T` with tf2.

**Checkpoint**
- Why does depth uncertainty grow with Z² but lateral uncertainty only with Z?
- Why can a single planar square have two valid-looking poses?
