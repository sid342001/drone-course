# Week 3 · Two views, motion estimation, filtering, and Gazebo

**Goal by Sunday:** you understand HZ Part II well enough to write a monocular VO front end; you can filter noisy vision poses with a Kalman filter; and your Week 2 localiser runs on images rendered by Gazebo, checked against ground truth.

HZ book and PDF page numbers for every reading: [HZ_READING_MAP.md](HZ_READING_MAP.md) (PDF page = book page + 18).

---

## Day 15 · Epipolar geometry and the fundamental matrix

**Read (40 min)**
- HZ **9.1–9.2**: epipolar geometry, `x'ᵀ F x = 0`, epipoles `Fe = 0`, `Fᵀe' = 0`, epipolar lines `l' = F x`, rank 2, 7 DoF. Do the geometric derivation of F (9.2.1) on paper.
- HZ **11.1–11.2**: basic equations and the **normalised 8-point algorithm** (Alg. 11.1), including the rank-2 enforcement by zeroing the smallest singular value.
- HZ **11.6**: automatic computation of F with RANSAC (Alg. 11.4). Skim 11.4–11.5 (Sampson / gold standard).
- HZ **11.9** Degeneracies (pp. 295–297): read before step 5 of the lab.

**Lab (70 min) · `labs/day15_fundamental.py`**
1. **Synthetic:** two cameras looking at a random 3D point cloud; build the true `F = K'⁻ᵀ [t]ₓ R K⁻¹` (HZ 9.6 preview) and verify `x'ᵀFx ≈ 0`.
2. Implement `eight_point(x1, x2)` (normalised, rank-2 enforced). Compare with the truth up to scale (normalise ‖F‖=1 and fix sign).
3. Implement Sampson distance and wrap 8-point in your Day 8 RANSAC (s = 8).
4. **Real images:** two photos of a cluttered desk taken from positions ~20 cm apart (translate, don't just rotate!). ORB/SIFT (`cv2.SIFT_create()` is in OpenCV ≥ 4.4) + ratio test → your RANSAC F. Draw epipolar lines for 10 inliers on both images (`cv2.computeCorrespondEpilines` to check).
5. **Degeneracy demo:** photograph a flat poster with the same motion. F from RANSAC is unstable (many F fit). Explain via HZ: a plane gives a homography and leaves F under-determined.

**Acceptance:** epipolar lines pass through the matching points (< 1 px Sampson for inliers); unnormalised 8-point is visibly worse.

**Checkpoint**
- Why is F rank 2? What breaks in 8-point if you don't enforce it?
- What does the epipole tell you about where the other camera is?

---

## Day 16 · Essential matrix, relative pose and triangulation

**Read (40 min)**
- HZ **9.6**: the essential matrix `E = [t]ₓR = K'ᵀ F K`, its two equal singular values, and **9.6.2**: the four (R, t) solutions; only one puts points in front of both cameras.
- HZ **12.1–12.2**: the triangulation problem and linear triangulation (DLT). Skim **12.3–12.5** (geometric-error cost and the optimal polynomial method; know it exists).
- HZ **10.1–10.2** skim: reconstruction ambiguity. Calibrated → only similarity ambiguity (and that includes **scale**).

**Lab (70 min) · `labs/day16_two_view.py`**
1. From your Day 15 F and calibrated K (Day 3): `E = KᵀFK`, project onto the essential manifold (SVD → singular values (1,1,0)).
2. Decompose into the 4 (R, t) candidates (`W = [[0,-1,0],[1,0,0],[0,0,1]]`), triangulate one point per candidate with your own `triangulate_dlt(P1, P2, x1, x2)`, pick by cheirality. Check against `cv2.recoverPose`.
3. Triangulate all inliers; plot the point cloud with the two camera frustums (matplotlib 3D, or `open3d` ➕).
4. **Metric scale:** put an ArUco marker in both photos; use its known side length to scale the reconstruction. Measure an object on the desk with a ruler and compare.
5. Compare your triangulation with `cv2.triangulatePoints`; also plot reprojection errors and the angle between rays. Points with tiny parallax angle have huge depth error.

**Acceptance:** cheirality picks the same R, t as `recoverPose`; metric object size within ~5 %.

**Checkpoint**
- Why does monocular two-view geometry give you translation direction but never its length?
- Which points triangulate badly, and how would you detect them automatically?

---

## Day 17 · Monocular visual odometry (VO)

**Read (35 min)**
- Scaramuzza & Fraundorfer, *Visual Odometry Tutorial Part I*: §§ on the 2D-to-2D motion estimation, keyframe selection and scale. (Part II on features/RANSAC: skim.)
- HZ **11.6** and **12.2** again, as applied.
- OpenCV docs: `cv2.calcOpticalFlowPyrLK`, `cv2.findEssentialMat` (Nistér 5-point inside RANSAC), `cv2.recoverPose`.

**Lab (80 min) · `labs/day17_vo.py`**
1. **Data:** TUM RGB-D `freiburg1_xyz` (download from the TUM RGB-D benchmark page; use only the RGB images and `groundtruth.txt`; take K and distortion from the dataset's *File Formats → intrinsics* page). Or record a 30 s video with your calibrated phone, walking slowly along a wall.
2. Pipeline: FAST/GFTT corners → KLT tracking → re-detect when < 300 tracks → `findEssentialMat(RANSAC, prob=0.999, threshold=1px)` → `recoverPose` → chain poses `T_w_k = T_w_{k-1} · T_{k-1,k}`.
3. **Scale:** monocular VO has none; for TUM use the ground-truth step length (cheating, but isolates rotation/direction errors); for your video use an ArUco marker in the first frames.
4. Keyframing: only estimate motion when the median flow > 15 px. Compare the trajectory with and without it.
5. Evaluate: align to ground truth (Umeyama with scale, Day 13) and compute ATE RMSE. ➕ use `evo_ape tum gt.txt est.txt -as --plot`.

**Acceptance:** a trajectory plot that follows the ground-truth shape; you can point to where and why it drifts.

**Checkpoint**
- Why does VO drift, and what in your Week 2 work fixes drift? (loop closure / map-based localisation)
- What happens to `findEssentialMat` when the camera only rotates?

---

## Day 18 · Kalman filtering: fusing vision with a motion model

**Read (40 min)**
- Labbe, *Kalman and Bayesian Filters in Python*, ch. **4 (one-D KF)**, **6 (multivariate KF)**, skim **11 (EKF)**.
- HZ **A2** (Gaussian distributions, covariance): 2 pages.
- `~/Downloads/S5_b_code/S5_code_b/cv_workshop_complete/labs/tello_drone/common/pose_fusion.py`: identify the state, F, Q, H, R in the workshop's KF.

**Lab (70 min) · `labs/day18_kf.py` then a ROS node**
1. **Constant-velocity KF** in 3D: state `[p, v]` (6), predict at 50 Hz, update with position measurements at 15 Hz with 0.1 s latency and occasional dropouts (the Tello camera from `dronesim.py` docstring). Write it in numpy, ~40 lines.
2. Simulate a figure-8 flight; plot truth, raw measurements and KF estimate. Tune Q (process noise on acceleration) and R (measurement σ from Day 10/14).
3. **Consistency:** compute NEES `eᵀP⁻¹e` averaged over 50 runs. It should sit near 3 for position. Too high = overconfident (Q too small).
4. **Outlier gate:** reject measurements whose innovation Mahalanobis distance² > χ²(3, 0.99) ≈ 11.34. Inject a "flip" jump of 40 cm and show it's rejected.
5. **Delayed measurement:** keep a 0.3 s buffer of states; when a measurement stamped 0.1 s ago arrives, update the old state and re-predict forward. Compare with ignoring the delay.
6. Wrap it as `dc_vision/kf_node.py`: subscribes `/vision/odom` (Day 14), publishes `/kf/odom` at 50 Hz.

**Acceptance:** NEES within [2, 4]; the 40 cm flip is gated; the delay-compensated filter lags less than the naive one.

**Checkpoint**
- In words: what are Q and R, and what happens to the estimate if you multiply R by 100?
- Why does PX4's EKF2 run on IMU at high rate and only *correct* with slow sensors? (preview of Day 28)

---

## Day 19 · Gazebo Harmonic: worlds, models, sensors

**Read (35 min)** https://gazebosim.org/docs/harmonic/
- *Getting started*, *Understanding the GUI*, *SDF worlds*, *Building your own robot*, *Sensors*, *Moving the robot*.
- `gz topic -l`, `gz topic -e -t <topic>`, `gz service`. The plugin/system names: `gz-sim-physics-system`, `gz-sim-sensors-system` (render_engine `ogre2`), `gz-sim-imu-system`, `gz-sim-scene-broadcaster-system`, `gz-sim-user-commands-system`.

**Lab (80 min) · `~/drone-course/sim/worlds/marker_room.sdf`**
1. Install the bridge now if you haven't: `sudo apt install ros-jazzy-ros-gz`.
2. Build a world: ground plane, light, **gravity 0 0 0** (for now), a wall, and 6 ArUco markers. Each marker = a thin box (0.17 × 0.17 × 0.002 m, sized like the Tello's markers) whose visual uses
   `<material><diffuse>1 1 1 1</diffuse><pbr><metal><albedo_map>file://.../marker_19.png</albedo_map></metal></pbr></material>`.
   Generate PNGs with `cv2.aruco.generateImageMarker` **with a white border** (draw it on a larger white canvas).
   Use the marker positions from your Day 13 map so sim and real match.
3. A "camera rig" model: one link with a `<sensor type="camera">` (960×720, `horizontal_fov` chosen so that fx ≈ 925, like the Tello: `hfov = 2·atan(W/(2fx))`. That's S1 P21 backwards), update rate 15 Hz, plus an IMU sensor.
4. Add the `gz-sim-velocity-control-system` plugin to the rig and drive it: `gz topic -t /model/rig/cmd_vel -m gz.msgs.Twist -p 'linear: {x: 0.2}'`.
5. Verify: `gz topic -e -t /world/marker_room/pose/info` shows the rig's ground-truth pose; the camera topic shows the markers (Image Display plugin in the GUI).

**Acceptance:** you can drive the rig and see crisp, decodable markers in the camera view.

**Checkpoint**
- Where does Gazebo's camera get its K from, and what's the principal point by default?
- Difference between a *model*, a *link*, a *sensor* and a *system plugin*?

---

## Day 20 · `ros_gz`: Gazebo ↔ ROS 2, and validation against ground truth

**Read (30 min)**
- Gazebo docs *ROS 2 integration* + *Use ROS 2 to interact with Gazebo*; `ros_gz_bridge` README (direction symbols: `[` gz→ROS, `]` ROS→gz, `@` both).
- `use_sim_time` and `/clock`: why every node must use sim time when Gazebo runs slower than real time.

**Lab (80 min) · package `dc_sim` (ament_python, a `launch/` and `worlds/` folder installed via `setup.py` `data_files`)**
1. `sim.launch.py`: starts `ros_gz_sim gz_sim.launch.py` with `gz_args:='-r marker_room.sdf'`, a `parameter_bridge` for
   `/clock`, the camera image & `camera_info`, the IMU, and `cmd_vel` (ROS → gz), and your Day 14 + Day 18 nodes with `use_sim_time: true`.
   Example bridge argument: `'/camera@sensor_msgs/msg/Image[gz.msgs.Image'`. Get the exact gz topic names from `gz topic -l`.
2. Publish ground truth into ROS: bridge the rig's pose (`gz-sim-pose-publisher-system` on the model, or `/world/.../pose/info` as `tf2_msgs/msg/TFMessage`) and remap it to `/gt/tf`.
3. Write `dc_sim/eval_node.py`: each time `/vision/odom` arrives, look up the ground-truth rig pose at the same stamp, log position error and yaw error to CSV.
4. Drive a scripted lawnmower path in front of the wall (publish `cmd_vel` from a small node). Plot error vs distance-to-wall and vs number of markers visible.
5. **Find the bug you'll hit:** if the error is a constant rotation, your `base_link → camera_optical_frame` TF doesn't match the SDF sensor pose. Fix it in one place: the SDF. Make the TF come from the same numbers.

**Acceptance:** your localiser (built for a real webcam) runs on Gazebo images with median position error < 3 cm at 1.5 m.

**Checkpoint**
- Why would a node without `use_sim_time` reject or mis-time TF lookups?
- What are the two error sources you can't remove in sim but meet on hardware? (latency jitter, lighting/blur/compression: see `dronesim.py`'s `tello_like` mode)

---

## Day 21 · Review + mini-project

**Morning (40 min) · consolidation**
- Re-derive from memory, on paper: `P = K[R|t]`; DLT rows for H; `E = [t]ₓR`; the 4 decompositions; one GN step; the KF predict/update equations. Check against HZ / your notes.
- Answer the outstanding checkpoint questions from Days 15–20.

**Mini-project (80 min) · pick one**
- **A. VO in Gazebo.** Run your Day 17 VO on the Gazebo camera (add a textured ground or wall clutter so there are corners), get scale from the first marker detection, evaluate against ground truth with `evo`.
- **B. Map from simulation.** Fly the rig around the marker room, record images, and rebuild the map with your Day 13 BA. Compare to the SDF positions (they're the ground truth now, with no tape-measure error).
- **C. Fusion stress test.** Turn on blur/noise in the camera SDF (`<noise>`), drop frames, and show how the Day 18 KF + gating keeps the pose usable.

Write `notes/week3.md`: one plot, three sentences on what limited the accuracy.
