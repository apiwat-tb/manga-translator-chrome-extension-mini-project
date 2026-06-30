from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal
import logging
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import torch
import gc
import json
import cv2
import sqlite3
import os
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT"] = "0"
import hashlib
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("manga-translator-backend")

app = FastAPI(title="Local Manga & Manhua Translator Backend")

DB_PATH = os.path.join(os.path.dirname(__file__), "cache.db")

def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS translation_cache (
                image_hash TEXT,
                target_language TEXT,
                ocr_results TEXT,
                PRIMARY KEY (image_hash, target_language)
            )
        """)
        conn.commit()
        conn.close()
        logger.info("Cache database initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize cache database: {e}")

def get_cached_translation(image_hash: str, target_language: str) -> list[OCRResult] | None:
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ocr_results FROM translation_cache WHERE image_hash = ? AND target_language = ?",
            (image_hash, target_language)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            data = json.loads(row[0])
            return [OCRResult(**item) for item in data]
    except Exception as e:
        logger.error(f"Error querying cache: {e}")
    return None

def save_to_cache(image_hash: str, target_language: str, ocr_results: list[OCRResult]):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        ocr_json = json.dumps([res.dict() for res in ocr_results], ensure_ascii=False)
        cursor.execute(
            "INSERT OR REPLACE INTO translation_cache (image_hash, target_language, ocr_results) VALUES (?, ?, ?)",
            (image_hash, target_language, ocr_json)
        )
        conn.commit()
        conn.close()
        logger.info(f"Successfully cached translation for image hash: {image_hash} ({target_language})")
    except Exception as e:
        logger.error(f"Error writing to cache: {e}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

class OCRResult(BaseModel):
    box: list[list[float]]  # Bounding box coordinates [[x,y], ...]
    text: str
    translation: str = None
    font_size: int = None
    background_color: list[int] = None

class TranslationRequest(BaseModel):
    image: str
    language: Literal["ja", "zh", "jp", "cn", "es"] = "jp"
    font_size: int = None
    font_size_offset: int = 0
    ocr_results: list[OCRResult] = None

class TranslationResponse(BaseModel):
    status: str
    image: str = None
    error: str = None
    ocr_results: list[OCRResult] = None

# Initialize local LM Studio client
LM_STUDIO_URL = "http://127.0.0.1:1234/v1"
openai_client = OpenAI(base_url=LM_STUDIO_URL, api_key="lm-studio")

# Globals for lazy-loading model instances
mocr_instance = None
paddle_ocr_ja_instance = None
paddle_ocr_zh_instance = None
paddle_ocr_es_instance = None
detector_instance = None

def get_detector():
    global detector_instance
    if detector_instance is None:
        logger.info("Initializing ComicTextDetector...")
        from detector import ComicTextDetector
        detector_instance = ComicTextDetector()
    return detector_instance

def get_mocr():
    global mocr_instance
    if mocr_instance is None:
        logger.info("Initializing manga-ocr model...")
        from manga_ocr import MangaOcr
        mocr_instance = MangaOcr()
    return mocr_instance

def get_paddle_ocr(lang: str):
    global paddle_ocr_ja_instance, paddle_ocr_zh_instance, paddle_ocr_es_instance
    import paddle
    device = 'gpu' if (torch.cuda.is_available() and paddle.is_compiled_with_cuda()) else 'cpu'
    if lang == "ja":
        if paddle_ocr_ja_instance is None:
            logger.info(f"Initializing PaddleOCR for Japanese detection (device={device})...")
            from paddleocr import PaddleOCR
            paddle_ocr_ja_instance = PaddleOCR(use_textline_orientation=False, lang='japan', device=device, enable_mkldnn=False)
        return paddle_ocr_ja_instance
    elif lang == "zh":
        if paddle_ocr_zh_instance is None:
            logger.info(f"Initializing PaddleOCR for Chinese full OCR (device={device})...")
            from paddleocr import PaddleOCR
            paddle_ocr_zh_instance = PaddleOCR(use_textline_orientation=False, lang='ch', device=device, enable_mkldnn=False)
        return paddle_ocr_zh_instance
    elif lang == "es":
        if paddle_ocr_es_instance is None:
            logger.info(f"Initializing PaddleOCR for Spanish/Latin script (device={device})...")
            from paddleocr import PaddleOCR
            paddle_ocr_es_instance = PaddleOCR(use_textline_orientation=False, lang='es', device=device, enable_mkldnn=False)
        return paddle_ocr_es_instance

def detect_text_language(text, default_lang="ja"):
    for char in text:
        val = ord(char)
        if 0x3000 <= val <= 0x9FFF or 0xFF00 <= val <= 0xFFEF:
            return default_lang
    return "en"

def load_font(size, language="en"):
    if language == "ja":
        font_paths = [
            "C:\\Windows\\Fonts\\msgothic.ttc",
            "msgothic.ttc",
            "C:\\Windows\\Fonts\\meiryo.ttc",
            "meiryo.ttc",
            "C:\\Windows\\Fonts\\msyh.ttc",
            "msyh.ttc",
            "C:\\Windows\\Fonts\\simsun.ttc",
            "simsun.ttc"
        ]
    elif language == "zh":
        font_paths = [
            "C:\\Windows\\Fonts\\msyh.ttc",
            "msyh.ttc",
            "C:\\Windows\\Fonts\\simsun.ttc",
            "simsun.ttc",
            "C:\\Windows\\Fonts\\msgothic.ttc",
            "msgothic.ttc",
            "C:\\Windows\\Fonts\\meiryo.ttc",
            "meiryo.ttc"
        ]
    else:  # English
        font_paths = [
            "C:\\Windows\\Fonts\\comic.ttf",
            "comic.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "arial.ttf"
        ]
        
    all_paths = font_paths + [
        "C:\\Windows\\Fonts\\comic.ttf",
        "comic.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "arial.ttf",
        "C:\\Windows\\Fonts\\msgothic.ttc",
        "msgothic.ttc",
        "C:\\Windows\\Fonts\\msyh.ttc",
        "msyh.ttc"
    ]
    for path in all_paths:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()

def get_text_size(text, font, draw=None):
    try:
        bbox = font.getbbox(text)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        return w, h
    except AttributeError:
        pass
    try:
        w, h = font.getsize(text)
        return w, h
    except AttributeError:
        pass
    if draw is not None:
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            return bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception:
            pass
    return len(text) * 8, 12

def get_line_height(font):
    try:
        bbox = font.getbbox("Hg")
        return max(bbox[3] - bbox[1], 1)
    except AttributeError:
        try:
            return font.getsize("Hg")[1]
        except AttributeError:
            return 12

def wrap_text(text, font, max_width, language="en"):
    # CJK (Japanese/Chinese) has no spaces — split into individual characters
    # English/Spanish: split by whitespace and join with a space
    is_cjk = language in ("ja", "zh")
    tokens = list(text) if is_cjk else text.split()
    joiner = "" if is_cjk else " "

    if not tokens:
        return []
    lines = []
    current_line = []
    for token in tokens:
        test_line = joiner.join(current_line + [token])
        w, _ = get_text_size(test_line, font)
        if w <= max_width or not current_line:
            current_line.append(token)
        else:
            lines.append(joiner.join(current_line))
            current_line = [token]
    if current_line:
        lines.append(joiner.join(current_line))
    return lines

def fit_text_to_box(text, box_w, box_h, font_size=24, language="en"):
    pad_x = max(4, int(box_w * 0.05))
    pad_y = max(4, int(box_h * 0.05))
    max_text_w = max(5, box_w - 2 * pad_x)
    max_text_h = max(5, box_h - 2 * pad_y)
    
    # Dynamic bounds starting from base font_size
    min_size = 8
    max_size = font_size
    
    if min_size > max_size:
        min_size = max_size
        
    # Initialize fallback with min_size
    best_font = load_font(min_size, language)
    best_lines = wrap_text(text, best_font, max_text_w, language)
    best_line_height = get_line_height(best_font)
    best_total_height = len(best_lines) * best_line_height
    best_size = min_size
    
    for size in range(max_size, min_size - 1, -1):
        font = load_font(size, language)
        lines = wrap_text(text, font, max_text_w, language)
        line_h = get_line_height(font)
        total_h = len(lines) * line_h
        
        if total_h <= max_text_h:
            fits_width = True
            for line in lines:
                w, _ = get_text_size(line, font)
                if w > max_text_w:
                    fits_width = False
                    break
            if fits_width:
                return font, lines, line_h, total_h, size
            
    return best_font, best_lines, best_line_height, best_total_height, best_size

def get_bubble_color(image_cv, poly):
    h, w = image_cv.shape[:2]

    # Fill the polygon interior (not just the outline border)
    mask = np.zeros((h, w), dtype=np.uint8)
    pts = np.array([[int(round(pt[0])), int(round(pt[1]))] for pt in poly], dtype=np.int32)
    cv2.fillPoly(mask, [pts], 255)

    # Erode inward to avoid sampling the ink border strokes along the polygon edges
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask_eroded = cv2.erode(mask, kernel, iterations=1)

    interior_coords = np.argwhere(mask_eroded == 255)
    if len(interior_coords) == 0:
        # Fallback: polygon too small to erode — use center pixel
        cx = int(round(sum(pt[0] for pt in poly) / len(poly)))
        cy = int(round(sum(pt[1] for pt in poly) / len(poly)))
        cx = min(w - 1, max(0, cx))
        cy = min(h - 1, max(0, cy))
        return tuple(map(int, image_cv[cy, cx]))

    sampled_bgr = image_cv[interior_coords[:, 0], interior_coords[:, 1]]
    median_bgr = np.median(sampled_bgr, axis=0)
    return tuple(map(int, median_bgr))

def get_contrast_color(bubble_bgr):
    b, g, r = bubble_bgr
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    if luminance > 127.5:
        return (0, 0, 0)
    else:
        return (255, 255, 255)

def translate_texts_batch(texts: list[str], source_lang: str) -> list[str]:
    if not texts:
        return []
        
    system_prompt = (
        f"You are an expert manga localizer. Translate the following array of text strings from {source_lang} "
        "into immersive, natural English manga dialogue. Return a raw JSON array of translations matching the exact input length. "
        "You MUST return ONLY a JSON array of strings of the exact same length and order containing the translated English text. "
        "Never echo the original Japanese or Chinese characters back in the output. Every output string must be in English.\n\n"
        "Example Input:\n"
        "[\"こんにちは\", \"你好世界\"]\n\n"
        "Example Output:\n"
        "[\"Hello\", \"Hello World\"]\n\n"
        "Respond ONLY with the raw JSON array of English strings. Do not include markdown code block formatting (like ```json), explanations, or notes."
    )
    
    user_prompt = (
        f"Translate all strings in the following input JSON array from {source_lang} into natural English. "
        "You MUST return ONLY a JSON array of strings of the exact same length and order containing the translated English text. "
        "Do not include markdown code block formatting (like ```json), explanations, or notes. "
        "Never echo the original Japanese or Chinese characters back.\n\n"
        f"Input JSON Array:\n{json.dumps(texts, ensure_ascii=False)}"
    )
    
    try:
        logger.info(f"Sending batch translation request for {len(texts)} items to LM Studio...")
        response = openai_client.chat.completions.create(
            model="local-model",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
        )
        response_text = response.choices[0].message.content.strip()
        
        # Clean markdown code blocks if any
        if response_text.startswith("```"):
            lines = response_text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].startswith("```"):
                lines = lines[:-1]
            response_text = "\n".join(lines).strip()
            
        translated_array = json.loads(response_text)
        
        if isinstance(translated_array, list) and len(translated_array) == len(texts):
            # Check if it just echoed the inputs
            all_echoed = True
            for i, t in enumerate(texts):
                if str(translated_array[i]).strip() != t.strip():
                    all_echoed = False
                    break
            
            if not all_echoed:
                logger.info(f"Batch translation succeeded and length matches! Result: {translated_array}")
                return [str(t) for t in translated_array]
            else:
                logger.warning("Batch translation echoed the original input. Falling back to individual translation.")
        else:
            logger.warning(f"Batch translation returned invalid structure or length mismatch: {translated_array}. Falling back to individual translation.")
    except Exception as e:
        logger.error(f"Batch translation failed with error: {str(e)}. Falling back to individual translation.")
        
    # Fallback to translating individual texts
    translations = []
    for t in texts:
        if not t.strip():
            translations.append(t)
            continue
        try:
            logger.info(f"Translating individual text: {repr(t)}")
            response = openai_client.chat.completions.create(
                model="local-model",
                messages=[
                    {"role": "system", "content": f"You are an expert manga localizer translating from {source_lang}."},
                    {"role": "user", "content": f"Translate the following {source_lang} dialogue text into natural English. Respond ONLY with the translated English text. Do not include explanations, notes, or quotes:\n\n{t}"}
                ],
                temperature=0.3,
            )
            trans_text = response.choices[0].message.content.strip()
            if trans_text.strip() and trans_text.strip() != t.strip():
                translations.append(trans_text)
            else:
                logger.warning(f"Individual translation for {repr(t)} echoed or returned empty. Using original.")
                translations.append(t)
        except Exception as ex:
            logger.error(f"Individual translation failed for {repr(t)}: {str(ex)}")
            translations.append(t)
            
    return translations

@app.get("/")
def read_root():
    return {"status": "running", "service": "Local Manga Translator"}

@app.post("/translate", response_model=TranslationResponse)
async def translate_endpoint(request: TranslationRequest):
    logger.info(f"Received translation request for language: {request.language}")
    if not request.image:
        raise HTTPException(status_code=400, detail="Empty image payload")
        
    # Map input language to internal codes
    norm_lang = request.language
    if norm_lang == "jp":
        norm_lang = "ja"
    elif norm_lang == "cn":
        norm_lang = "zh"
        
    # Determine base/max font size
    base_font_size = request.font_size
    if base_font_size is None:
        base_font_size = 24 + request.font_size_offset
        
    try:
        # 1. Base64 Decode
        try:
            # Strip off optional data URL scheme prefix if present
            encoded_data = request.image
            if "," in request.image:
                encoded_data = request.image.split(",", 1)[1]
            image_bytes = base64.b64decode(encoded_data)
            pil_image = Image.open(BytesIO(image_bytes)).convert("RGB")
        except Exception as e:
            logger.error(f"Base64 decoding failed: {str(e)}")
            raise HTTPException(status_code=400, detail=f"Invalid base64 image: {str(e)}")
            
        # Check if ocr_results are pre-provided for fast re-rendering
        image_hash = hashlib.md5(image_bytes).hexdigest()
        is_cache_miss = False
        
        if request.ocr_results is not None:
            logger.info(f"Bypassing OCR and translation: received {len(request.ocr_results)} pre-computed blocks.")
            ocr_results = request.ocr_results
        else:
            cached_results = get_cached_translation(image_hash, norm_lang)
            if cached_results is not None:
                logger.info("Cache Hit! Returning cached translations.")
                ocr_results = cached_results
            else:
                logger.info("Cache Miss! Running detection and translation pipeline.")
                is_cache_miss = True
                ocr_results = []
                
                orig_w, orig_h = pil_image.size
                
                # 2. Pipeline Execution (Comic Text Detection + Conditional OCR)
                detector = get_detector()
                line_boxes = detector.detect(pil_image)
                bubble_groups = detector.group_lines_into_bubbles(line_boxes)
                
                for group in bubble_groups:
                    if not group:
                        continue
                    
                    # Calculate bounding box of the bubble
                    xs = []
                    ys = []
                    for idx in group:
                        x1, y1, x2, y2 = line_boxes[idx]
                        xs.extend([x1, x2])
                        ys.extend([y1, y2])
                    bubble_x1 = max(0.0, min(xs))
                    bubble_y1 = max(0.0, min(ys))
                    bubble_x2 = max(0.0, min(float(orig_w), max(xs)))
                    bubble_y2 = max(0.0, min(float(orig_h), max(ys)))
                    
                    line_texts = []
                    for idx in group:
                        x1, y1, x2, y2 = line_boxes[idx]
                        x1_c = max(0, int(round(x1)))
                        y1_c = max(0, int(round(y1)))
                        x2_c = min(orig_w, int(round(x2)))
                        y2_c = min(orig_h, int(round(y2)))
                        
                        if x2_c <= x1_c or y2_c <= y1_c:
                            continue
                            
                        line_crop = pil_image.crop((x1_c, y1_c, x2_c, y2_c))
                        
                        if norm_lang == "ja":
                            mocr = get_mocr()
                            text = mocr(line_crop)
                            if text:
                                line_texts.append(text.strip())
                        elif norm_lang == "zh":
                            line_cv = np.array(line_crop)
                            line_cv = line_cv[:, :, ::-1].copy()
                            detector_zh = get_paddle_ocr("zh")
                            res = detector_zh.predict(line_cv)
                            if res and len(res) > 0:
                                item = res[0]
                                rec_texts = item.json.get('res', {}).get('rec_texts', [])
                                text = "".join(rec_texts).strip()
                                if text:
                                    line_texts.append(text)
                        elif norm_lang == "es":
                            line_cv = np.array(line_crop)
                            line_cv = line_cv[:, :, ::-1].copy()
                            detector_es = get_paddle_ocr("es")
                            res = detector_es.predict(line_cv)
                            if res and len(res) > 0:
                                item = res[0]
                                rec_texts = item.json.get('res', {}).get('rec_texts', [])
                                # Spanish words within a line are space-separated
                                text = " ".join(rec_texts).strip()
                                if text:
                                    line_texts.append(text)
                                    
                    # Join lines: CJK has no spaces; Spanish/English lines are space-separated
                    if norm_lang == "es":
                        bubble_text = " ".join(line_texts)
                    else:
                        bubble_text = "".join(line_texts)
                    
                    if bubble_text:
                        bubble_poly = [
                            [bubble_x1, bubble_y1],
                            [bubble_x2, bubble_y1],
                            [bubble_x2, bubble_y2],
                            [bubble_x1, bubble_y2]
                        ]
                        ocr_results.append(OCRResult(box=bubble_poly, text=bubble_text))
                        
                # Fallback: If no OCR results were found by ComicTextDetector, run PaddleOCR on the entire image
                if not ocr_results:
                    logger.info("No text detected by ComicTextDetector. Running PaddleOCR fallback on the entire image...")
                    image_cv = np.array(pil_image)
                    image_cv = image_cv[:, :, ::-1].copy()
                    
                    detector_fallback = get_paddle_ocr(norm_lang)
                    res = detector_fallback.predict(image_cv)
                    if res and len(res) > 0:
                        item = res[0]
                        json_data = item.json.get('res', {})
                        dt_polys = json_data.get('dt_polys', [])
                        rec_texts = json_data.get('rec_texts', [])
                        
                        for poly, text in zip(dt_polys, rec_texts):
                            text = text.strip()
                            if not text:
                                continue
                            
                            poly_float = [[float(pt[0]), float(pt[1])] for pt in poly]
                            
                            # For Japanese, crop and run manga-ocr on the bounding box for higher accuracy
                            if norm_lang == "ja":
                                try:
                                    xs = [pt[0] for pt in poly]
                                    ys = [pt[1] for pt in poly]
                                    x1_c = max(0, int(round(min(xs))))
                                    y1_c = max(0, int(round(min(ys))))
                                    x2_c = min(orig_w, int(round(max(xs))))
                                    y2_c = min(orig_h, int(round(max(ys))))
                                    if x2_c > x1_c and y2_c > y1_c:
                                        line_crop = pil_image.crop((x1_c, y1_c, x2_c, y2_c))
                                        mocr = get_mocr()
                                        mocr_text = mocr(line_crop)
                                        if mocr_text:
                                            text = mocr_text.strip()
                                except Exception as mocr_err:
                                    logger.error(f"MangaOCR fallback crop failed: {mocr_err}")
                                    
                            ocr_results.append(OCRResult(box=poly_float, text=text))
                            
                # 3. Translation Execution
                if ocr_results:
                    original_texts = [res.text for res in ocr_results]
                    if norm_lang == "ja":
                        source_lang_str = "Japanese"
                    elif norm_lang == "zh":
                        source_lang_str = "Chinese"
                    else:
                        source_lang_str = "Spanish"
                    translated_texts = translate_texts_batch(original_texts, source_lang_str)
                    for i, res in enumerate(ocr_results):
                        res.translation = translated_texts[i] if i < len(translated_texts) else res.text
                    
        # 4. Image Synthesis (Scrubbing and Translation Rendering)
        output_image = request.image
        if ocr_results:
            try:
                # Convert PIL image to BGR numpy array for OpenCV
                image_cv = np.array(pil_image)
                image_cv = image_cv[:, :, ::-1].copy()
                
                bubble_info = []
                for res in ocr_results:
                    poly = res.box
                    if not poly or len(poly) < 3:
                        continue
                    # Get background BGR color
                    bgr_color = get_bubble_color(image_cv, poly)
                    
                    # Store background color as RGB [r, g, b] for client-side overlays
                    res.background_color = [int(bgr_color[2]), int(bgr_color[1]), int(bgr_color[0])]
                    
                    # Scrub the bubble by filling the polygon
                    pts = np.array(poly, dtype=np.int32).reshape((-1, 1, 2))
                    cv2.fillPoly(image_cv, [pts], color=bgr_color)
                    
                    # Keep details for Pillow text drawing
                    translation_text = res.translation if res.translation else ""
                    bubble_info.append((poly, translation_text, bgr_color, res))
                    
                # Convert OpenCV back to PIL
                scrubbed_rgb = image_cv[:, :, ::-1].copy()
                pil_scrubbed = Image.fromarray(scrubbed_rgb)
                
                # Create Draw object on the scrubbed PIL image
                draw = ImageDraw.Draw(pil_scrubbed)
                
                # Overlay translations
                for poly, text, bgr_color, res in bubble_info:
                    if not text.strip():
                        continue
                    # Determine text contrast color (RGB format)
                    text_rgb = get_contrast_color(bgr_color)
                    
                    # Bounding box dimensions
                    xs = [pt[0] for pt in poly]
                    ys = [pt[1] for pt in poly]
                    min_x, max_x = min(xs), max(xs)
                    min_y, max_y = min(ys), max(ys)
                    box_w = max_x - min_x
                    box_h = max_y - min_y
                    
                    # Detect rendering language (cjk vs english)
                    draw_lang = detect_text_language(text, norm_lang)
                    
                    # Fit font and wrap text
                    font, lines, line_h, total_h, chosen_size = fit_text_to_box(text, box_w, box_h, base_font_size, draw_lang)
                    logger.info(f"Rendering text: {repr(text)} (lang={draw_lang}, base_size={base_font_size}) | Font: {font} | Lines: {lines} | Box: w={box_w}, h={box_h} | line_h={line_h}, total_h={total_h} | Chosen Size: {chosen_size}")
                    
                    # Save chosen size to result
                    res.font_size = chosen_size
                    
                    # Render lines centered
                    center_x = min_x + box_w / 2
                    center_y = min_y + box_h / 2
                    start_y = center_y - total_h / 2
                    
                    current_y = start_y
                    for line in lines:
                        line_w, _ = get_text_size(line, font, draw)
                        line_x = center_x - line_w / 2
                        draw.text((line_x, current_y), line, fill=text_rgb, font=font)
                        current_y += line_h
                        
                # Encode final PIL image back to base64
                buffered = BytesIO()
                pil_scrubbed.save(buffered, format="PNG")
                img_bytes = buffered.getvalue()
                encoded_img = base64.b64encode(img_bytes).decode("utf-8")
                
                # Format as Data URL matching the schema
                output_image = f"data:image/png;base64,{encoded_img}"
            except Exception as synthesis_err:
                logger.error(f"Image synthesis failed: {str(synthesis_err)}")
                
        if is_cache_miss:
            save_to_cache(image_hash, norm_lang, ocr_results)
            
        return TranslationResponse(
            status="success",
            image=output_image,
            ocr_results=ocr_results
        )
        
    except Exception as e:
        logger.error(f"Error processing translation: {str(e)}")
        return TranslationResponse(status="error", image="", error=str(e))
        
    finally:
        # VRAM / Memory Safeguard
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        gc.collect()

@app.post("/clear_cache")
def clear_cache_endpoint():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM translation_cache")
        conn.commit()
        conn.close()
        logger.info("Translation cache cleared successfully.")
        return {"status": "success", "message": "Cache cleared."}
    except Exception as e:
        logger.error(f"Failed to clear cache: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
