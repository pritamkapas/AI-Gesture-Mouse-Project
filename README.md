# AI Gesture Mouse Controller

Control your computer mouse using hand gestures detected by your webcam.

## Requirements
- Windows laptop/PC with a webcam
- Python 3.11 (recommended)
- VS Code with the Python extension

## Setup in VS Code

1. Extract this project folder.
2. Open the folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt terminal and run:
   ```cmd
   .venv\Scripts\activate.bat
   ```

6. Install packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Run the project:

   ```powershell
   python main.py
   ```

## Gestures
- Move index finger: move mouse pointer.
- Bring thumb and index fingertip together: left click.
- Press Q while the camera window is active: exit.

## Important notes
- Allow camera access when Windows asks.
- Keep your hand visible and well lit.
- Close other apps that may be using the webcam.
- Start with slow hand movements.
- To stop immediately, move the mouse to the top-left corner (PyAutoGUI failsafe).

## Your photo
You do not need to add a personal photo. The program uses the live webcam feed to detect your hand. The uploaded poster is only a visual reference.
