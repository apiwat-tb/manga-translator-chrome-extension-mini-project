import requests
import json
import time

BASE_URL = "http://127.0.0.1:8001"

def generate_synthetic_text_image(text, lang="ja"):
    from PIL import Image, ImageDraw, ImageFont
    import base64
    from io import BytesIO
    
    # Create a white canvas
    img = Image.new("RGB", (400, 150), color="white")
    draw = ImageDraw.Draw(img)
    
    # Attempt to load standard system fonts on Windows
    font = None
    if lang == "ja":
        font_paths = ["msgothic.ttc", "meiryo.ttc", "C:\\Windows\\Fonts\\msgothic.ttc"]
    elif lang == "zh":
        font_paths = ["simsun.ttc", "msyh.ttc", "C:\\Windows\\Fonts\\simsun.ttc"]
    else:  # Spanish / Latin
        font_paths = ["arial.ttf", "calibri.ttf", "C:\\Windows\\Fonts\\arial.ttf"]
        
    for path in font_paths:
        try:
            font = ImageFont.truetype(path, 32)
            break
        except Exception:
            continue
            
    if font is None:
        font = ImageFont.load_default()
        
    # Draw text with padding
    draw.text((40, 55), text, fill="black", font=font)
    
    # Encode to base64
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{img_str}"

def test_root():
    print("Testing GET / ...")
    try:
        response = requests.get(BASE_URL)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        assert response.status_code == 200
        assert response.json()["status"] == "running"
        print("GET / passed successfully!\n")
        return True
    except Exception as e:
        print(f"GET / failed: {e}\n")
        return False

