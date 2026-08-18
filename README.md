# Smart Target Detection

A simple computer vision project built with Python and OpenCV that detects a pentagon-shaped target using a webcam.

## Features

- Real-time webcam detection
- Detects pentagon-shaped targets
- Green target outline when detected
- Green bounding box and center point
- Detection counter
- Shows detection date and time
- Shows target area and center coordinates
- 4-second detection notification
- Repeating beep during the 4-second alert
- Automatically continues camera detection after the alert
- No video files or image files required

## Technologies Used

- Python
- OpenCV
- Computer Vision
- Webcam

## How It Works

The program captures frames from the webcam and processes them using OpenCV.

The detection process is:

1. Capture webcam frame
2. Convert frame to grayscale
3. Apply Gaussian blur
4. Detect edges using Canny edge detection
5. Find contours
6. Approximate contours into polygons
7. Check for a five-sided shape
8. Detect the target
9. Display the target in green
10. Show detection information for 4 seconds
11. Play a beep during the alert
12. Continue searching for the next target

## Requirements

- Python 3
- Webcam
- OpenCV

Install OpenCV with:

```bash
pip install opencv-python