# Drone Autonomy in 30 Days: Geometry → Estimation → ROS 2 → Gazebo → PX4

A 30-day, lab-every-day course built around three things:

1. **Your IIIT-H workshop** (*3D Computer Vision & Geometry*, Sessions S1–S7 + the Tello code) in `~/Downloads/S*_code/`.
2. **Hartley & Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed.** (HZ). You read the sections each lab needs, not the whole book.
   Your copy: `~/Downloads/Richard_Hartley_Andrew_Zisserman-Multiple_View_Geometry_in_Computer_Vision-EN.pdf`.
   **PDF page = book page + 18.** Every reading with exact pages is in [HZ_READING_MAP.md](HZ_READING_MAP.md).
3. **ROS 2 Jazzy + Gazebo Harmonic + PX4 SITL**, all in **Python**.

**Time budget:** 2 h/day × 30 days (Nov 1 – Nov 30, 2026). Each day has the same shape:

| Block | Time | What |
|---|---|---|
| **Read** | 35–40 min | Exact HZ sections / docs pages listed for that day. Read with a pen; derive the boxed results yourself. |
| **Lab** | 65–75 min | Code. Every lab ends with an **acceptance check**: a number, a plot or a running node. |
| **Checkpoint** | 10 min | Answer the 2–3 questions in `notes/dayNN.md` *without looking*. If you can't, that's tomorrow's first 10 min. |

**Optional** readings are marked ➕. Skip them on a tight day; they deepen the topic.

---

## Files

| File | Covers |
|---|---|
| [week1.md](week1.md) | Days 1–7 · Single-camera geometry (S1, S2, S4) + ROS 2 core (nodes, topics, services, actions, launch, tf2, images) |
| [week2.md](week2.md) | Days 8–14 · Homographies, least squares, robust estimation, GTSAM, PnP, bundle adjustment (S3, S5, S5B) + a ROS localization node |
| [week3.md](week3.md) | Days 15–21 · Two-view geometry, visual odometry, Kalman filtering, Gazebo Harmonic + `ros_gz` |
| [week4.md](week4.md) | Days 22–30 · Quadrotor control (S7), PX4 SITL, ROS 2↔PX4 offboard, planning (S6, S7), vision landing, vision-fused EKF2, capstone |

Make these folders as you go:

```
~/drone-course/
  labs/        # one python file or package per day: day01_se3.py, ...
  notes/       # dayNN.md: checkpoint answers, plots, what broke
  ros2_ws/src/ # ROS 2 packages (created Day 4)
```

---

## Course map: where each topic comes from

