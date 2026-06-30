import sys
import os
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import get_detector, get_paddle_ocr
import numpy as np

def test_pipeline():
    detector = get_detector()
    
    files = ["test_translated_ja.png", "test_translated_zh.png", "test_translated_es.png"]
    for fname in files:
        img_path = os.path.join("..", fname)
        if not os.path.exists(img_path):
            img_path = fname
            
        if not os.path.exists(img_path):
            print(f"Skipping {fname} - not found.")
            continue
            
        print("=" * 60)
        print(f"Loading image from {img_path}")
        pil_image = Image.open(img_path).convert("RGB")
        orig_w, orig_h = pil_image.size
        print(f"Image dimensions: {orig_w}x{orig_h}")
        
        line_boxes = detector.detect(pil_image)
        print(f"Found {len(line_boxes)} line boxes.")
        for idx, box in enumerate(line_boxes):
            print(f"  Line box {idx}: {box}")
            
        bubble_groups = detector.group_lines_into_bubbles(line_boxes)
        print(f"Grouped into {len(bubble_groups)} bubble groups.")

if __name__ == "__main__":
    test_pipeline()
