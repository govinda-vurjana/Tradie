import os, base64
from mimetypes import guess_type
from openai import OpenAI    
import os
import time
import pyautogui
import cv2
import numpy as np
from trading_config import TradingConfig

OPENAI_API_KEY = TradingConfig.API_KEYS['openai']

 # pip install --upgrade openai

# ------------------------------------------------------------------
# 1)  Set your key (or rely on the OPENAI_API_KEY env‑var)
# ------------------------------------------------------------------
client = OpenAI(api_key=OPENAI_API_KEY)

# ------------------------------------------------------------------
# 2)  Helper: encode a local image as a data‑URL the API will accept
# ------------------------------------------------------------------

# Define directories
save_path = "dataset/"
screenshot_dir = os.path.join(save_path, "screenshots")
data_dir = os.path.join(save_path, "data")

os.makedirs(screenshot_dir, exist_ok=True)
os.makedirs(data_dir, exist_ok=True)

# Screenshot region
top_left = (237, 338)
bottom_right = (2138, 1520)



# top_left      = (71, 86)     # x, y
# bottom_right  = (2428, 1593)   # x, y
width, height = bottom_right[0] - top_left[0], bottom_right[1] - top_left[1]

print("✅ Directories set up.")




# Capture screenshot function
def capture_screenshot():
    timestamp = time.strftime("%H%M%S")
    screenshot_path = os.path.join(screenshot_dir, f"{timestamp}.png")
    print("📸 Capturing screenshot...")
    
    screenshot = pyautogui.screenshot(region=(top_left[0], top_left[1], width, height))
    screenshot.save(screenshot_path)
    screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    print(f"✅ Screenshot saved: {screenshot_path}")
    return screenshot, screenshot_path

def local_image_to_data_url(path: str) -> str:
    mime_type, _ = guess_type(path)
    if mime_type is None:
        mime_type = "application/octet-stream"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"

# ------------------------------------------------------------------
# 3)  Core function: get BUY / SELL from the model
# ------------------------------------------------------------------
def analyse_chart(
    image_path: str,
    user_prompt: str,
    model: str = "gpt-4o"     # any vision‑enabled model works
) -> str:
    data_url = local_image_to_data_url(image_path)

    messages = [
        {
            "role": "system",
            "content": (
                "You are a trading assistant. "
                "Look only at the supplied chart image and the user's question."
                "Respond with the single word BUY if you judge price is likely to rise, "
                "or SELL if you judge price is likely to fall. No other words."
            ),
        },
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": data_url, "detail": "high"},  # high‑res analysis
                },
            ],
        },
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=2,
        temperature=0,
    )

    # Extract and normalise the model's single‑word answer
    decision = response.choices[0].message.content.strip().upper()
    return decision   # 'BUY' or 'SELL'


# Automated click function
# def click_button(action):
#     positions = {"SELL": (2336, 690), "BUY": (2336, 531)}
#     # positions = {"SELL": (2501, 229), "BUY": (2501, 173)}
#     if action in positions:
#         pyautogui.click(*positions[action])
#         print(f"✅ Clicked {action} button.")

# ------------------------------------------------------------------
# 4)  Example usage
# ------------------------------------------------------------------


if __name__ == "__main__":
    # take the screen short here, 
    time.sleep(5)
    

    # while True:

    screenshot, screenshot_path = capture_screenshot()
    # img = cv2.imread(screenshot_path)

    # # Display the image (works only with GUI-supported environments)
    # cv2.imshow("Chart", img)
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()


    signal = analyse_chart(
        screenshot_path,
        """explain in detail the info present in the chart and come up with a decision SELL or BUY."""
    )
    print("Model signal:", signal)
        # time.sleep(120)
        # click_button(signal)




