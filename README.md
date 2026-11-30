# Real-Time Colour Detection System (NH-PS-26)

NexusHack 2026 · Basic Computer Vision · Beginner

Detects a selected colour in an image or a live webcam feed, outlines and labels the matching regions, and shows how much of the frame that colour covers.

## Features
- Webcam feed **and** image upload
- Choose red, green, blue or yellow, or tune **HSV sliders** for a custom colour
- Outlines and labels around matching regions
- Percentage of the frame covered by the colour
- **Bonus:** click a point to get the colour name and its HSV values
- Screenshot saving for each colour
- Filters out small noisy regions, skin tones and shadows

## Two versions
| Version | File | Tech |
|---|---|---|
| Python app | `color_detector_app.py` | Python, OpenCV, NumPy |
| Browser app (no install) | `index.html` | HTML, CSS, JavaScript |

## Run the Python app
```
pip install -r requirements.txt
python color_detector_app.py
```
Keys (click the "Colour Detection" window first):

| Key | Action |
|---|---|
| `w` | Use webcam |
| `o` | Upload an image |
| `r` `g` `b` `y` | Choose colour |
| `c` | HSV sliders |
| `m` | Show or hide mask |
| `s` | Save screenshot |
| `q` | Quit |

You can also start with an image: `python color_detector_app.py --image photo.jpg`

## Run the browser app
Open `index.html` in Chrome or Edge, then click **Start webcam** or **Upload image**.

## How it works
1. Convert each frame from BGR to **HSV**, which separates colour from brightness so detection holds up under different lighting.
2. Create a **mask** with `cv2.inRange` that keeps only pixels in the chosen colour range (red uses two hue ranges because hue wraps around).
3. Clean the mask with morphological opening and closing.
4. Find regions with `cv2.findContours`, ignoring very small ones.
5. Draw outlines and labels, and compute the coverage percentage (coloured pixels / total pixels).

## Limitations
Lighting changes, glare, shadows, and transparent objects can affect detection. The HSV sliders let users tune the ranges.

## Screenshots
Add the screenshots for Red, Green, Blue and Yellow in the `screenshots/` folder.
##website: https://YOUR-USERNAME.github.io/colour-detection-system/
