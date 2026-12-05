"""AprilTag 36h11 detection and pose for the HiFi rev 1.1 tracker, with a synthetic-render harness (FM-3 software).

Pipeline (one frame):
  1. cv2.aruco detection with DICT_APRILTAG_36h11 (OpenCV 4.12 here) and OpenCV's sub-pixel corner refinement;
  2. edge-line refinement (refine="edges", default): each side of the black border is located to sub-pixel accuracy
     along its normal by the area (first-moment) method, on a profile every 0.5 px along the middle 80% of the side;
     a straight line is fitted to each side and adjacent lines are intersected. This assumes straight edges, i.e. an
     undistorted image: pass the camera's distortion coefficients and the frame is undistorted first;
  3. cv2.solvePnP(..., flags=SOLVEPNP_IPPE_SQUARE) with the corner order IPPE_SQUARE requires, then
     cv2.solvePnPRefineLM on the same four corners (IPPE's closed-form solution alone leaves up to about 0.3 deg of
     rotation error on exact corners near frontal view; the iterative refinement removes most of it);
  4. optional multi-tag bundle: all corners of the detected tags of a planar plate layout go to one SOLVEPNP_IPPE
     solve plus Levenberg-Marquardt refinement.

Synthetic harness: a generated tag (black border edge TAG_SIZE_M, white quiet zone) is warped into a 1280 x 800
frame at a known pose at 0.40 m, super-sampled 4x and box-filtered, blurred, and given Gaussian intensity noise.
"Corner noise" displaces each rendered corner by a Gaussian of the given sigma in pixels (per axis) before the warp,
which is how the "1 px Gaussian noise" case is run: the detector then sees a tag whose corners are off by that
much. Results are DRYRUN, never measurements (CYCLE.md); FM-3 measures the real error through the goggle lens.

Usage:
  python3 hifi_tags.py --n 200 --seed 7 --corner-noise 1.0       # Monte Carlo summary to stdout (JSON)
  python3 hifi_tags.py --image frame.png                          # detect and print poses in one image
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field

import numpy as np

from hifi_common import EYES_IN_CAMERA_M, angle_between_deg, intrinsics_from_fov, rodrigues, rot_angle_deg, summary

try:
    import cv2
    HAVE_ARUCO = hasattr(cv2, "aruco") and hasattr(cv2.aruco, "DICT_APRILTAG_36h11") \
        and hasattr(cv2.aruco, "ArucoDetector")
except ImportError:          # the module imports without OpenCV; the functions that need it raise
    cv2 = None
    HAVE_ARUCO = False

# Tag size: designs/hifi/design.md section 11 FM-3, "5 cm 36h11 tag"; the TopoTag benchmark behind pose_err_deg used
# a tag with a 5 cm outer border (data/hifi-parts.yaml#topotag-apriltag-pose-benchmark notes). ASSUMED: read as the
# black-border edge (the aruco markerLength); TopoTag's "outer border" is ambiguous (black edge or white outer edge;
# if the white edge, the black edge would be 4 cm and every pose error somewhat larger). FM-3 prints its tag with a
# 5 cm black-border edge so the build matches this reading.
TAG_SIZE_M = 0.05
# Work distance of the pose term: designs/hifi/design.md section 6 (atan(1.402 mm / 400 mm)) and FM-3 (0.40 m).
TAG_DIST_M = 0.40

# Synthetic-render settings. None of these is sourced: each is ASSUMED until FM-3 replaces it.
RENDER_BLUR_SIGMA_PX = 0.6     # ASSUMED: optics + sensor blur of the OAK-D SR through the goggle lens (FM-3 MTF)
RENDER_NOISE_DN = 2.0          # ASSUMED: 8-bit temporal noise at bench light (FM-3 dark/flat frames)
RENDER_DARK_DN = 25            # ASSUMED: printed matte black under bench light
RENDER_LIGHT_DN = 230          # ASSUMED: printed white
RENDER_BACKGROUND_DN = 128     # ASSUMED: plate/fixture grey around the quiet zone
MAX_TILT_DEG = 30.0            # ASSUMED: out-of-plane tilt range of the tag on the bench
MAX_OFFAXIS_DEG = 15.0         # ASSUMED: tag centre within 15 deg of the camera axis
LEVER_ARMS_M = (0.0, 0.05, 0.10)  # ASSUMED: registered points 0, 50 and 100 mm from the tag centre (wells on a plate)
# ASSUMED: registered points 50 and 100 mm off the tag plane along its normal, both sides (a pipette tip above a
# tagged plate, a part standing off a tagged panel); replace with the procedure geometry. In-plane points are the
# most favourable direction for a near-frontal tag: its tilt error moves them mostly along the line of sight.
NORMAL_LEVER_ARMS_M = (0.05, 0.10)

# ASSUMED 4-tag plate for the bundle comparison: tag centres at (+/-55, +/-35) mm in the plate plane, one 36h11 id
# each. Replace with the printed tag-plate drawing (design.md section 10 step 2, "three tag plates").
PLATE_LAYOUT_M = {0: (-0.055, 0.035), 1: (0.055, 0.035), 2: (0.055, -0.035), 3: (-0.055, -0.035)}


@dataclass
class CameraConfig:
    """Pinhole camera. Defaults: data/sensing-compute-power.yaml#luxonis-oak-d-sr (OV9782 global shutter, res_h_px
    1280, res_v_px 800, camera_hfov_deg 80, camera_vfov_deg 55). Distortion is not in the record: real frames need
    FM-3's calibration (dist coefficients and K through the goggle lens; cv2.calibrateCamera's (1, 5) array is
    accepted). square_pixels (default True, ASSUMED: the record lists no pixel size): f from the 80 deg HFOV for
    both axes; the rounded 80 / 55 deg pair would give fy 768.4 against fx 762.7 px (0.7 %), and a square-pixel K
    implies a 55.3 deg VFOV."""
    width: int = 1280
    height: int = 800
    hfov_deg: float = 80.0
    vfov_deg: float = 55.0
    dist: tuple | np.ndarray | None = None
    square_pixels: bool = True
    K_override: np.ndarray | None = field(default=None, repr=False)

    @property
    def K(self) -> np.ndarray:
        if self.K_override is not None:
            return np.asarray(self.K_override, float)
        return intrinsics_from_fov(self.width, self.height, self.hfov_deg, self.vfov_deg, self.square_pixels)

    def px_per_deg_mean(self) -> float:
        """Resolution over FOV, the '16 px/deg' figure."""
        return self.width / self.hfov_deg

    def px_per_deg_centre(self) -> float:
        """Angular pixel density at the image centre of a rectilinear lens: fx x pi / 180."""
        return float(self.K[0, 0] * math.pi / 180.0)


@dataclass
class RenderConfig:
    supersample: int = 4
    blur_sigma_px: float = RENDER_BLUR_SIGMA_PX
    noise_dn: float = RENDER_NOISE_DN
    corner_noise_px: float = 0.0
    dark: int = RENDER_DARK_DN
    light: int = RENDER_LIGHT_DN
    background: int = RENDER_BACKGROUND_DN
    cell_px: int = 48          # source texture pixels per tag cell
    quiet_cells: int = 2       # white quiet zone around the black border, in cells


def _require_aruco():
    if not HAVE_ARUCO:
        raise RuntimeError("OpenCV with cv2.aruco.DICT_APRILTAG_36h11 is required")


def aruco_dictionary():
    _require_aruco()
    return cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)


def tag_object_points(size_m: float = TAG_SIZE_M, centre=(0.0, 0.0)) -> np.ndarray:
    """Black-border corners in the tag (or plate) frame, x right, y up, z out of the face, in the order aruco returns
    them and IPPE_SQUARE requires: top-left, top-right, bottom-right, bottom-left."""
    h = size_m / 2.0
    cx, cy = centre
    return np.array([[cx - h, cy + h, 0.0], [cx + h, cy + h, 0.0], [cx + h, cy - h, 0.0], [cx - h, cy - h, 0.0]])


# ------------------------------------------------------------------------------------------------------ poses
def facing_rotation(direction) -> np.ndarray:
    """Rotation (tag -> camera) of a tag whose face looks back along `direction` with its +y toward image up."""
    z_t = -np.asarray(direction, float) / np.linalg.norm(direction)
    up_cam = np.array([0.0, -1.0, 0.0])
    x_t = np.cross(up_cam, z_t)
    x_t /= np.linalg.norm(x_t)
    y_t = np.cross(z_t, x_t)
    return np.column_stack([x_t, y_t, z_t])


def sample_pose(rng: np.random.Generator, dist_m: float = TAG_DIST_M, max_tilt_deg: float = MAX_TILT_DEG,
                max_offaxis_deg: float = MAX_OFFAXIS_DEG):
    """A random tag pose with its centre dist_m from the camera, tilted out of plane by up to max_tilt_deg about a
    random in-plane axis and spun in plane by any angle."""
    off = math.radians(rng.uniform(0.0, max_offaxis_deg))
    az = rng.uniform(0.0, 2 * math.pi)
    d = np.array([math.sin(off) * math.cos(az), math.sin(off) * math.sin(az), math.cos(off)])
    tilt = math.radians(rng.uniform(0.0, max_tilt_deg))
    ax = rng.uniform(0.0, 2 * math.pi)
    spin = rng.uniform(0.0, 2 * math.pi)
    r = facing_rotation(d) @ rodrigues([tilt * math.cos(ax), tilt * math.sin(ax), 0.0]) @ rodrigues([0, 0, spin])
    return r, d * dist_m


# ---------------------------------------------------------------------------------------------------- render
class _TagTexture:
    """A generated 36h11 tag with its quiet zone, and the map from texture pixels to tag-plane metres."""

    def __init__(self, tag_id: int, size_m: float, rcfg: RenderConfig):
        d = aruco_dictionary()
        c = rcfg.cell_px
        marker = cv2.aruco.generateImageMarker(d, int(tag_id), 8 * c, borderBits=1)   # 6x6 bits + 1-cell border
        pad = rcfg.quiet_cells * c
        img = cv2.copyMakeBorder(marker, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=255).astype(np.float32)
        self.image = rcfg.dark + (rcfg.light - rcfg.dark) * (img / 255.0)
        self.n = self.image.shape[0]
        self.pad = pad
        s = size_m / (8 * c)
        # texture pixel centre (u, v) -> tag plane (x, y) in metres: x = (u + 0.5 - pad) s - L/2, y = L/2 - (...)
        self.A = np.array([[s, 0.0, (0.5 - pad) * s - size_m / 2], [0.0, -s, size_m / 2 - (0.5 - pad) * s],
                           [0.0, 0.0, 1.0]])
        # black-border corners in texture coordinates (pixel-centre convention), aruco order TL, TR, BR, BL
        lo, hi = pad - 0.5, pad + 8 * c - 0.5
        self.corners_tex = np.array([[lo, lo], [hi, lo], [hi, hi], [lo, hi]], np.float64)


_TEXTURES: dict = {}


def _texture(tag_id: int, size_m: float, rcfg: RenderConfig) -> _TagTexture:
    key = (int(tag_id), size_m, rcfg.cell_px, rcfg.quiet_cells, rcfg.dark, rcfg.light)
    if key not in _TEXTURES:
        _TEXTURES[key] = _TagTexture(tag_id, size_m, rcfg)
    return _TEXTURES[key]


def project(K: np.ndarray, R: np.ndarray, t: np.ndarray, X: np.ndarray) -> np.ndarray:
    Xc = (R @ np.asarray(X, float).T).T + t
    x = (K @ Xc.T).T
    return x[:, :2] / x[:, 2:3]


def render_tags(camera: CameraConfig, tags, rcfg: RenderConfig | None = None, rng: np.random.Generator | None = None,
                size_m: float = TAG_SIZE_M):
    """Render tags = [(tag_id, R, t), ...] (tag -> camera) into one frame.

    Returns (uint8 image, {tag_id: 4x2 drawn corners}, {tag_id: 4x2 ideal corners}). Drawn corners differ from the
    ideal projection only by rcfg.corner_noise_px."""
    _require_aruco()
    rcfg = rcfg or RenderConfig()
    rng = rng or np.random.default_rng(0)
    K = camera.K
    W, H = camera.width, camera.height
    frame = np.full((H, W), float(rcfg.background), np.float32)
    drawn, ideal = {}, {}
    ss = rcfg.supersample
    ux0, uy0, ux1, uy1 = W, H, 0, 0
    for tag_id, R, t in tags:
        tex = _texture(tag_id, size_m, rcfg)
        obj = tag_object_points(size_m)
        c_ideal = project(K, R, t, obj)
        c_drawn = c_ideal + (rng.normal(0.0, rcfg.corner_noise_px, c_ideal.shape) if rcfg.corner_noise_px > 0 else 0)
        Hm = cv2.getPerspectiveTransform(tex.corners_tex.astype(np.float32), c_drawn.astype(np.float32))
        box = np.array([[-0.5, -0.5, 1], [tex.n - 0.5, -0.5, 1], [tex.n - 0.5, tex.n - 0.5, 1],
                        [-0.5, tex.n - 0.5, 1]], float).T
        p = Hm @ box
        p = p[:2] / p[2]
        x0 = max(int(math.floor(p[0].min())) - 3, 0)
        y0 = max(int(math.floor(p[1].min())) - 3, 0)
        x1 = min(int(math.ceil(p[0].max())) + 4, W)
        y1 = min(int(math.ceil(p[1].max())) + 4, H)
        if x1 <= x0 or y1 <= y0:
            continue
        w, h = x1 - x0, y1 - y0
        S = np.array([[ss, 0.0, (ss - 1) / 2.0 - ss * x0], [0.0, ss, (ss - 1) / 2.0 - ss * y0], [0.0, 0.0, 1.0]])
        Hh = S @ Hm
        hi_img = cv2.warpPerspective(tex.image, Hh, (w * ss, h * ss), flags=cv2.INTER_LINEAR,
                                     borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        hi_mask = cv2.warpPerspective(np.ones_like(tex.image), Hh, (w * ss, h * ss), flags=cv2.INTER_LINEAR,
                                      borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lo_img = cv2.resize(hi_img, (w, h), interpolation=cv2.INTER_AREA)
        lo_mask = cv2.resize(hi_mask, (w, h), interpolation=cv2.INTER_AREA)
        roi = frame[y0:y1, x0:x1]
        frame[y0:y1, x0:x1] = roi * (1.0 - lo_mask) + lo_img
        drawn[tag_id], ideal[tag_id] = c_drawn, c_ideal
        ux0, uy0, ux1, uy1 = min(ux0, x0), min(uy0, y0), max(ux1, x1), max(uy1, y1)
    # Blur and noise are applied to the tags' bounding box plus a margin; the flat background outside it stays
    # noise-free (it holds no edges, and the full-frame noise draw would triple the render time).
    if ux1 > ux0 and uy1 > uy0:
        m = 8
        x0, y0, x1, y1 = max(ux0 - m, 0), max(uy0 - m, 0), min(ux1 + m, W), min(uy1 + m, H)
        roi = frame[y0:y1, x0:x1]
        if rcfg.blur_sigma_px > 0:
            roi = cv2.GaussianBlur(roi, (0, 0), rcfg.blur_sigma_px, borderType=cv2.BORDER_REPLICATE)
        if rcfg.noise_dn > 0:
            roi = roi + rcfg.noise_dn * rng.standard_normal(roi.shape, dtype=np.float32)
        frame[y0:y1, x0:x1] = roi
    return np.clip(np.round(frame), 0, 255).astype(np.uint8), drawn, ideal


# ------------------------------------------------------------------------------------------------ refinement
def refine_corners_edges(img: np.ndarray, corners, iters: int = 2, step: float = 0.25) -> np.ndarray:
    """Sub-pixel corners from straight-line fits to the four outer edges of the black border.

    For each side, profiles are sampled along the outward normal (dark inside, light outside). The edge offset is the
    area method: for a monotone step blurred by any symmetric PSF, the integral of (1 - normalised intensity) across
    the window equals the distance from the window start to the edge. Lines are fitted by total least squares with a
    3-sigma rejection, and adjacent lines intersected."""
    f = img.astype(np.float32)
    c = np.asarray(corners, float).reshape(4, 2).copy()
    for _ in range(iters):
        cen = c.mean(axis=0)
        lines = []
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            length = float(np.linalg.norm(b - a))
            if length < 8:
                return c
            d = (b - a) / length
            n = np.array([-d[1], d[0]])
            if np.dot(n, (a + b) / 2 - cen) < 0:
                n = -n
            r = min(4.0, 0.45 * length / 8.0)            # stay inside the one-cell black border
            margin = max(2.0, 0.1 * length)              # keep away from the corners
            s = np.arange(margin, length - margin, 0.5)
            o = np.arange(-r, r + 1e-9, step)
            P = a[None, None, :] + s[:, None, None] * d[None, None, :] + o[None, :, None] * n[None, None, :]
            prof = cv2.remap(f, P[..., 0].astype(np.float32), P[..., 1].astype(np.float32), cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_REPLICATE)
            k = max(2, int(round(1.0 / step)))
            dark = prof[:, :k].mean(axis=1, keepdims=True)
            light = prof[:, -k:].mean(axis=1, keepdims=True)
            span = light - dark
            good = span[:, 0] > 10.0
            u = (prof - dark) / np.where(np.abs(span) < 1e-6, 1.0, span)
            w = np.full(o.size, step)
            w[0] = w[-1] = step / 2.0
            e = ((1.0 - u) * w).sum(axis=1) - r
            pts = (a[None, :] + s[:, None] * d[None, :] + e[:, None] * n[None, :])[good]
            if len(pts) < 4:
                return c
            mu, dirv = pts.mean(axis=0), d
            for _k in range(2):
                mu = pts.mean(axis=0)
                q = pts - mu
                _, vec = np.linalg.eigh(q.T @ q)          # 2x2 scatter: largest eigenvector = line direction
                dirv, nn = vec[:, 1], vec[:, 0]
                res = (pts - mu) @ nn
                sd = max(1.4826 * float(np.median(np.abs(res))), 0.02)
                keep = np.abs(res) < 3 * sd + 0.05
                if keep.sum() < 4:
                    break
                pts = pts[keep]
            lines.append((mu, dirv))
        new = []
        for i in range(4):
            (p1, d1), (p2, d2) = lines[(i - 1) % 4], lines[i]
            A = np.column_stack([d1, -d2])
            if abs(np.linalg.det(A)) < 1e-9:
                return c
            sol = np.linalg.solve(A, p2 - p1)
            new.append(p1 + sol[0] * d1)
        c = np.array(new)
    return c


# ------------------------------------------------------------------------------------------------- detection
@dataclass
class TagPose:
    tag_id: int
    corners: np.ndarray        # 4x2, aruco order, after refinement
    R: np.ndarray              # tag -> camera
    t: np.ndarray              # tag centre in camera frame, metres
    reproj_rms_px: float


class TagPoseEstimator:
    """Detect 36h11 tags and estimate each tag's pose; optionally fuse a planar multi-tag plate."""

    def __init__(self, camera: CameraConfig | None = None, size_m: float = TAG_SIZE_M, refine: str = "edges",
                 refine_lm: bool = True):
        _require_aruco()
        self.camera = camera or CameraConfig()
        self.size_m = size_m
        self.refine = refine
        self.refine_lm = refine_lm
        params = cv2.aruco.DetectorParameters()
        params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        self.detector = cv2.aruco.ArucoDetector(aruco_dictionary(), params)
        self.K = self.camera.K
        self._maps = None

    def _undistort(self, img):
        d = None if self.camera.dist is None else np.asarray(self.camera.dist, float).ravel()
        if d is None or d.size == 0 or not np.any(d):
            return img
        if self._maps is None:
            self._maps = cv2.initUndistortRectifyMap(self.K, d, None, self.K,
                                                     (self.camera.width, self.camera.height), cv2.CV_32FC1)
        return cv2.remap(img, self._maps[0], self._maps[1], cv2.INTER_LINEAR)

    def detect(self, img: np.ndarray) -> dict:
        """{tag_id: 4x2 corners} in the (undistorted) image."""
        if img.ndim == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img = self._undistort(img)
        corners, ids, _ = self.detector.detectMarkers(img)
        out = {}
        if ids is None:
            return out
        for c, i in zip(corners, ids.ravel(), strict=True):
            c = c.reshape(4, 2).astype(float)
            if self.refine == "edges":
                c = refine_corners_edges(img, c)
            out[int(i)] = c
        return out

    def pose_from_corners(self, tag_id: int, corners: np.ndarray) -> TagPose:
        obj = tag_object_points(self.size_m)
        img_pts = np.asarray(corners, np.float64).reshape(4, 1, 2)
        ok, rv, tv = cv2.solvePnP(obj, img_pts, self.K, None, flags=cv2.SOLVEPNP_IPPE_SQUARE)
        if not ok:
            raise RuntimeError("solvePnP failed")
        if self.refine_lm:
            rv, tv = cv2.solvePnPRefineLM(obj, img_pts, self.K, None, rv, tv)
        R = rodrigues(rv.ravel())
        t = tv.ravel()
        rms = float(np.sqrt(np.mean(np.sum((project(self.K, R, t, obj) - corners) ** 2, axis=1))))
        return TagPose(tag_id, np.asarray(corners), R, t, rms)

    def estimate(self, img: np.ndarray) -> list[TagPose]:
        return [self.pose_from_corners(i, c) for i, c in sorted(self.detect(img).items())]

    def estimate_plate(self, img_or_corners, layout: dict = PLATE_LAYOUT_M):
        """Pose of a planar plate carrying tags at layout {id: (x, y)} (plate frame, metres). Returns (R, t, n_tags)
        or None. Uses every corner of every detected layout tag: SOLVEPNP_IPPE, then solvePnPRefineLM."""
        dets = self.detect(img_or_corners) if isinstance(img_or_corners, np.ndarray) else img_or_corners
        obj, img = [], []
        for i, c in dets.items():
            if i in layout:
                obj.append(tag_object_points(self.size_m, layout[i]))
                img.append(np.asarray(c, float))
        if not obj:
            return None
        obj = np.vstack(obj)
        img = np.vstack(img)
        ok, rv, tv = cv2.solvePnP(obj, img.reshape(-1, 1, 2), self.K, None, flags=cv2.SOLVEPNP_IPPE)
        if not ok:
            return None
        rv, tv = cv2.solvePnPRefineLM(obj, img.reshape(-1, 1, 2), self.K, None, rv, tv)
        return rodrigues(rv.ravel()), tv.ravel(), len(obj) // 4


