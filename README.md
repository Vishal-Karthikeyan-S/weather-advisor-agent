# Weather Advisor Agent

A Python-based AI agent that analyzes weather conditions and outputs recommendations and clothes advice.

## Original Documentation

# AeroAdvisor: Lyzr AI Weather & Lifestyle Planner

AeroAdvisor is a modern, premium web application built with Python and Flask. It retrieves a 6-day weather forecast for any city using the free, no-key-required **Open-Meteo API** and utilizes a custom **Lyzr AI Agent** (powered by OpenAI) to generate daily personalized clothing styling tips and activity recommendations.

---

## 🌟 Key Features
- **Instant Weather Lookup:** Retrieves a 6-day forecast including temperatures, rain/precipitation, wind speeds, and descriptive weather icons.
- **Lyzr AI Custom Agent:** Defines an intelligent personal stylist and activity planner agent.
- **Personalized Outfit Suggestions:** Tailors styling, color choices, layers, and footwear recommendations day-by-day.
- **Smart Activity Guide:** Suggests suitable indoor/outdoor activities and notes activities to avoid.
- **Glassmorphic UI:** A premium, dark-mode design with glowing background elements and smooth micro-animations.
- **Double-Method API Key Setup:** Key can be configured via environment file (`.env`) or securely set in the app UI session settings.

---

## 💻 Detailed Setup Guide for Windows Laptops

Follow these step-by-step instructions to get the application running on your Windows machine.

### Step 1: Install Python
AeroAdvisor requires Python (version 3.8 to 3.12 recommended).
1. Go to the official download page: [python.org/downloads](https://www.python.org/downloads/) and download the Windows installer.
2. Run the downloaded installer.
3. **CRITICAL STEP:** In the installation window, check the box at the bottom that says **"Add python.exe to PATH"**. (If you skip this, the `python` command will not work in your command prompt).
4. Click **Install Now** and wait for it to finish.

### Step 2: Open Command Prompt or PowerShell
1. Open the folder containing the project files in File Explorer.
2. Click on the address bar at the top of File Explorer, type `cmd`, and press **Enter**. This opens a Command Prompt window pre-directed to your project folder.
   *(Alternatively, right-click inside the folder, select **"Open in Terminal"** or **"Open PowerShell window here"**)*.

### Step 3: Create a Virtual Environment
A virtual environment keeps the project dependencies isolated from the rest of your system.
Run the following command:
```cmd
python -m venv venv
```
*Note: A folder named `venv` will be created inside your project directory.*

### Step 4: Activate the Virtual Environment
Activate the virtual environment to ensure all packages install locally:

- **If using Command Prompt (`cmd`):**
  ```cmd
  venv\Scripts\activate
  ```
- **If using PowerShell:**
  ```powershell
  venv\Scripts\activate.ps1
  ```
  *Note: If PowerShell shows an execution policy error, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` first, then run the activation script.*

When activated, you will see `(venv)` prepended to your command prompt line.

### Step 5: Install Project Dependencies
Use `pip` to install all the required libraries:
```cmd
pip install -r requirements.txt
```
*Wait a few moments for Flask, Requests, Lyzr-Automata, and OpenAI packages to install.*

### Step 6: Configure Environment Variables
You need an OpenAI API key to power the Lyzr AI Advisor. You have two options:

#### Option A: Using a `.env` File (Recommended)
1. In the project folder, make a copy of `.env.example` and rename it to `.env`.
   - In Command Prompt, run:
     ```cmd
     copy .env.example .env
     ```
2. Open the `.env` file in Notepad (or any text editor).
3. Replace `your_openai_api_key_here` with your actual OpenAI API Key (starts with `sk-...`).
4. Save and close the file.

#### Option B: Configure Directly in Web Interface
If you don't want to create files, you can launch the app and click the **"Configure OpenAI Key"** button at the top-right corner to save it temporarily in your browser session.

### Step 7: Launch the Application
Start the Flask local development server:
```cmd
python app.py
```
You should see output indicating that the server is running on `http://127.0.0.1:5000/`.

### Step 8: Access AeroAdvisor
1. Open your web browser (Chrome, Edge, Firefox, etc.).
2. Go to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**
3. Search for a city name (e.g., `New York`, `London`, `Sydney`) and enjoy the AI weather styling planner!

---

## 🛠️ Troubleshooting Common Windows Issues

- **Issue: `python` or `pip` is not recognized as an internal or external command**
  - **Reason:** Python was not added to your system PATH during installation.
  - **Solution:** Re-run the Python installer, select **Modify**, check **"Add python.exe to PATH"**, and complete installation. Then restart your Command Prompt.

- **Issue: Execution policy error in PowerShell**
  - **Reason:** Windows prevents running script files in PowerShell by default.
  - **Solution:** Run the command: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` and type `Y` to confirm. Then run the activation script again.

- **Issue: Lyzr Agent outputs raw text instead of card layouts**
  - **Reason:** The OpenAI API key used might be invalid, or rate limits were exceeded, forcing the agent pipeline to fail.
  - **Solution:** Check the command prompt terminal window for exact error logs. Ensure your OpenAI key is active and has sufficient API credits.

---

## 📁 Project Structure
- `app.py` - Flask backend handling HTTP requests, Open-Meteo REST calls, and Lyzr AI Agent Pipelines.
- `requirements.txt` - Python dependencies list.
- `static/style.css` - Custom styling specifying colors, layout, gradients, and glassmorphic designs.
- `templates/index.html` - UI structure, rendering logic, SVG icons, and AJAX routines.
- `.env.example` - Configuration settings template.