| Week / Days | Topic | HZ (2nd ed.) | Workshop | Other |
|---|---|---|---|---|
| W1 D1 | Homogeneous coords, rigid transforms, rotations | 2.1–2.4, 3.1, A4.3 (skim) | S1 P1, S2 Olympics `invert_T` | Solà *Micro Lie theory* §I–III ➕ |
| W1 D2 | Pinhole camera, P = K[R\|t], RQ decomposition | 6.1, 6.2 (6.2.4 for decomposition), A4.1.1 | S1 P9, P21; S2 P2 | |
| W1 D3 | Camera resection (DLT), distortion, calibration | 4.1, 4.4 (normalisation), 7.1–7.2, 7.4, 8.5.1 + Ex. 8.18 | S2 (all) | Zhang 1998 ➕ |
| W1 D4–6 | ROS 2 nodes/topics/QoS, services/actions/params/launch, tf2/images | — | — | ROS 2 Jazzy tutorials |
| W1 D7 | Marker pose (PnP on a plane), error propagation | 8.1.1, 5.1–5.2 (skim) | S4 P19 + live | IPPE paper ➕ |
| W2 D8 | Homography: DLT, normalisation, RANSAC | 2.3, 4.1–4.2, 4.4, 4.7–4.8 | — | |
| W2 D9 | Gauss–Newton, Levenberg–Marquardt | A5.1–A5.3, A6.1–A6.2, 4.5 | S3 Beat-the-optimizer, P12 | |
| W2 D10 | Robust cost, covariance, error analysis | 4.7, A6.8, 5.1–5.2 | S3 Relay Rematch step 3 | |
| W2 D11 | Factor graphs, pose graphs, GTSAM | (A6.3 for structure) | S3 P18, Relay Rematch | Dellaert & Kaess 2017 |
| W2 D12 | PnP refinement, multi-marker PnP, reprojection error | 7.1–7.2, A6.2 | S5 P20, P14, Games | EPnP ➕ |
| W2 D13 | Bundle adjustment, gauge freedom, mapping | 18.1, A6.3, A6.6 (skim) | S5 GTSAM experiment, S5B | |
| W2 D14 | ROS 2 multi-marker localization node | — | S5B step 6, `tello_drone/localization` | |
| W3 D15 | Epipolar geometry, F, normalised 8-point | 9.1–9.2, 11.1–11.2, 11.6 | — | |
| W3 D16 | E, 4-fold ambiguity, triangulation | 9.6, 12.1–12.2, 10.1–10.2 (skim) | — | |
| W3 D17 | Monocular visual odometry | 9.6, 11.6, 12.2 (applied) | — | Scaramuzza VO tutorial |
| W3 D18 | Kalman filter / EKF | (A2 Gaussians) | `tello_drone/common/pose_fusion.py` | Labbe *Kalman in Python* |
| W3 D19–20 | Gazebo Harmonic, SDF, sensors, `ros_gz` | — | S7 room model as the target | Gazebo Harmonic docs |
| W3 D21 | Review + mini-project | — | — | |
| W4 D22 | Quadrotor dynamics, cascaded PID | — | S7 Lab 0 | PX4 controller diagrams |
| W4 D23 | PX4 SITL + QGC, uORB, params, logs | — | — | PX4 docs |
| W4 D24 | ROS 2 ↔ PX4 offboard (uXRCE-DDS) | — | S7 Lab A (body-frame velocity) | PX4 ROS 2 guide |
| W4 D25 | A*, inflation, 3D grids | — | S6 P23, S7 Lab B | LaValle ch. 2 |
| W4 D26 | RRT/RRT*, smoothing, time-parameterisation | — | S6 `rrt`, `shortcut` | LaValle ch. 5, min-snap ➕ |
| W4 D27 | Vision-based precision landing | 8.1, 13.1 (plane→image) | S4 landing pad | |
| W4 D28 | External-vision fusion into PX4 EKF2 | — | the S8 idea (markers + KF) | PX4 external position docs |
| W4 D29–30 | Capstone + evaluation | — | everything | `evo`, `rosbags` |

### HZ chapters you will *not* cover this month (and when you'd want them)

| Chapter | Read it when… |
|---|---|
| 13 (rest), 14 Affine epipolar geometry | you work with long-focal-length / telephoto or plane-induced parallax |
| 15–16 Trifocal tensor | three-view matching and line-based reconstruction |
| 17, 19 N-view linearities, Auto-calibration | uncalibrated SfM: reconstructing from internet photos |
| 20–22 Duality, Cheirality, Degeneracies | debugging a reconstruction that fails for a geometric reason |

---

## Environment (Day 1 does this, kept here for reference)

Your machine: **Ubuntu 24.04, ROS 2 Jazzy in `/opt/ros/jazzy`, Gazebo Sim 8 (Harmonic), conda envs `drones` and `ros_jazzy`.**

Two Python worlds, never mix them:

| World | Use for | How to enter |
|---|---|---|
| `conda activate drones` | Weeks 1–2 offline labs, workshop notebooks, gym-pybullet-drones | `conda activate drones` |
| **System Python 3.12 + venv** | Everything ROS 2 (`rclpy`, `cv_bridge` are built against system numpy 1.26) | `conda deactivate` (until no env shows), `source /opt/ros/jazzy/setup.bash`, `source ~/venvs/ros/bin/activate` |

