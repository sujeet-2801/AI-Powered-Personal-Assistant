import os
import subprocess
import webbrowser
from datetime import datetime

from modules.satellite import (
    configure_modem,
    configure_service,
    get_service_url,
    get_status,
    help_text as satellite_help,
)
from modules.network_manager import handle_network_command
from modules.device_manager import handle_device_command
from modules.command_router import route as route_local_command
from modules.system import open_app

try:
    import pyautogui
except ImportError:
    pyautogui = None


def execute(command):

    command = command.lower().strip()

    # Central local-first router. Returning None is the sole path to Gemini.
    routed_reply = route_local_command(command)
    if routed_reply is not None:
        return routed_reply

    # Network questions are deliberately resolved locally before every other
    # command path. A None result means the request is not network-related and
    # can continue to Gemini through main.py.
    network_reply = handle_network_command(command)
    if network_reply is not None:
        return network_reply

    device_reply = handle_device_command(command)
    if device_reply is not None:
        return device_reply

    # ======================================
    # SATELLITE CONNECTIVITY
    # Jarvis -> modem -> antenna -> network -> service
    # ======================================
    if command in {"satellite status", "check satellite", "check satellite status"}:
        return get_status()

    elif command.startswith("configure satellite modem "):
        address = command.replace("configure satellite modem ", "", 1)
        return configure_modem(address)

    elif command.startswith("configure satellite service "):
        address = command.replace("configure satellite service ", "", 1)
        return configure_service(address)

    elif command in {"open satellite service", "open custom satellite service"}:
        service_url = get_service_url()
        if not service_url:
            return "No custom satellite service is configured yet."
        webbrowser.open(service_url)
        return "Opening the custom satellite service."

    elif command in {"satellite help", "satellite commands"}:
        return satellite_help()

    # ======================================
    # OPEN CHROME
    # ======================================
    if "open chrome" in command:
        return open_app("chrome")

    # ======================================
    # OPEN MICROSOFT EDGE
    # ======================================
    elif "open edge" in command:
        return open_app("edge")

    # ======================================
    # OPEN FIREFOX
    # ======================================
    elif "open firefox" in command:
        return open_app("firefox")

    # ======================================
    # OPEN VISUAL STUDIO CODE
    # ======================================
    elif (
        "open vs code" in command
        or "open vscode" in command
        or "open visual studio code" in command
        or "open code" in command
    ):

        try:
            subprocess.Popen(["code"])
        except FileNotFoundError:
            try:
                os.system(
                    r'start "" "%LocalAppData%\Programs\Microsoft VS Code\Code.exe"'
                )
            except Exception:
                return "Visual Studio Code is not installed."

        return "Opening Visual Studio Code."

    # ======================================
    # OPEN NOTEPAD
    # ======================================
    elif "open notepad" in command:

        subprocess.Popen("notepad")

        return "Opening Notepad."

    # ======================================
    # OPEN CALCULATOR
    # ======================================
    elif "open calculator" in command or "open calc" in command:

        subprocess.Popen("calc")

        return "Opening Calculator."

    # ======================================
    # OPEN PAINT
    # ======================================
    elif "open paint" in command:

        subprocess.Popen("mspaint")

        return "Opening Paint."

    # ======================================
    # OPEN COMMAND PROMPT
    # ======================================
    elif "open command prompt" in command or "open cmd" in command:

        subprocess.Popen("cmd")

        return "Opening Command Prompt."

    # ======================================
    # OPEN POWERSHELL
    # ======================================
    elif "open powershell" in command:

        subprocess.Popen("powershell")

        return "Opening PowerShell."

    # ======================================
    # OPEN FILE EXPLORER
    # ======================================
    elif "open file explorer" in command:

        subprocess.Popen("explorer")

        return "Opening File Explorer."

    # ======================================
    # OPEN DOWNLOADS
    # ======================================
    elif "open downloads" in command:

        downloads = os.path.join(
            os.path.expanduser("~"),
            "Downloads"
        )

        subprocess.Popen(f'explorer "{downloads}"')

        return "Opening Downloads."

    # ======================================
    # OPEN DOCUMENTS
    # ======================================
    elif "open documents" in command:

        documents = os.path.join(
            os.path.expanduser("~"),
            "Documents"
        )

        subprocess.Popen(f'explorer "{documents}"')

        return "Opening Documents."

    # ======================================
    # OPEN DESKTOP
    # ======================================
    elif "open desktop" in command:

        desktop = os.path.join(
            os.path.expanduser("~"),
            "Desktop"
        )

        subprocess.Popen(f'explorer "{desktop}"')

        return "Opening Desktop."

    # ======================================
    # OPEN YOUTUBE
    # ======================================
    elif "open youtube" in command:

        webbrowser.open("https://www.youtube.com")

        return "Opening YouTube."

    # ======================================
    # OPEN GOOGLE
    # ======================================
    elif "open google" in command:

        webbrowser.open("https://www.google.com")

        return "Opening Google."

    # ======================================
    # OPEN GMAIL
    # ======================================
    elif "open gmail" in command:

        webbrowser.open("https://mail.google.com")

        return "Opening Gmail."

    # ======================================
    # OPEN GITHUB
    # ======================================
    elif "open github" in command:

        webbrowser.open("https://github.com")

        return "Opening GitHub."

    # ======================================
    # OPEN CHATGPT
    # ======================================
    elif "open chatgpt" in command:

        webbrowser.open("https://chat.openai.com")

        return "Opening ChatGPT."

    # ======================================
    # OPEN WHATSAPP WEB
    # ======================================
    elif "open whatsapp web" in command:

        webbrowser.open("https://web.whatsapp.com")

        return "Opening WhatsApp Web."

    # ======================================
    # OPEN SPOTIFY
    # ======================================
    elif "open spotify" in command:
        return open_app("spotify")

    # ======================================
    # OPEN OUTLOOK
    # ======================================
    elif "open outlook" in command:
        return open_app("outlook")

    # ======================================
    # OPEN WHATSAPP
    # ======================================
    elif "open whatsapp" in command:
        result = open_app("whatsapp")
        # If open_app failed (contains failure indicators), fallback to WhatsApp Web
        if result and ("failed" in result.lower() or "could not" in result.lower()):
            try:
                webbrowser.open("https://web.whatsapp.com")
                return "Opened WhatsApp Web as a fallback."
            except Exception:
                return result
        return result

    # ======================================
    # GOOGLE SEARCH
    # ======================================
    elif command.startswith("search "):

        query = command.replace("search", "", 1).strip()

        webbrowser.open(
            f"https://www.google.com/search?q={query}"
        )

        return f"Searching Google for {query}."

    elif command.startswith("google "):

        query = command.replace("google", "", 1).strip()

        webbrowser.open(
            f"https://www.google.com/search?q={query}"
        )

        return f"Searching Google for {query}."

    # ======================================
    # YOUTUBE SEARCH
    # ======================================
    elif command.startswith("play "):

        video = command.replace("play", "", 1).strip()

        webbrowser.open(
            f"https://www.youtube.com/results?search_query={video}"
        )

        return f"Playing {video} on YouTube."

    elif command.startswith("youtube "):

        video = command.replace("youtube", "", 1).strip()

        webbrowser.open(
            f"https://www.youtube.com/results?search_query={video}"
        )

        return f"Searching YouTube for {video}."

    # ======================================
    # OPEN WEBSITE
    # ======================================
    elif command.startswith("open website "):

        website = command.replace(
            "open website", "", 1
        ).strip()

        if not website.startswith("http"):
            website = "https://" + website

        webbrowser.open(website)

        return "Opening website."

    # ======================================
    # CURRENT TIME
    # ======================================
    elif (
        "time" in command
        or "current time" in command
        or "what's the time" in command
        or "what is the time" in command
    ):

        current = datetime.now().strftime("%I:%M %p")

        return f"The current time is {current}."

    # ======================================
    # CURRENT DATE
    # ======================================
    elif (
        "date" in command
        or "today's date" in command
        or "today date" in command
    ):

        today = datetime.now().strftime("%d %B %Y")

        return f"Today is {today}."

    # ======================================
    # DAY
    # ======================================
    elif "day" in command:

        today = datetime.now().strftime("%A")

        return f"Today is {today}."

    # ======================================
    # SCREENSHOT
    # ======================================
    elif (
        "take screenshot" in command
        or "capture screen" in command
    ):

        if pyautogui is None:
            return "Screenshot feature requires pyautogui."

        filename = datetime.now().strftime(
            "Screenshot_%Y%m%d_%H%M%S.png"
        )

        screenshot = pyautogui.screenshot()

        screenshot.save(filename)

        return f"Screenshot saved as {filename}."

    # ======================================
    # SHOW CURRENT DIRECTORY
    # ======================================
    elif (
        "current directory" in command
        or "working directory" in command
    ):

        return os.getcwd()

    # ======================================
    # OPEN PYTHON WEBSITE
    # ======================================
    elif "open python" in command:

        webbrowser.open("https://python.org")

        return "Opening Python website."

    # ======================================
    # OPEN STACK OVERFLOW
    # ======================================
    elif "open stack overflow" in command:

        webbrowser.open("https://stackoverflow.com")

        return "Opening Stack Overflow."

    # ======================================
    # OPEN LINKEDIN
    # ======================================
    elif "open linkedin" in command:

        webbrowser.open("https://linkedin.com")

        return "Opening LinkedIn."

    # ======================================
    # OPEN FACEBOOK
    # ======================================
    elif "open facebook" in command:

        webbrowser.open("https://facebook.com")

        return "Opening Facebook."

    # ======================================
    # OPEN INSTAGRAM
    # ======================================
    elif "open instagram" in command:

        webbrowser.open("https://instagram.com")

        return "Opening Instagram."

    # ======================================
    # OPEN TWITTER / X
    # ======================================
    elif (
        "open twitter" in command
        or "open x" in command
    ):

        webbrowser.open("https://x.com")

        return "Opening X."

    # ======================================
    # OPEN AMAZON
    # ======================================
    elif "open amazon" in command:

        webbrowser.open("https://amazon.in")

        return "Opening Amazon."

    # ======================================
    # OPEN FLIPKART
    # ======================================
    elif "open flipkart" in command:

        webbrowser.open("https://flipkart.com")

        return "Opening Flipkart."

    # ======================================
    # OPEN NETFLIX
    # ======================================
    elif "open netflix" in command:

        webbrowser.open("https://netflix.com")

        return "Opening Netflix."

    # ======================================
    # OPEN HOTSTAR
    # ======================================
    elif (
        "open hotstar" in command
        or "open disney" in command
    ):

        webbrowser.open("https://www.hotstar.com")

        return "Opening Disney+ Hotstar."

       # ======================================
    # CLOSE CHROME
    # ======================================
    elif "close chrome" in command:

        os.system("taskkill /F /IM chrome.exe")

        return "Closing Chrome."

    # ======================================
    # CLOSE EDGE
    # ======================================
    elif "close edge" in command:

        os.system("taskkill /F /IM msedge.exe")

        return "Closing Microsoft Edge."

    # ======================================
    # CLOSE FIREFOX
    # ======================================
    elif "close firefox" in command:

        os.system("taskkill /F /IM firefox.exe")

        return "Closing Firefox."

    # ======================================
    # CLOSE NOTEPAD
    # ======================================
    elif "close notepad" in command:

        os.system("taskkill /F /IM notepad.exe")

        return "Closing Notepad."

    # ======================================
    # CLOSE CALCULATOR
    # ======================================
    elif "close calculator" in command or "close calc" in command:

        os.system("taskkill /F /IM CalculatorApp.exe")
        os.system("taskkill /F /IM calculator.exe")

        return "Closing Calculator."

    # ======================================
    # CLOSE VS CODE
    # ======================================
    elif (
        "close vs code" in command
        or "close vscode" in command
        or "close code" in command
    ):

        os.system("taskkill /F /IM Code.exe")

        return "Closing Visual Studio Code."

    # ======================================
    # CLOSE WHATSAPP
    # ======================================
    elif "close whatsapp" in command:

        os.system("taskkill /F /IM WhatsApp.exe")

        return "Closing WhatsApp."

    # ======================================
    # CLOSE SPOTIFY
    # ======================================
    elif "close spotify" in command:

        os.system("taskkill /F /IM Spotify.exe")

        return "Closing Spotify."

    # ======================================
    # CLOSE CURRENT WINDOW
    # ======================================
    elif "close window" in command:

        if pyautogui is None:
            return "pyautogui is not installed."

        pyautogui.hotkey("alt", "f4")

        return "Closing current window."

    # ======================================
    # LOCK COMPUTER
    # ======================================
    elif (
        "lock computer" in command
        or "lock pc" in command
        or "lock system" in command
    ):

        os.system("rundll32.exe user32.dll,LockWorkStation")

        return "Locking your computer."

    # ======================================
    # SHUTDOWN
    # ======================================
    elif command in [
        "shutdown",
        "shutdown computer",
        "turn off computer",
        "power off",
    ]:

        os.system("shutdown /s /t 5")

        return "Shutting down your computer in five seconds."

    # ======================================
    # RESTART
    # ======================================
    elif command in [
        "restart",
        "restart computer",
        "reboot",
    ]:

        os.system("shutdown /r /t 5")

        return "Restarting your computer."

    # ======================================
    # SLEEP
    # ======================================
    elif command in [
        "sleep",
        "sleep laptop",
        "sleep computer",
    ]:

        os.system(
            "rundll32.exe powrprof.dll,SetSuspendState 0,1,0"
        )

        return "Putting your computer to sleep."

    # ======================================
    # MUTE
    # ======================================
    elif "mute" in command:

        if pyautogui is None:
            return "pyautogui is not installed."

        pyautogui.press("volumemute")

        return "Muted."

    # ======================================
    # VOLUME UP
    # ======================================
    elif (
        "volume up" in command
        or "increase volume" in command
    ):

        if pyautogui is None:
            return "pyautogui is not installed."

        for _ in range(5):
            pyautogui.press("volumeup")

        return "Increasing volume."

    # ======================================
    # VOLUME DOWN
    # ======================================
    elif (
        "volume down" in command
        or "decrease volume" in command
    ):

        if pyautogui is None:
            return "pyautogui is not installed."

        for _ in range(5):
            pyautogui.press("volumedown")

        return "Decreasing volume."

    # ======================================
    # EXIT JARVIS
    # ======================================
    elif command in [
        "exit jarvis",
        "quit jarvis",
        "goodbye",
        "bye",
    ]:

        return "EXIT"

    # ======================================
    # LOCAL HELP
    # ======================================
    elif "help" == command:

        return (
            "You can ask me to open or close applications, search Google, "
            "play YouTube videos, tell the time or date, take screenshots, "
            "lock, restart, shut down, or sleep your computer. "
            "You can also say network status, Wi-Fi status, 5G status, "
            "or satellite help for connectivity commands."
        )

    # ======================================
    # UNKNOWN COMMAND
    # ======================================
    return None
