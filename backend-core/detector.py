import os
import urllib.request
import logging
import numpy as np
import cv2
import onnxruntime as ort

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("manga-translator-detector")

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "comic-text-detector.onnx")

def download_model():
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)
    if not os.path.exists(MODEL_PATH):
        logger.info("Downloading comic text detector model from Hugging Face...")
        try:
            from huggingface_hub import hf_hub_download
            hf_hub_download(
                repo_id="mayocream/comic-text-detector-onnx",
                filename="comic-text-detector.onnx",
                local_dir=MODEL_DIR,
                local_dir_use_symlinks=False
            )
            logger.info("Download completed successfully.")
        except Exception as e:
            logger.error(f"Failed to download model: {e}")
            raise e

class ComicTextDetector:
    def __init__(self):
        download_model()
        logger.info(f"Loading ONNX session for model: {MODEL_PATH} on CPU...")
        # Restrict to CPU execution provider as per VRAM constraints
        self.session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        
    def letterbox(self, img, new_shape=(1024, 1024), color=(114, 114, 114)):
        shape = img.shape[:2]  # [height, width]
        r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
        new_unpad = (int(round(shape[1] * r)), int(round(shape[0] * r)))
        dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]
        dw /= 2
        dh /= 2
        
        if shape[::-1] != new_unpad:
            img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)
            
        top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
        left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
        img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
        return img, r, (left, top)

    def detect(self, pil_image, conf_threshold=0.3, nms_threshold=0.4):
        # Convert PIL to BGR OpenCV image
        open_cv_image = np.array(pil_image)
        if len(open_cv_image.shape) == 2:  # Grayscale
            open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_GRAY2BGR)
        elif open_cv_image.shape[2] == 4:  # RGBA
            open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGBA2BGR)
        else:  # RGB
            open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
            
        orig_h, orig_w = open_cv_image.shape[:2]
        
        # Preprocessing
        img_rgb = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2RGB)
        img_pad, ratio, (pad_x, pad_y) = self.letterbox(img_rgb, new_shape=(1024, 1024))
        
        # Convert to float, normalize [0, 1]
        img_data = img_pad.astype(np.float32) / 255.0
        # Transpose HWC to CHW and add batch dimension [1, 3, 1024, 1024]
        img_data = np.transpose(img_data, (2, 0, 1))
        input_tensor = np.expand_dims(img_data, axis=0)
        
        # Run Inference
        outputs = self.session.run(None, {self.input_name: input_tensor})
        predictions = outputs[0]  # shape: [1, 25200, 8]
        
        # Postprocessing (Parsing YOLOv5 outputs)
        bboxes = []
        confidences = []
        class_ids = []
        
        pred = predictions[0]
        for row in pred:
            confidence = row[4]
            if confidence > conf_threshold:
                # Class scores start from index 5
                class_scores = row[5:]
                class_id = np.argmax(class_scores)
                score = class_scores[class_id]
                
                # Combine confidence and class probability
                final_score = confidence * score
                if final_score > conf_threshold:
                    x_center, y_center, w, h = row[0], row[1], row[2], row[3]
                    # Convert center coordinates to top-left corner
                    x1 = x_center - w / 2
                    y1 = y_center - h / 2
                    
                    bboxes.append([float(x1), float(y1), float(w), float(h)])
                    confidences.append(float(final_score))
                    class_ids.append(int(class_id))
                    
        # Apply Non-Maximum Suppression (NMS)
        indices = cv2.dnn.NMSBoxes(bboxes, confidences, conf_threshold, nms_threshold)
        
        line_boxes = []
        
        # Filter class 0 (text lines)
        if len(indices) > 0:
            # In some OpenCV versions indices is a 2D array, in others it's 1D
            flat_indices = np.array(indices).flatten()
            for idx in flat_indices:
                if class_ids[idx] == 0:  # Class 0: text line
                    x, y, w, h = bboxes[idx]
                    # Scale back to original coordinates, accounting for letterboxing padding
                    orig_x1 = (x - pad_x) / ratio
                    orig_y1 = (y - pad_y) / ratio
                    orig_x2 = (x + w - pad_x) / ratio
                    orig_y2 = (y + h - pad_y) / ratio
                    
                    # Clamp boundary coordinates
                    orig_x1 = max(0.0, min(float(orig_w), orig_x1))
                    orig_y1 = max(0.0, min(float(orig_h), orig_y1))
                    orig_x2 = max(0.0, min(float(orig_w), orig_x2))
                    orig_y2 = max(0.0, min(float(orig_h), orig_y2))
                    
                    line_boxes.append([orig_x1, orig_y1, orig_x2, orig_y2])
                    
        return line_boxes

    def group_lines_into_bubbles(self, line_boxes):
        if not line_boxes:
            return []
            
        widths = [box[2] - box[0] for box in line_boxes]
        avg_width = sum(widths) / len(widths) if widths else 20
        max_h_dist = 1.6 * avg_width
        
        n = len(line_boxes)
        adj = {i: [] for i in range(n)}
        
        for i in range(n):
            box_i = line_boxes[i]
            xi1, yi1, xi2, yi2 = box_i
            w_i = xi2 - xi1
            h_i = yi2 - yi1
            
            for j in range(i + 1, n):
                box_j = line_boxes[j]
                xj1, yj1, xj2, yj2 = box_j
                w_j = xj2 - xj1
                h_j = yj2 - yj1
                
                # Check orientation
                is_vertical = (h_i > w_i) and (h_j > w_j)
                
                if is_vertical:
                    h_dist = max(0.0, xj1 - xi2, xi1 - xj2)
                    v_overlap = min(yi2, yj2) - max(yi1, yj1)
                    v_dist = max(0.0, yj1 - yi2, yi1 - yj2)
                    
                    if h_dist < max_h_dist and (v_overlap > 0 or v_dist < 2.0 * avg_width):
                        adj[i].append(j)
                        adj[j].append(i)
                else:
                    v_dist = max(0.0, yj1 - yi2, yi1 - yj2)
                    h_overlap = min(xi2, xj2) - max(xi1, xj1)
                    h_dist = max(0.0, xj1 - xi2, xi1 - xj2)
                    
                    if v_dist < 1.5 * (h_i + h_j) / 2.0 and (h_overlap > 0 or h_dist < 2.0 * avg_width):
                        adj[i].append(j)
                        adj[j].append(i)
                        
        visited = set()
        groups = []
        
        def dfs(node, current_group):
            visited.add(node)
            current_group.append(node)
            for neighbor in adj[node]:
                if neighbor not in visited:
                    dfs(neighbor, current_group)
                    
        for i in range(n):
            if i not in visited:
                current_group = []
                dfs(i, current_group)
                groups.append(current_group)
                
        result_groups = []
        for g in groups:
            group_boxes = [line_boxes[idx] for idx in g]
            vertical_count = sum(1 for box in group_boxes if (box[3] - box[1]) > (box[2] - box[0]))
            is_group_vertical = vertical_count >= len(group_boxes) / 2.0
            
            if is_group_vertical:
                # Japanese vertical read: Right to Left (descending X coordinate)
                g.sort(key=lambda idx: (line_boxes[idx][0] + line_boxes[idx][2]) / 2.0, reverse=True)
            else:
                # Chinese horizontal read: Top to Bottom (ascending Y coordinate)
                g.sort(key=lambda idx: (line_boxes[idx][1] + line_boxes[idx][3]) / 2.0)
                
            result_groups.append(g)
            
        return result_groups