Create the ROS venv once (outside any colcon workspace):

```bash
python3 -m venv --system-site-packages ~/venvs/ros
```
```bash
~/venvs/ros/bin/pip install "numpy<2" "opencv-contrib-python<4.11" scipy matplotlib gtsam transforms3d pandas rosbags evo pyulog
```

`numpy<2` keeps `cv_bridge` and GTSAM working (the workshop pinned it for the same reason).

Missing apt packages (Day 4 / Day 19):

```bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-camera-calibration ros-jazzy-image-tools ros-jazzy-rqt* ros-jazzy-tf-transformations python3-colcon-common-extensions
```

PX4 is installed on Day 23 (`~/PX4-Autopilot`, ~10 GB, budget 30 min of build time; start the clone the evening before).

---

## Extra reading (all optional ➕)

**Geometry / vision**
- HZ book page (errata, sample chapters, MATLAB code to translate): https://www.robots.ox.ac.uk/~vgg/hzbook/
- Z. Zhang, *A Flexible New Technique for Camera Calibration* (MSR-TR-98-71, 1998)
- Collins & Bartoli, *Infinitesimal Plane-based Pose Estimation* (IJCV 2014): the `SOLVEPNP_IPPE_SQUARE` you used in S4
- Lepetit, Moreno-Noguer, Fua, *EPnP* (IJCV 2009)
- Scaramuzza & Fraundorfer, *Visual Odometry Tutorial*, Parts I & II (IEEE RAM 2011/2012)
- OpenCV calib3d & ArUco tutorials: https://docs.opencv.org/4.x/d9/db7/tutorial_py_table_of_contents_calib3d.html
- Cyrill Stachniss's Photogrammetry & SLAM lectures (YouTube): excellent spoken companion to HZ 6–12, 18

**Estimation / optimisation**
- J. Solà et al., *A micro Lie theory for state estimation in robotics* (arXiv:1812.01537)
- F. Dellaert & M. Kaess, *Factor Graphs for Robot Perception* (FnT Robotics, 2017)
- GTSAM tutorials: https://gtsam.org/tutorials/intro.html
- R. Labbe, *Kalman and Bayesian Filters in Python* (free Jupyter book): https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python
- T. Barfoot, *State Estimation for Robotics* (Cambridge; free PDF on the author's site)

**Robotics middleware & simulation**
- ROS 2 Jazzy tutorials: https://docs.ros.org/en/jazzy/Tutorials.html
- Gazebo Harmonic docs: https://gazebosim.org/docs/harmonic/getstarted/
- PX4 user guide: https://docs.px4.io/main/en/ · ROS 2 guide: https://docs.px4.io/main/en/ros2/user_guide.html
- Jaeyoung Lim's Python offboard examples: https://github.com/Jaeyoung-Lim/px4-offboard

**Control & planning**
- PX4 controller diagrams: https://docs.px4.io/main/en/flight_stack/controller_diagrams.html
- Mellinger & Kumar, *Minimum Snap Trajectory Generation and Control for Quadrotors* (ICRA 2011)
- Beard & McLain, *Small Unmanned Aircraft: Theory and Practice* (Princeton, 2012)
- S. LaValle, *Planning Algorithms* (free): http://lavalle.pl/planning/

---

## Progress log

Tick a day when its acceptance check passes, not when you've read it.

- [ ] W1: D1 · D2 · D3 · D4 · D5 · D6 · D7
- [ ] W2: D8 · D9 · D10 · D11 · D12 · D13 · D14
- [ ] W3: D15 · D16 · D17 · D18 · D19 · D20 · D21
- [ ] W4: D22 · D23 · D24 · D25 · D26 · D27 · D28 · D29 · D30
