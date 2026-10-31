# HZ reading map: exact pages for every day

Book: Hartley & Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed.
File: `~/Downloads/Richard_Hartley_Andrew_Zisserman-Multiple_View_Geometry_in_Computer_Vision-EN.pdf` (673 pages)

**PDF page = book page + 18** (checked from ch. 1 through the appendices). In most PDF viewers you can type the PDF page into the page box, e.g. book p. 163 → PDF p. 181.

How to read: **Read** = work through it with pen and paper and derive the boxed results; **Skim** = know what's there and what the result is.

Total core reading ≈ 230 book pages over 30 days, roughly a third of the book.

---

## Week 1 · Single-camera geometry

| Day | Section | Book pp. | PDF pp. | Mode | Why it matters here |
|---|---|---|---|---|---|
| 1 | 2.1 Planar geometry + 2.2 The 2D projective plane | 25–32 | 43–50 | Read | Homogeneous points/lines, `l = x × x'`, points at infinity |
| 1 | 2.4 A hierarchy of transformations | 37–44 | 55–62 | Read | Euclidean ⊂ similarity ⊂ affine ⊂ projective, invariants |
| 1 | 3.1 Points and projective transformations (3D) | 65–66 | 83–84 | Read | The 4×4 transform you used in S1 |
| 1 | A4.3 Representations of rotation matrices | 583–584 | 601–602 | Skim | Angle-axis/Rodrigues, quaternions |
| 2 | 6.1 Finite cameras | 153–158 | 171–176 | Read | K, `P = K R [I \| −C]`: S1 P9/P21 |
| 2 | 6.2 The projective camera (6.2.1 anatomy p. 158; **6.2.4 decomposition p. 163**) | 158–166 | 176–184 | Read | Columns/rows of P, `PC = 0`, recovering K, R, C |
| 2 | A4.1.1 Givens rotations and RQ decomposition | 579–580 | 597–598 | Skim | The algorithm behind 6.2.4 |
| 3 | 4.1 The DLT algorithm | 88–93 | 106–111 | Read | `Ah = 0` by SVD |
| 3 | 4.4 Transformation invariance and normalization (Alg. 4.2 p. 109) | 104–110 | 122–128 | Read | Why normalisation is mandatory |
| 3 | 7.1 Basic equations + 7.2 Geometric error | 178–184 | 196–202 | Read | Camera resection from 3D↔2D |
| 3 | 7.4 Radial distortion | 189–193 | 207–211 | Read | The S2 P3 distortion model |
| 3 | 8.5.1 The image of the absolute conic | 209–211 | 227–229 | Read | ω = (KKᵀ)⁻¹ |
| 3 | **Example 8.18** A simple calibration device | 211 | 229 | Read | Zhang's plane-based calibration, in HZ form |
| 7 | 8.1 (intro + 8.1.1 On planes) | 195–196 | 213–214 | Read | A plane maps to the image by a homography: why one marker gives pose |
| 7 | 5.1 Bounds on performance + 5.2 Covariance (5.2.1 p. 139) | 132–149 | 150–167 | Skim | σ propagation behind S4 P19(b) |

## Week 2 · Estimation and optimisation

| Day | Section | Book pp. | PDF pp. | Mode | Why it matters here |
|---|---|---|---|---|---|
| 8 | 2.3 Projective transformations | 32–37 | 50–55 | Read | H has 8 DoF |
| 8 | 4.1 DLT + 4.2 Different cost functions | 88–102 | 106–120 | Read | Algebraic vs geometric vs Sampson error |
| 8 | 4.4 Normalization (again) | 104–110 | 122–128 | Re-read | |
| 8 | 4.7 Robust estimation (RANSAC, 4.7.1 p. 117) | 116–123 | 134–141 | Read | Sample count formula |
| 8 | 4.8 Automatic computation of a homography (Alg. 4.6 p. 123) | 123–127 | 141–145 | Read | The full matching pipeline |
| 9 | A5.1 Linear equations · A5.2 Pseudo-inverse · A5.3 Homogeneous LSQ | 588–593 | 606–611 | Read | Normal equations, SVD solutions |
| 9 | A6.1 Newton iteration · A6.2 Levenberg–Marquardt | 597–602 | 615–620 | Read | GN and LM: S3 *Beat the Optimizer* |
| 9 | 4.5 Iterative minimization methods | 110–115 | 128–133 | Read | Parameterisation, cost, initialisation |
| 10 | 4.7 Robust estimation (again) | 116–123 | 134–141 | Re-read | |
| 10 | A6.8 Robust cost functions | 616–623 | 634–641 | Read | Huber/Cauchy: S3 Relay Rematch step 3 |
| 10 | 5.2 Covariance of the estimated transformation | 138–149 | 156–167 | Read | `Σ = (JᵀΣ⁻¹J)⁻¹`, forward/backward propagation |
| 10 | 5.3 Monte Carlo estimation of covariance | 149–150 | 167–168 | Read | What your lab does |
| 11 | A6.3 A sparse LM algorithm | 602–607 | 620–625 | Skim | Why factor graphs are fast |
| 12 | 7.1–7.2 (again, as pose with known K) | 178–184 | 196–202 | Re-read | PnP = resection with K known |
| 12 | A6.2 LM (again) | 600–602 | 618–620 | Re-read | Applied to `(rvec, t)` |
| 13 | 18.1 Projective reconstruction: bundle adjustment | 434–436 | 452–454 | Read | The BA cost and gauge |
| 13 | A6.3 Sparse LM | 602–607 | 620–625 | Read | Block structure, Schur complement |
| 13 | A6.6 Sparse LM for multi-image BA | 611–613 | 629–631 | Skim | |

