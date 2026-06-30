import cv2
import sys
import os

# Add parent directory to path to import main or dependencies if needed
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import get_paddle_ocr

def main():
    img_path = "../test_translated_zh.png"
    if not os.path.exists(img_path):
        img_path = "test_translated_zh.png"
    
    print(f"Reading image: {img_path}")
    img = cv2.imread(img_path)
    if img is None:
        print("Failed to read image!")
        return
        
    print("Initializing paddle ocr for zh...")
    detector_zh = get_paddle_ocr("zh")
    
    print("Running predict...")
    res = detector_zh.predict(img)
    print("Result type:", type(res))
    print("Result content/repr:", repr(res))
    if res and len(res) > 0:
        for idx, item in enumerate(res):
            print(f"Item {idx} type: {type(item)}")
            print(f"Item {idx} attributes: {dir(item)}")
            # Try to print json
            try:
                print(f"Item {idx} .json: {item.json}")
            except Exception as e:
                print(f"Failed to print .json: {e}")
                
            try:
                print(f"Item {idx} dict: {item.__dict__}")
            except Exception as e:
                print(f"Failed to print __dict__: {e}")

if __name__ == "__main__":
    main()
