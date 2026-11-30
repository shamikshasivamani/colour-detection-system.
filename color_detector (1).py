
"""
NH-PS-26: Real-Time Colour Detection System
Usage:
    python color_detector.py                 # webcam
    python color_detector.py --image a.jpg   # still image

Keys:  r/g/b/y = pick colour | c = custom HSV sliders | s = save screenshot | q = quit
Mouse: click anywhere to see the colour name at that point (bonus)
"""
import argparse
import os
import cv2
import numpy as np

# HSV ranges (OpenCV: H 0-179, S 0-255, V 0-255). Red wraps around, so it has two ranges.
PRESETS = {
    "Red":    [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (179, 255, 255))],
    "Green":  [((35, 80, 50), (85, 255, 255))],
    "Blue":   [((95, 120, 50), (130, 255, 255))],
    "Yellow": [((20, 100, 100), (35, 255, 255))],
}
KEYS = {ord("r"): "Red", ord("g"): "Green", ord("b"): "Blue", ord("y"): "Yellow"}
DRAW_BGR = {"Red": (0, 0, 255), "Green": (0, 200, 0), "Blue": (255, 0, 0),
            "Yellow": (0, 255, 255), "Custom": (255, 0, 255)}
MIN_AREA = 500  # ignore tiny noisy blobs

state = {"click": None}


def name_pixel(h, s, v):
    """Rough colour name for a single HSV pixel."""
    if v < 50:
        return "Black"
    if s < 40:
        return "White" if v > 200 else "Gray"
    if h < 10 or h >= 170:
        return "Red"
    if h < 20:
        return "Orange"
    if h < 35:
        return "Yellow"
    if h < 85:
        return "Green"
    if h < 100:
        return "Cyan"
    if h < 130:
        return "Blue"
    return "Purple"


def build_mask(hsv, ranges):
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lo, hi in ranges:
        mask |= cv2.inRange(hsv, np.array(lo), np.array(hi))
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def on_mouse(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        state["click"] = (x, y)


def make_trackbars():
    cv2.namedWindow("HSV Sliders")
    for name, init, mx in [("H low", 0, 179), ("H high", 179, 179),
                           ("S low", 0, 255), ("S high", 255, 255),
                           ("V low", 0, 255), ("V high", 255, 255)]:
        cv2.createTrackbar(name, "HSV Sliders", init, mx, lambda _: None)


def custom_ranges():
    g = lambda n: cv2.getTrackbarPos(n, "HSV Sliders")
    return [((g("H low"), g("S low"), g("V low")),
             (g("H high"), g("S high"), g("V high")))]


def process(frame, colour, custom):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    ranges = custom_ranges() if custom else PRESETS[colour]
    label = "Custom" if custom else colour
    mask = build_mask(hsv, ranges)

    out = frame.copy()
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if cv2.contourArea(c) < MIN_AREA:
            continue
        x, y, w, h = cv2.boundingRect(c)
        cv2.drawContours(out, [c], -1, DRAW_BGR[label], 2)
        cv2.putText(out, label, (x, max(y - 8, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, DRAW_BGR[label], 2)

    pct = 100.0 * np.count_nonzero(mask) / mask.size
    cv2.putText(out, f"{label} area: {pct:.1f}% of frame", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(out, "r/g/b/y: colour  c: sliders  s: save  q: quit", (10, out.shape[0] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # Bonus: name the colour where the user clicked
    if state["click"]:
        cx, cy = state["click"]
        if 0 <= cy < hsv.shape[0] and 0 <= cx < hsv.shape[1]:
            h, s, v = hsv[cy, cx]
            cv2.circle(out, (cx, cy), 6, (255, 255, 255), 2)
            cv2.putText(out, name_pixel(int(h), int(s), int(v)), (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
            cv2.putText(out, name_pixel(int(h), int(s), int(v)), (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    return out, mask, label


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", help="path to an image (default: webcam)")
    args = ap.parse_args()

    cap = None
    static = None
    if args.image:
        static = cv2.imread(args.image)
        if static is None:
            raise SystemExit(f"Could not read {args.image}")
    else:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise SystemExit("Could not open webcam")

    colour, custom = "Blue", False
    os.makedirs("screenshots", exist_ok=True)
    cv2.namedWindow("Colour Detection")
    cv2.setMouseCallback("Colour Detection", on_mouse)

    while True:
        if cap is not None:
            ok, frame = cap.read()
            if not ok:
                break
        else:
            frame = static.copy()

        out, mask, label = process(frame, colour, custom)
        cv2.imshow("Colour Detection", out)

        k = cv2.waitKey(1) & 0xFF
        if k == ord("q"):
            break
        elif k in KEYS:
            colour, custom = KEYS[k], False
        elif k == ord("c"):
            if not custom:
                make_trackbars()
            custom = True
        elif k == ord("s"):
            path = f"screenshots/{label}.png"
            cv2.imwrite(path, out)
            print("Saved", path)

    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()
if __name__ == "__main__":
    main()

