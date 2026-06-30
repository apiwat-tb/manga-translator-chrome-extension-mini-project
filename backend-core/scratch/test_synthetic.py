import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from detector import ComicTextDetector

def test_detect():
    detector = ComicTextDetector()
    
    w, h = 800, 800
    img = Image.new("RGB", (w, h), color="white")
    draw = ImageDraw.Draw(img)
    
    font = None
    for path in ["msgothic.ttc", "meiryo.ttc", "C:\\Windows\\Fonts\\msgothic.ttc"]:
        try:
            font = ImageFont.truetype(path, 40)
            break
        except:
            continue
    if not font:
        font = ImageFont.load_default()
        
    # Draw multiple vertical lines of Japanese text (resembling real manga)
    draw.text((300, 200), "こ\nん\nに\nち\nは", fill="black", font=font)
    draw.text((400, 200), "テ\nス\nト\nで\nす", fill="black", font=font)
    
    # Draw bubble ellipse
    draw.ellipse([200, 100, 600, 700], outline="black", width=4)
    
    # Preprocess manually to inspect values
    open_cv_image = np.array(img)
    img_rgb = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2RGB)
    img_pad, ratio, (pad_x, pad_y) = detector.letterbox(img_rgb, new_shape=(1024, 1024))
    
    img_data = img_pad.astype(np.float32) / 255.0
    img_data = np.transpose(img_data, (2, 0, 1))
    input_tensor = np.expand_dims(img_data, axis=0)
    
    outputs = detector.session.run(None, {detector.input_name: input_tensor})
    predictions = outputs[0]
    
    pred = predictions[0]
    confidences = pred[:, 4]
    max_conf = np.max(confidences)
    print(f"Max confidence in predictions: {max_conf}")
    
    # Print predictions with confidence > 0.05
    above_thresh = pred[confidences > 0.05]
    print(f"Number of boxes above 0.05: {len(above_thresh)}")
    for i, row in enumerate(above_thresh[:10]):
        print(f"Row {i}: conf={row[4]:.4f}, scores={row[5:]}, class={np.argmax(row[5:])}")

if __name__ == "__main__":
    test_detect()