# ------------------------------------------------------------------------------------------------- metrics
def registration_errors_deg(R_true, t_true, R_est, t_est, points_tag: np.ndarray, eyes=None) -> np.ndarray:
    """Overlay error at each eye for each registered point: the angle at the eye between the true point and the point
    placed with the estimated pose. points_tag is (n, 3) in the tag (or plate) frame. Returns (n_eyes * n,)."""
    eyes = EYES_IN_CAMERA_M if eyes is None else eyes
    Xt = (R_true @ points_tag.T).T + t_true
    Xe = (R_est @ points_tag.T).T + t_est
    out = [angle_between_deg(Xt - e, Xe - e) for e in eyes.values()]
    return np.concatenate(out)


def lever_points(lever_m: float) -> np.ndarray:
    """Points in the tag plane: the centre (lever 0) or 4 points lever_m from it along +/-x and +/-y."""
    if lever_m == 0:
        return np.zeros((1, 3))
    return np.array([[lever_m, 0, 0], [-lever_m, 0, 0], [0, lever_m, 0], [0, -lever_m, 0]], float)


def normal_points(lever_m: float) -> np.ndarray:
    """Points lever_m off the tag plane along its normal, in front of it (toward the camera) and behind it."""
    return np.array([[0, 0, lever_m], [0, 0, -lever_m]], float)


