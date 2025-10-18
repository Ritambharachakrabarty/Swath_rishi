# Import the necessary libraries
import pytesseract
from PIL import Image
import google.generativeai as genai
import os
from dotenv import load_dotenv # Used to load environment variables from .env file

# --- Configuration ---
# 1. Load environment variables from the .env file
load_dotenv()

# 2. Set the path to the Tesseract executable
# Make sure this path is correct for your system
try:
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
except Exception as e:
    print(f"Configuration Error: Could not set Tesseract path. Make sure Tesseract is installed. Error: {e}")
    exit()

# 3. Configure Google AI with the API key from the .env file
api_key = os.getenv("GOOGLE_AI_API_KEY")
if not api_key:
    print("❌ Error: GOOGLE_AI_API_KEY not found in .env file.")
    exit()
genai.configure(api_key=api_key)

# --- Main Logic ---
def extract_text_from_image(image_path):
    """
    Extracts text from a single image file using Tesseract OCR.
    """
    if not os.path.exists(image_path):
        print(f"❌ Error: The file '{image_path}' was not found.")
        return None

    try:
        with Image.open(image_path) as img:
            print(f"\n✅ Processing image: {image_path}")
            text = pytesseract.image_to_string(img)
            return text
    except pytesseract.TesseractNotFoundError:
        print("❌ Tesseract Error: Tesseract is not installed or the path is incorrect.")
        return None
    except Exception as e:
        print(f"❌ An unexpected error occurred while processing {image_path}: {e}")
        return None

def process_all_reports(folder_path):
    """
    Finds all images in a given folder and processes them.
    """
    if not os.path.isdir(folder_path):
        print(f"❌ Error: The folder '{folder_path}' was not found.")
        return

    # Define which file extensions to look for
    image_extensions = ('.png', '.jpg', '.jpeg', '.tiff', '.bmp', '.gif')

    # Loop through every file in the specified folder
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(image_extensions):
            full_path = os.path.join(folder_path, filename)
            
            # Extract text from the current image
            extracted_text = extract_text_from_image(full_path)
            
            if extracted_text and extracted_text.strip():
                print("\n--- Extracted Text ---")
                print(extracted_text)
                print("----------------------\n")
                
                # --- Send extracted text to Gemini for analysis ---
                try:
                    print("🤖 Sending text to Gemini for summarization...")
                    
                    # Using the latest recommended model for best compatibility
                    model = genai.GenerativeModel('gemini-1.5-flash-latest')
                    
                    # You can change the prompt to whatever you need
                    prompt = f"Please summarize the following extracted text from a report: {extracted_text}"
                    response = model.generate_content(prompt)
                    
                    print("\n--- AI Summary ---")
                    print(response.text)
                    print("------------------\n")
                except Exception as e:
                    print(f"❌ Could not get summary from AI. Error: {e}")
            else:
                print(f"⚠️ No text could be extracted from {filename}.")

# --- Execution ---
if __name__ == "__main__":
    # Specify the path to the folder containing the reports
    report_folder = 'report'
    
    # Start the process
    process_all_reports(report_folder)