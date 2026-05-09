# AI Ambulance System 🚑

This is a real-time Ambulance tracking and booking system built with Flask, Leaflet (Maps), and MySQL. 

## ⚙️ Prerequisites
You need **Python** installed on your windows machine. A local `venv` (virtual environment) has already been set up for this project, along with all pip packages.

---

## 🚀 How to Run the Project from Scratch

Whenever you restart your PC or close the terminal, follow these exact 3 steps to turn the server back on:

### Step 1: Open a Terminal
Open a PowerShell or Command Prompt window inside the project folder:
`C:\Users\Acer\Desktop\AI_Ambulance_System`

### Step 2: Activate the Environment
You must activate the virtual environment so Python knows where all the downloaded packages are.
Run this command:
```powershell
.\venv\Scripts\activate
```
*(You should see `(venv)` appear on your command line!)*

### Step 3: Start the Server
Now just tell Python to run the app:
```powershell
python app.py
```
**Boom! 💥 The server is live!**

---

## 📱 How to Test on Multiple Devices (Local Network)

Once the server says `* Running on http://192.168.X.X:5000`:
1. **On your PC (The Driver):** Open your browser and go to `http://localhost:5000/driver` to open the driver dashboard.
2. **On your Phone (The Patient):** Connect to the **same Wi-Fi network** as your PC, then open your phone's browser and go directly to `http://192.168.X.X:5000/request` (replace the X's with your PC's actual local IP address shown in your terminal).

### 📍 A Note on Auto-GPS on Phones
Since you are testing locally on an `http://` link, your phone's browser will block GPS auto-tracking for security reasons (you will have to drag the pin on the map instead). 
If you want your phone to automatically pull your real GPS coordinates locally, you must tell Chrome to trust your PC's IP:
1. Open **Chrome** on your Android phone.
2. Search for: `chrome://flags/#unsafely-treat-insecure-origin-as-secure`
3. Type in your PC's exact URL: `http://192.168.X.X:5000`
4. Change the dropdown to **Enabled** and hit **Relaunch**.
Now, your phone will trust the local Ambulance server and GPS tracking will instantly work!
