# Week 2 · Estimation: homographies, least squares, factor graphs, bundle adjustment

**Goal by Sunday:** you can write Gauss–Newton/LM from scratch, explain every factor in the workshop's GTSAM graphs, rebuild the S5B wall map, and run a ROS 2 node that localises the camera in that map at frame rate.

Use `conda activate drones` for Days 8–13 (offline). Day 14 is ROS (system Python + `~/venvs/ros`).

HZ book and PDF page numbers for every reading: [HZ_READING_MAP.md](HZ_READING_MAP.md) (PDF page = book page + 18).

---

## Day 8 · Homographies: DLT, normalisation, RANSAC

**Read (40 min)**
- HZ **2.3**: projective transformations (8 DoF, 4 points determine H).
- HZ **4.1–4.2**: DLT for H; algebraic vs geometric vs Sampson vs reprojection error. Sketch for yourself what each cost measures (in which image, along which direction).
- HZ **4.4**: normalising transformations. Read the "why": the condition number of AᵀA.
- HZ **4.7–4.8**: RANSAC, the adaptive number of samples `N = log(1−p)/log(1−(1−ε)^s)`, and the full automatic homography algorithm (Alg. 4.6).

**Lab (70 min) · `labs/day08_homography.py`**
1. `dlt_homography(x1, x2, normalize=True)` with SVD. Test on synthetic data; compare the error vs noise curves of normalised vs raw (with pixel coordinates ~1000, raw should fall apart).
2. `ransac_homography(x1, x2, thresh=2px)` with the adaptive N, then a final DLT on all inliers. Compare with `cv2.findHomography(..., cv2.RANSAC)` on the same data with 40 % outliers.
3. **Real images:** take two photos of a planar poster/wall (rotate the phone, don't translate much). ORB (`cv2.ORB_create(4000)`) + BFMatcher (Hamming, ratio test), your RANSAC H, `cv2.warpPerspective` → a 2-image panorama.
4. **Pose from a homography** (bridge to S4): for a printed ArUco, compute H from its 4 corners, then `[r₁ r₂ t] = λ K⁻¹H`, `r₃ = r₁ × r₂`, and re-orthonormalise R with SVD. Compare to `solvePnP` IPPE.

**Acceptance:** RANSAC recovers H to < 1 px with 40 % outliers; the panorama seam is visible but aligned; homography-pose matches PnP within a few mm / ~1°.

**Checkpoint**
- Why does a pure rotation of the camera (no translation) give an exact homography for *any* scene?
- With 4-point samples and 50 % outliers, how many RANSAC iterations for 99 % confidence?

---

## Day 9 · Least squares: Gauss–Newton and Levenberg–Marquardt (workshop S3)

**Read (40 min)**
- HZ **A5.1–A5.3**: linear least squares (normal equations, pseudo-inverse, SVD), homogeneous `min ‖Ax‖ s.t. ‖x‖=1`.
- HZ **A6.1–A6.2**: Newton, Gauss–Newton (`JᵀJ Δ = −Jᵀr`), gradient descent, **LM** (`(JᵀJ + λ diag) Δ = −Jᵀr`) and the λ update rule.
- HZ **4.5**: iterative minimisation for H (parameterisation, cost, initialisation).
- S3 notebook: *Beat the Optimizer* part 2 and P12. Note the sign conventions: `r = y − model` vs `r = model − y`.

**Lab (70 min) · `labs/day09_lsq.py`** (one generic solver you'll reuse)
1. Write `solve_lsq(residual_fn, x0, jac_fn=None, method='gn'|'lm', iters=50)`:
   - numerical Jacobian by central differences when `jac_fn` is None,
   - LM with multiplicative λ (×10 on failure, ÷10 on success), stop on `‖Δ‖ < 1e-10` or cost change < 1e-12,
   - return the history of cost and x.
2. Apply it to (a) S3 curve fit `y = a e^{bx}`, (b) S3 P12 trilateration, (c) a **circle fit** to noisy 2D points (centre + radius).
3. **Bad start:** run GN and LM from S3's bad start `(a, b) = (1.0, 0.0)`. Plot both trajectories on the cost contour. GN should struggle or diverge; LM shouldn't.
4. Check your answers against `scipy.optimize.least_squares(method='lm')`.
5. Analytic vs numeric Jacobian for the exponential fit: max abs difference < 1e-6.

**Acceptance:** all three problems converge with LM from bad starts; plot of cost vs iteration on a log scale shows quadratic convergence near the end for GN.

**Checkpoint**
- Why is JᵀJ an approximation of the Hessian, and when is the approximation good?
- What does λ → ∞ turn LM into? λ → 0?

---

## Day 10 · Robust estimation and uncertainty

**Read (40 min)**
- HZ **A6.8**: robust cost functions (Huber, Cauchy, Blake–Zisserman), and why squared error is fragile.
- HZ **5.1–5.3**: error in estimation, covariance of the estimate (5.3 is the Monte Carlo method your lab uses) `Σ = (JᵀΣ_meas⁻¹J)⁻¹` (forward/backward propagation).
- S3 *Relay Rematch* Step 3 text (Huber with k = 1.345, the flipped-photo story).

**Lab (70 min) · `labs/day10_robust.py`**
1. Add **IRLS** to your Day 9 solver: weights `w_i = ρ'(r_i)/r_i` for Huber and Cauchy; each iteration solves `JᵀWJ Δ = −JᵀWr`.
2. Line fit with 20 % gross outliers: compare plain LSQ, Huber, Cauchy and RANSAC. Plot all four lines.
3. **Covariance check, Monte Carlo vs analytic.** Trilateration (P12): add σ = 5 cm range noise, solve 2000 times, plot the scatter and overlay the 2σ ellipse from `(JᵀJ)⁻¹ σ²`. Move the sensor outside the triangle of beacons: what happens to the ellipse? (That's **geometric dilution of precision**, the same reason GPS is worse vertically.)
4. **Marker depth covariance:** with your Day 7 bag, compute the std of z at 1.5 m and compare with the first-order prediction from Day 7.

**Acceptance:** Monte Carlo and analytic ellipses agree to within ~10 %; Huber/Cauchy lines ignore the outliers.

**Checkpoint**
- Why is Huber still convex but Cauchy not, and what does that mean for initialisation?
- What is the Mahalanobis distance of a residual and why do robust kernels use it?

---

## Day 11 · Factor graphs and GTSAM (workshop S3)

**Read (40 min)**
- Dellaert & Kaess, *Factor Graphs for Robot Perception*, **ch. 1–2** (factor graphs, MAP inference as nonlinear least squares) and **§3.1–3.2** (sparsity, elimination; skim).
- GTSAM "Factor graphs and GTSAM: a hands-on introduction" (gtsam.org tutorials), Python examples: `Pose2SLAMExample.py`, `OdometryExample.py`.
- Solà, *Micro Lie theory* §IV (Jacobians on manifolds, the ⊕/⊖ "retract/local" ops). This is why GTSAM optimises in a 6-vector even though poses are 4×4.
- S3 P18 and Relay Rematch (re-read your solutions).

**Lab (70 min) · `labs/day11_gtsam.py`**
1. Redo **S3 P18** from scratch without the notebook: drifting square, loop closure, compare error before/after.
2. **Marginals:** `gtsam.Marginals(graph, result)`; draw 2σ covariance ellipses for x₀…x₄ before and after adding the loop closure. Where is uncertainty largest without the loop? After?
3. Bigger: a 10×10 m "lawnmower" flight, 60 poses, odometry with 1° heading bias + noise, 3 loop closures, 1 **wrong** loop closure. Solve with plain and Huber noise; plot both. Then try `gtsam.noiseModel.mEstimator.Cauchy`.
4. Same data with **`ISAM2`**, adding poses one at a time: time each update. That's how SLAM runs online.
5. Write in your notes the 4 moves of every GTSAM program (graph, initial values, optimise, read result) and which noise σ goes first in Pose3 (rotation!).

**Acceptance:** the wrong loop closure destroys the plain solution but not the robust one; ISAM2 updates stay roughly constant time.

**Checkpoint**
- What would happen without the prior on x₀? (gauge freedom; Day 13 again)
- Why is a factor graph sparse, and why does that matter for a 10 000-pose map?

---

## Day 12 · PnP in depth and multi-marker localisation (workshop S5)

**Read (40 min)**
- HZ **7.1–7.2** again, now as *pose* (K known): 6 unknowns, minimal 3 points (P3P) → linear (DLT/EPnP) → nonlinear refinement on reprojection error.
- HZ **A6.2** (LM) applied to the 6-vector `(rvec, t)`.
- S5 P20, P14 and the three Games; the Marker Detective idea (one moved marker ↔ a large per-marker residual).
- ➕ EPnP paper §3 (control points).

**Lab (75 min) · `labs/day12_pnp.py`**
1. `refine_pose(rvec, t, X, uv, K, dist)` using your **Day 9 LM** with residuals from `cv2.projectPoints` (it also returns the Jacobian w.r.t. rvec, t: use it and compare with numerical).
2. Start from a **bad** initial pose (20° off, 30 cm off) and from EPnP (`SOLVEPNP_EPNP`), compare with `cv2.solvePnPRefineLM`.
3. **Multi-marker board:** build the 4-marker pad from S5 (`S5/labs/s5_grid.json` or `pad.png`); one `solvePnP` with all 16 corners. Compare std-dev of the pose (live or on a recorded video) against single-marker PnP: by how much does the **sideways** error drop?
4. **Marker Detective, automated:** per-marker RMS residual after a joint solve; flag markers with RMS > 3× median; re-solve without them. Test by digitally shifting one marker's corners 15 px.
5. Re-run S5 Game 1 (AR cube) with your own `project()` and `refine_pose`.

**Acceptance:** your LM matches `solvePnPRefineLM` to < 1e-6 in the cost; multi-marker lateral σ is clearly smaller than single-marker σ.

**Checkpoint**
- Why does spreading points across the image improve PnP more than adding more points close together?
- Which 6 numbers does `solvePnPRefineLM` change (S5 bonus question)?

---

## Day 13 · Bundle adjustment and building a marker map (workshop S5 experiment + S5B)

**Read (40 min)**
- HZ **18.1**: bundle adjustment as the ML estimate of cameras and points. Note: "the solution is fixed only up to a gauge".
- HZ **A6.3**: sparse LM. Understand the block structure (camera block, point block, Schur complement). **A6.6** skim.
- Your S5 notebook *Experiment · Estimate the true marker positions with GTSAM*, steps 1–5, and S5B steps 3–5b. Open `S5_b_code/.../labs/wall_mapper.py` and `tello_drone/mapping/wall_mapper.py`: find where the graph is built.

**Lab (70 min) · `labs/day13_ba.py`**
1. **Synthetic BA:** 6 markers (24 corners) on a wall, 15 camera poses, 0.5 px noise. Factors: `GenericProjectionFactorCal3_S2(pixel, noise, X(k), L(j), cal)` per observation. Initialise with perturbed truth. Solve with LM.
2. **Gauge freedom, three ways:** (a) no prior → watch it fail or drift (indeterminant system), (b) a prior on one camera pose → scale still free! (c) prior on one camera + one known distance (S5 step 5b `CustomFactor`) or a prior on two landmarks. Explain each outcome.
3. **Your real data:** load `~/Downloads/S5_b_code/S5_code_b/cv_workshop_complete/notebooks/wall_photos.npz` and rebuild the wall map with *your own* graph code (use the notebook only to check). Report per-marker reprojection RMS and the side lengths of each marker (should equal the printed size).
4. Compare your map to the saved `wall_map.json`: rigid-align with Kabsch/Umeyama (your own; then check `navmap._fit_rigid`) and report the RMS corner difference.
5. Plot the Jacobian's sparsity pattern (`plt.spy`) for a 5-camera/20-point toy problem: see the arrowhead.

**Acceptance:** synthetic BA recovers corners to < 5 mm; your wall map agrees with the workshop map to roughly a centimetre.

**Checkpoint**
- How many gauge DoF does a calibrated monocular BA have, and how does a tape-measured distance remove one?
- Why is Schur-complementing out the points cheap?

---

## Day 14 · ROS 2 localisation node in the marker map (S5B step 6 / Tello `localization`)

**Read (30 min)**
- `tello_drone/localization/live_pose_multi.py` and `tello_drone/common/aruco_pose.py`: how a map of corners becomes `solvePnP` input.
- REP-105 again: who publishes `map → odom → base_link`, and why a camera localiser usually publishes `map → odom` instead of `map → base_link`.
- `visualization_msgs/MarkerArray` message.

**Lab (80 min) · `dc_vision/map_localizer_node.py`**
1. Parameter `map_file` (your Day 13 map JSON). On start, publish the markers as a latched (`TRANSIENT_LOCAL`) `MarkerArray` (thin cubes at each marker pose) on `/marker_map`.
2. Per frame: detect all markers, collect every known corner (3D map ↔ 2D pixel), `solvePnP` (SQPNP or ITERATIVE with a previous-frame initial guess) + your Day 12 outlier rejection.
3. Invert to the camera pose in the map; chain with the static `base_link → camera_optical_frame` (Day 6) to get `map → base_link`. Publish TF, `nav_msgs/Odometry` on `/vision/odom` and a `PoseWithCovarianceStamped` whose covariance is `σ²(JᵀJ)⁻¹` from the final solve (Day 10).
4. Add a quality gate: publish nothing if fewer than 2 markers or RMS > 2 px; log why.
5. Record a bag while walking the phone/webcam around the wall; replay it at 0.5× and inspect in rviz2 (MarkerArray + Odometry + TF).

**Acceptance:** rviz2 shows the wall and a camera pose that moves sensibly; standing still at a taped spot reproduces the S5B "Quick test" within a few cm.

**Week 2 review:** write one page in `notes/week2.md` linking S3 → S4 → S5 → S5B as *one* pipeline: calibration → single-marker PnP → chained map → BA → multi-marker localisation. Name the HZ section behind each step.