def test_translate_japanese():
    print("Testing POST /translate with Japanese (manga-ocr + PaddleOCR)...")
    ja_text = "こんにちは"
    synthetic_image = generate_synthetic_text_image(ja_text, lang="ja")
    
    payload = {
        "image": synthetic_image,
        "language": "ja"
    }
    headers = {
        "Origin": "chrome-extension://dummy-extension-id"
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        # Verify CORS headers
        cors_origin = response.headers.get("access-control-allow-origin")
        print(f"CORS Access-Control-Allow-Origin: {cors_origin}")
        assert cors_origin is not None
        
        data = response.json()
        print(f"Response Status: {data.get('status')}")
        assert response.status_code == 200
        assert data["status"] == "success"
        
        ocr_results = data.get("ocr_results", [])
        print(f"OCR Results Count: {len(ocr_results)}")
        for i, res in enumerate(ocr_results):
            print(f"  [{i}] Box: {res['box']} | Extracted Japanese: {ascii(res['text'])} | Translation: {ascii(res.get('translation'))}")
            assert res.get('translation') is not None, "Translation field is missing!"
            
        assert len(ocr_results) > 0, "No text boxes were detected in Japanese image!"
        
        # Verify image synthesis output
        output_image = data.get("image")
        assert output_image is not None, "No output image in response!"
        assert output_image != synthetic_image, "Returned image is identical to input image!"
        
        # Save output image
        try:
            import base64
            encoded_data = output_image
            if "," in output_image:
                encoded_data = output_image.split(",", 1)[1]
            img_bytes = base64.b64decode(encoded_data)
            with open("test_translated_ja.png", "wb") as f:
                f.write(img_bytes)
            print("Saved translated Japanese image to test_translated_ja.png")
        except Exception as save_err:
            print(f"Failed to save output image: {save_err}")
            
        print("POST /translate (Japanese) passed successfully!\n")
        return True
    except Exception as e:
        print(f"POST /translate (Japanese) failed: {e}\n")
        return False

def test_translate_chinese():
    print("Testing POST /translate with Chinese (PaddleOCR)...")
    zh_text = "你好世界"
    synthetic_image = generate_synthetic_text_image(zh_text, lang="zh")
    
    payload = {
        "image": synthetic_image,
        "language": "zh"
    }
    headers = {
        "Origin": "chrome-extension://dummy-extension-id"
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        data = response.json()
        print(f"Response Status: {data.get('status')}")
        assert response.status_code == 200
        assert data["status"] == "success"
        
        ocr_results = data.get("ocr_results", [])
        print(f"OCR Results Count: {len(ocr_results)}")
        for i, res in enumerate(ocr_results):
            print(f"  [{i}] Box: {res['box']} | Extracted Chinese: {ascii(res['text'])} | Translation: {ascii(res.get('translation'))}")
            assert res.get('translation') is not None, "Translation field is missing!"
            
        assert len(ocr_results) > 0, "No text boxes were detected in Chinese image!"
        
        # Verify image synthesis output
        output_image = data.get("image")
        assert output_image is not None, "No output image in response!"
        assert output_image != synthetic_image, "Returned image is identical to input image!"
        
        # Save output image
        try:
            import base64
            encoded_data = output_image
            if "," in output_image:
                encoded_data = output_image.split(",", 1)[1]
            img_bytes = base64.b64decode(encoded_data)
            with open("test_translated_zh.png", "wb") as f:
                f.write(img_bytes)
            print("Saved translated Chinese image to test_translated_zh.png")
        except Exception as save_err:
            print(f"Failed to save output image: {save_err}")
            
        print("POST /translate (Chinese) passed successfully!\n")
        return True
    except Exception as e:
        print(f"POST /translate (Chinese) failed: {e}\n")
        return False

def test_translate_spanish():
    print("Testing POST /translate with Spanish (PaddleOCR)...")
    es_text = "Hola Mundo"
    synthetic_image = generate_synthetic_text_image(es_text, lang="es")
    
    payload = {
        "image": synthetic_image,
        "language": "es"
    }
    headers = {
        "Origin": "chrome-extension://dummy-extension-id"
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        data = response.json()
        print(f"Response Status: {data.get('status')}")
        assert response.status_code == 200
        assert data["status"] == "success"
        
        ocr_results = data.get("ocr_results", [])
        print(f"OCR Results Count: {len(ocr_results)}")
        for i, res in enumerate(ocr_results):
            print(f"  [{i}] Box: {res['box']} | Extracted Spanish: {ascii(res['text'])} | Translation: {ascii(res.get('translation'))}")
            assert res.get('translation') is not None, "Translation field is missing!"
            
        assert len(ocr_results) > 0, "No text boxes were detected in Spanish image!"
        
        # Verify image synthesis output
        output_image = data.get("image")
        assert output_image is not None, "No output image in response!"
        assert output_image != synthetic_image, "Returned image is identical to input image!"
        
        # Save output image
        try:
            import base64
            encoded_data = output_image
            if "," in output_image:
                encoded_data = output_image.split(",", 1)[1]
            img_bytes = base64.b64decode(encoded_data)
            with open("test_translated_es.png", "wb") as f:
                f.write(img_bytes)
            print("Saved translated Spanish image to test_translated_es.png")
        except Exception as save_err:
            print(f"Failed to save output image: {save_err}")
            
        print("POST /translate (Spanish) passed successfully!\n")
        return True
    except Exception as e:
        print(f"POST /translate (Spanish) failed: {e}\n")
        return False

def test_invalid_language():
    print("Testing POST /translate with invalid language...")
    payload = {
        "image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
        "language": "fr"
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status Code: {response.status_code}")
        assert response.status_code == 422
        print("Invalid language validation passed successfully!\n")
        return True
    except Exception as e:
        print(f"Invalid language validation failed: {e}\n")
        return False

def test_empty_image():
    print("Testing POST /translate with empty image...")
    payload = {
        "image": "",
        "language": "ja"
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status Code: {response.status_code}")
        assert response.status_code == 400
        print("Empty image validation passed successfully!\n")
        return True
    except Exception as e:
        print(f"Empty image validation failed: {e}\n")
        return False

def test_translate_with_offset():
    print("Testing POST /translate with explicit font_size_offset...")
    ja_text = "こんにちは"
    synthetic_image = generate_synthetic_text_image(ja_text, lang="ja")
    payload = {
        "image": synthetic_image,
        "language": "ja",
        "font_size_offset": 4
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        assert response.status_code == 200
        assert data["status"] == "success"
        print("POST /translate with font_size_offset passed successfully!\n")
        return True
    except Exception as e:
        print(f"POST /translate with font_size_offset failed: {e}\n")
        return False

def test_translate_with_absolute_font_size():
    print("Testing POST /translate with absolute font_size and checking returned font_size...")
    ja_text = "こんにちは"
    synthetic_image = generate_synthetic_text_image(ja_text, lang="ja")
    payload = {
        "image": synthetic_image,
        "language": "jp",
        "font_size": 30
    }
    try:
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        assert response.status_code == 200
        assert data["status"] == "success"
        
        ocr_results = data.get("ocr_results", [])
        assert len(ocr_results) > 0
        first_result = ocr_results[0]
        print(f"Returned OCR result font_size: {first_result.get('font_size')}")
        assert "font_size" in first_result, "font_size field missing from ocr_results!"
        assert first_result["font_size"] is not None, "font_size is None!"
        print("POST /translate with absolute font_size passed successfully!\n")
        return True
    except Exception as e:
        print(f"POST /translate with absolute font_size failed: {e}\n")
        return False

if __name__ == "__main__":
    print("Starting FastAPI Backend Vision Layer Tests...")
    time.sleep(3)
    root_ok = test_root()
    ja_ok = test_translate_japanese()
    zh_ok = test_translate_chinese()
    es_ok = test_translate_spanish()
    offset_ok = test_translate_with_offset()
    abs_font_size_ok = test_translate_with_absolute_font_size()
    invalid_lang_ok = test_invalid_language()
    empty_img_ok = test_empty_image()
    
    if root_ok and ja_ok and zh_ok and es_ok and offset_ok and abs_font_size_ok and invalid_lang_ok and empty_img_ok:
        print("All tests passed successfully!")
    else:
        print("Some tests failed.")
