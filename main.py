# main.py

# 1. Import necessary libraries
from fastapi import FastAPI, File, UploadFile
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import io

# 2. Initialize the FastAPI app
app = FastAPI(title="AuraLens API")

# 3. Load the AI Model (this is slow and runs only once at startup)
# This will download the model from Hugging Face the first time you run it.
print("Loading model...")
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
print("Model loaded successfully!")

# 4. Define the root endpoint (for a simple health check)
@app.get("/")
def read_root():
    return {"status": "AuraLens API is running"}

# 5. Define the main captioning endpoint
@app.post("/caption")
async def create_caption(file: UploadFile = File(..., description="An image file to be captioned.")):
    """
    Receives an image, processes it with the AI model, and returns a caption.
    """
    # Read the image data from the uploaded file
    image_data = await file.read()
    
    # Use PIL (Pillow) to open the image from the in-memory data
    raw_image = Image.open(io.BytesIO(image_data)).convert("RGB")
    
    # Process the image and generate the caption
    inputs = processor(raw_image, return_tensors="pt")
    out = model.generate(**inputs, max_new_tokens=50)
    caption = processor.decode(out[0], skip_special_tokens=True)
    
    # Return the caption in a JSON response
    return {"caption": caption}