## Week 3 · Two-view geometry

| Day | Section | Book pp. | PDF pp. | Mode | Why it matters here |
|---|---|---|---|---|---|
| 15 | 9.1 Epipolar geometry + 9.2 The fundamental matrix (9.2.1 geometric derivation p. 242) | 239–247 | 257–265 | Read | `x'ᵀFx = 0`, epipoles, rank 2 |
| 15 | 11.1 Basic equations + 11.2 Normalized 8-point (Alg. 11.1 p. 282) | 279–282 | 297–300 | Read | Your 8-point implementation |
| 15 | 11.4 Geometric distance + 11.5 Evaluation | 284–290 | 302–308 | Skim | Sampson error, gold standard |
| 15 | 11.6 Automatic computation of F (Alg. 11.4 p. 291) | 290–293 | 308–311 | Read | RANSAC for F |
| 15 | 11.9 Degeneracies | 295–297 | 313–315 | Read | The flat-poster degeneracy demo |
| 16 | 9.6 The essential matrix (**9.6.2 extraction of cameras p. 258**) | 257–259 | 275–277 | Read | `E = [t]ₓR`, the 4 solutions |
| 16 | 12.1 Problem statement + 12.2 Linear triangulation | 310–313 | 328–331 | Read | Your `triangulate_dlt` |
| 16 | 12.3–12.5 Geometric error, Sampson, optimal solution | 313–321 | 331–339 | Skim | Know the optimal method exists |
| 16 | 10.1 Outline + 10.2 Reconstruction ambiguity | 262–266 | 280–284 | Skim | Why monocular scale is lost |
| 17 | 9.6, 11.6, 12.2 (applied in VO) | — | — | Re-read as needed | |
| 18 | Appendix 2 Gaussian and χ² distributions | 565–567 | 583–585 | Read | Covariance, Mahalanobis, the χ² gate |

## Week 4 · Flying

| Day | Section | Book pp. | PDF pp. | Mode | Why it matters here |
|---|---|---|---|---|---|
| 27 | 8.1.1 On planes (again) | 196 | 214 | Re-read | The landing pad is a plane |
| 27 | 13.1 Homographies given the plane and vice versa | 326–329 | 344–347 | Read | Plane-induced homography `H = K(R − tnᵀ/d)K⁻¹` |

---

## Chapters left for later (with pages)

| Chapter | Book pp. | PDF pp. | Read it when… |
|---|---|---|---|
| 1 A tour of multiple view geometry | 1–24 | 19–42 | **Now, as a one-sitting overview (optional, ~1 h)**. It's a no-equations preview of the whole book |
| 2.5–2.10 (1D geometry, affine/metric rectification, conics) | 44–64 | 62–82 | You rectify images or measure from a single view |
| 3.2–3.8 (planes, lines, quadrics, absolute conic) | 66–85 | 84–103 | Before ch. 19 auto-calibration |
| 6.3 Cameras at infinity | 166–174 | 184–192 | Long-focal-length / telephoto cameras |
| 8.6–8.10 Vanishing points, single-view reconstruction | 213–233 | 231–251 | Measuring from one photo |
| 11.12 Image rectification | 302–308 | 320–326 | Stereo depth maps |
| 13.2–13.4 Plane-induced homographies, H∞ | 329–340 | 347–358 | Plane + parallax methods |
| 14 Affine epipolar geometry | 344–360 | 362–378 | Weak-perspective cameras |
| 15–16 Trifocal tensor | 365–406 | 383–424 | Three-view matching, line reconstruction |
| 17 N-linearities | 411–432 | 429–450 | Theory of multi-view constraints |
| 18.2–18.6 Factorisation, sequences | 436–456 | 454–474 | Batch SfM from video |
| 19 Auto-calibration | 458–497 | 476–515 | Uncalibrated / internet-photo SfM |
| 20–22 Duality, Cheirality, Degenerate configurations | 502–558 | 520–576 | Debugging reconstructions that fail for geometric reasons |
