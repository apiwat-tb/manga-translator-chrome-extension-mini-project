// background.js - Local Manga & Manhua Translator
console.log("[MangaTranslator] Background service worker initialized.");

// Helper function to convert ArrayBuffer to Base64 in Service Workers
function arrayBufferToBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  const chunks = [];
  const chunkSize = 8192;
  for (let i = 0; i < bytes.length; i += chunkSize) {
    chunks.push(String.fromCharCode.apply(null, bytes.subarray(i, i + chunkSize)));
  }
  return btoa(chunks.join(""));
}

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "translate_image") {
    console.log("[MangaTranslator] Forwarding image payload to local FastAPI backend.");

    const bodyData = {
      image: request.image,
      language: request.language || "jp"
    };

    if (request.fontSize !== undefined) {
      bodyData.font_size = request.fontSize;
    }
    if (request.fontSizeOffset !== undefined) {
      bodyData.font_size_offset = request.fontSizeOffset;
    }
    if (request.ocrResults !== undefined) {
      bodyData.ocr_results = request.ocrResults;
    }

    fetch("http://localhost:8001/translate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(bodyData)
    })
    .then(response => {
      if (!response.ok) {
        throw new Error("Backend response error: " + response.statusText);
      }
      return response.json();
    })
    .then(data => {
      console.log("[MangaTranslator] Translation response received successfully.");
      sendResponse({ 
        status: "success", 
        translatedImage: data.image,
        ocrResults: data.ocr_results,
        inpainted_image: data.inpainted_image
      });
    })
    .catch(error => {
      console.error("[MangaTranslator] Error contacting backend:", error);
      sendResponse({ status: "error", error: error.message });
    });

    return true;
  }

  if (request.action === "fetch_image_as_base64") {
    console.log("[MangaTranslator] Fetching image cross-origin:", request.url);

    fetch(request.url)
    .then(response => {
      if (!response.ok) {
        throw new Error("Failed to fetch image: " + response.statusText);
      }
      const contentType = response.headers.get("content-type") || "image/png";
      return response.arrayBuffer().then(buffer => ({ buffer, contentType }));
    })
    .then(({ buffer, contentType }) => {
      const base64Data = arrayBufferToBase64(buffer);
      const dataUrl = `data:${contentType};base64,${base64Data}`;
      sendResponse({ status: "success", base64: dataUrl });
    })
    .catch(error => {
      console.error("[MangaTranslator] Error fetching cross-origin image:", error);
      sendResponse({ status: "error", error: error.message });
    });

    return true;
  }

  if (request.action === "clear_cache") {
    console.log("[MangaTranslator] Sending clear cache request to backend.");

    fetch("http://localhost:8001/clear_cache", {
      method: "POST"
    })
    .then(response => {
      if (!response.ok) {
        throw new Error("Backend clear_cache response error: " + response.statusText);
      }
      return response.json();
    })
    .then(data => {
      console.log("[MangaTranslator] Cache cleared successfully.");
      sendResponse({ status: "success", data });
    })
    .catch(error => {
      console.error("[MangaTranslator] Error clearing cache on backend:", error);
      sendResponse({ status: "error", error: error.message });
    });

    return true;
  }
});
