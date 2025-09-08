# Hand-Gesture-Image-Controller

Control images with your hands ✋🖼️ — pinch to zoom, swipe to change!  

This project demonstrates a **touchless image viewer** where you can interact with images using **hand gestures detected through your webcam**.  
It combines **computer vision** and **machine learning** using **OpenCV** and **MediaPipe** for real-time hand tracking, while a simple **Flask web application** provides a clean browser-based interface.  

This application can be useful in scenarios such as:  
- **Presentations** → move through slides without touching a mouse/keyboard.  
- **Kiosks & Exhibitions** → gesture-based control for digital displays.  
- **Hands-free environments** → healthcare, industrial settings, or when touch is inconvenient.  

---

## ✨ Features
- 📷 **Live webcam feed** displayed inside a browser window.  
- 👆 **Pinch zoom** — move your thumb and index finger apart/closer to enlarge or shrink the displayed image.  
- 👋 **Swipe gesture detection** — move your hand left or right to switch between images in the gallery.  
- 🎨 **Overlay rendering** — images are drawn in the center of the video feed with transparent blending.  
- 🌐 **Flask-based web interface** — the entire application can be accessed locally in any modern browser.  
- 🖥️ **Cross-platform** — works on Windows, macOS, and Linux with Python 3.  

---

## 🛠️ Tech Stack
This project uses a mix of computer vision and web technologies:

- [Python 3.10+](https://www.python.org/) → core language  
- [OpenCV](https://opencv.org/) → video capture & image overlay  
- [MediaPipe](https://developers.google.com/mediapipe) → real-time hand landmark detection  
- [Flask](https://flask.palletsprojects.com/) → lightweight web server to host the interface  
- [NumPy](https://numpy.org/) → mathematical operations and smoothing filters  

---

## 📂 Project Structure

The repository is organized as follows:


## 📜 License

This project is licensed under the **MIT License**.  
You are free to use, modify, and distribute it with proper attribution.  
See the [LICENSE](LICENSE) file for full details.

