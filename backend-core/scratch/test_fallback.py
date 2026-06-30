import cv2
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import get_paddle_ocr

def test_full_ocr():
    files_langs = [
        ("test_translated_ja.png", "ja"),
        ("test_translated_zh.png", "zh"),
        ("test_translated_es.png", "es")
    ]
    
    for fname, lang in files_langs:
        img_path = os.path.join("..", fname)
        if not os.path.exists(img_path):
            img_path = fname
        if not os.path.exists(img_path):
            print(f"Skipping {fname} - not found.")
            continue
            
        print("=" * 60)
        print(f"Running full image PaddleOCR for {fname} (lang={lang})")
        img = cv2.imread(img_path)
        detector = get_paddle_ocr(lang)
        res = detector.predict(img)
        if res and len(res) > 0:
            item = res[0]
            json_data = item.json.get('res', {})
            dt_polys = json_data.get('dt_polys', [])
            rec_texts = json_data.get('rec_texts', [])
            print(f"Found {len(dt_polys)} text lines:")
            for poly, text in zip(dt_polys, rec_texts):
                print(f"  Box: {poly} | Text: '{text}'")
        else:
            print("No results returned.")

if __name__ == "__main__":
    test_full_ocr()
