import sys
import os
from PIL import Image, ImageDraw

# Add current dir to path
sys.path.append(os.path.dirname(__file__))

from detector import ComicTextDetector

def run_test():
    print("Initializing ComicTextDetector...")
    detector = ComicTextDetector()
    print("Detector initialized successfully!")
    
    # Check if model was downloaded
    model_path = os.path.join(os.path.dirname(__file__), "models", "comic-text-detector.onnx")
    print(f"Checking model file existence: {model_path}")
    assert os.path.exists(model_path), "Model file does not exist!"
    print("Model file exists!")
    
    # Create a synthetic image for dummy test
    img = Image.new("RGB", (640, 640), color="white")
    draw = ImageDraw.Draw(img)
    # Draw some vertical shapes/text boundaries
    draw.rectangle([50, 50, 80, 200], fill="black")
    draw.rectangle([90, 50, 120, 200], fill="black")
    
    print("Running detection on synthetic image...")
    line_boxes = detector.detect(img)
    print(f"Detection completed! Found {len(line_boxes)} lines.")
    
    print("Running grouping logic...")
    groups = detector.group_lines_into_bubbles(line_boxes)
    print(f"Grouping completed! Found {len(groups)} bubbles.")
    
    print("All basic detector tests passed successfully!")

if __name__ == "__main__":
    run_test()