class _OneThread:
    """Run OpenCV single-threaded inside the Monte Carlo loops (many small images: threads only contend), and restore
    the caller's setting afterwards."""

    def __enter__(self):
        self.n = cv2.getNumThreads()
        cv2.setNumThreads(1)

    def __exit__(self, *exc):
        cv2.setNumThreads(self.n)


TILT_BINS_DEG = ((0, 10), (10, 20), (20, 30))


def tilt_deg(R: np.ndarray, t: np.ndarray) -> float:
    """Angle between the tag normal and the line of sight to the tag centre."""
    return math.degrees(math.acos(min(1.0, abs(float(R[:, 2] @ (-t / np.linalg.norm(t)))))))


def monte_carlo_single(n: int = 200, seed: int = 7, corner_noise_px: float = 1.0, camera: CameraConfig | None = None,
                       rcfg: RenderConfig | None = None, refine: str = "edges", dist_m: float = TAG_DIST_M,
                       levers=LEVER_ARMS_M, normal_levers=NORMAL_LEVER_ARMS_M, tag_id: int = 0,
                       refine_lm: bool = True) -> dict:
    """Render n single-tag frames at dist_m with a fixed seed and compare the estimated pose with the truth.

    Reported: rotation error (overall and by tilt); tag-centre position error (total, along the line of sight,
    lateral); two angle readings of the position error at 400 mm: atan(lateral / 400 mm), the reading design.md
    section 6 and the params.yaml pose_err_deg note give TopoTag's 1.402 mm ("a lateral error at 400 mm"), and
    atan(total / 400 mm); and the overlay error at each eye for points 0, 50 and 100 mm from the tag centre in the
    tag plane (pooled over both eyes and, off-centre, 4 points) and 50 and 100 mm off the plane along its normal
    (both eyes, both sides)."""
    camera = camera or CameraConfig()
    rcfg = RenderConfig(**{**(rcfg or RenderConfig()).__dict__, "corner_noise_px": corner_noise_px})
    est = TagPoseEstimator(camera, refine=refine, refine_lm=refine_lm)
    rng = np.random.default_rng(seed)
    rot, pos, depth, lat, budget_style, budget_lat, corner_err, tilts, missed = [], [], [], [], [], [], [], [], 0
    reg = {lv: [] for lv in levers}
    reg_n = {lv: [] for lv in normal_levers}
    with _OneThread():
        for _ in range(n):
            R, t = sample_pose(rng, dist_m)
            img, drawn, _ = render_tags(camera, [(tag_id, R, t)], rcfg, rng)
            dets = est.detect(img)
            if tag_id not in dets:
                missed += 1
                continue
            p = est.pose_from_corners(tag_id, dets[tag_id])
            corner_err.append(float(np.linalg.norm(p.corners - drawn[tag_id], axis=1).mean()))
            tilts.append(tilt_deg(R, t))
            rot.append(rot_angle_deg(p.R, R))
            dt = p.t - t
            los = t / np.linalg.norm(t)
            pos.append(1000 * np.linalg.norm(dt))
            depth.append(1000 * abs(float(dt @ los)))
            lat.append(1000 * float(np.linalg.norm(dt - (dt @ los) * los)))
            budget_style.append(math.degrees(math.atan(np.linalg.norm(dt) / 0.400)))
            budget_lat.append(math.degrees(math.atan(lat[-1] / 1000 / 0.400)))
            for lv in levers:
                reg[lv].extend(registration_errors_deg(R, t, p.R, p.t, lever_points(lv)).tolist())
            for lv in normal_levers:
                reg_n[lv].extend(registration_errors_deg(R, t, p.R, p.t, normal_points(lv)).tolist())
    rot_a, tilt_a = np.array(rot), np.array(tilts)
    by_tilt = {f"{lo}-{hi}": summary(rot_a[(tilt_a >= lo) & (tilt_a < hi)]) for lo, hi in TILT_BINS_DEG}
    return {
        "n_renders": n, "seed": seed, "corner_noise_px": corner_noise_px, "refine": refine, "refine_lm": refine_lm,
        "dist_m": dist_m, "blur_sigma_px": rcfg.blur_sigma_px, "noise_dn": rcfg.noise_dn, "detected": n - missed,
        "detector_corner_err_px": summary(corner_err),
        "rotation_err_deg": summary(rot), "rotation_err_deg_by_tilt": by_tilt,
        "rotation_err_n_above_0p05_deg": int((rot_a > 0.05).sum()),
        "rotation_err_n_above_0p05_deg_by_tilt": {f"{lo}-{hi}": int(((rot_a > 0.05) & (tilt_a >= lo) & (tilt_a < hi)).sum())
                                                  for lo, hi in TILT_BINS_DEG},
        "position_err_mm": summary(pos), "depth_err_mm": summary(depth), "lateral_err_mm": summary(lat),
        "budget_style_deg_atan_pos_over_400mm": summary(budget_style),
        "budget_style_deg_atan_lateral_over_400mm": summary(budget_lat),
        "registration_deg_by_lever_mm": {str(int(round(lv * 1000))): summary(reg[lv]) for lv in levers},
        "registration_deg_by_normal_lever_mm": {str(int(round(lv * 1000))): summary(reg_n[lv]) for lv in normal_levers},
    }


