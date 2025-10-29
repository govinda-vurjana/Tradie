import pyautogui
import time
import pyperclip
time.sleep(5)  # Gives you time to move the mouse to the desired position
print(pyautogui.position())

pyautogui.click(2299, 482)
time.sleep(0.3)
pyautogui.hotkey('ctrl', 'a')
time.sleep(0.2)
pyperclip.copy(str(120))
pyautogui.hotkey('ctrl', 'v')
time.sleep(0.5)