def monte_carlo_plate(n: int = 200, seed: int = 7, corner_noise_px: float = 1.0, camera: CameraConfig | None = None,
                      rcfg: RenderConfig | None = None, dist_m: float = TAG_DIST_M, layout: dict = PLATE_LAYOUT_M,
                      levers=LEVER_ARMS_M, normal_levers=NORMAL_LEVER_ARMS_M) -> dict:
    """Same as monte_carlo_single for an ASSUMED 4-tag plate (PLATE_LAYOUT_M) fused in one PnP solve. The plate
    centre is dist_m from the camera and within 5 deg of its axis (the 4 tags span 160 mm); levers are measured from
    the plate centre."""
    camera = camera or CameraConfig()
    rcfg = RenderConfig(**{**(rcfg or RenderConfig()).__dict__, "corner_noise_px": corner_noise_px})
    est = TagPoseEstimator(camera)
    rng = np.random.default_rng(seed)
    rot, missed, ntags = [], 0, []
    reg = {lv: [] for lv in levers}
    reg_n = {lv: [] for lv in normal_levers}
    with _OneThread():
        for _ in range(n):
            R, t = sample_pose(rng, dist_m, max_offaxis_deg=5.0)
            tags = [(i, R, t + R @ np.array([x, y, 0.0])) for i, (x, y) in layout.items()]
            img, _, _ = render_tags(camera, tags, rcfg, rng)
            res = est.estimate_plate(img, layout)
            if res is None:
                missed += 1
                continue
            Re, te, k = res
            ntags.append(k)
            rot.append(rot_angle_deg(Re, R))
            for lv in levers:
                reg[lv].extend(registration_errors_deg(R, t, Re, te, lever_points(lv)).tolist())
            for lv in normal_levers:
                reg_n[lv].extend(registration_errors_deg(R, t, Re, te, normal_points(lv)).tolist())
    return {
        "n_renders": n, "seed": seed, "corner_noise_px": corner_noise_px, "dist_m": dist_m,
        "layout_m": {str(k): v for k, v in layout.items()}, "detected": n - missed,
        "mean_tags_used": float(np.mean(ntags)) if ntags else 0.0,
        "rotation_err_deg": summary(rot),
        "registration_deg_by_lever_mm": {str(int(round(lv * 1000))): summary(reg[lv]) for lv in levers},
        "registration_deg_by_normal_lever_mm": {str(int(round(lv * 1000))): summary(reg_n[lv]) for lv in normal_levers},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--corner-noise", type=float, default=1.0, help="Gaussian corner noise, px (per axis)")
    ap.add_argument("--refine", choices=["edges", "subpix"], default="edges")
    ap.add_argument("--plate", action="store_true", help="4-tag plate bundle instead of a single tag")
    ap.add_argument("--image", help="detect tags in this image file and print their poses")
    a = ap.parse_args(argv)
    if a.image:
        img = cv2.imread(a.image, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise SystemExit(f"cannot read {a.image}")
        est = TagPoseEstimator(CameraConfig(width=img.shape[1], height=img.shape[0]), refine=a.refine)
        print(json.dumps([{"id": p.tag_id, "t_m": p.t.tolist(), "R": p.R.tolist(), "rms_px": p.reproj_rms_px}
                          for p in est.estimate(img)], indent=1))
        return
    fn = monte_carlo_plate if a.plate else monte_carlo_single
    kw = {} if a.plate else {"refine": a.refine}
    print(json.dumps({"DRYRUN": True, **fn(n=a.n, seed=a.seed, corner_noise_px=a.corner_noise, **kw)}, indent=1))


if __name__ == "__main__":
    main()
