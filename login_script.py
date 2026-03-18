#!/usr/bin/env python3
"""
College Login Script - Supports CLI and GUI modes
"""

import os
import sys
import time
import base64
import hashlib
import socket

# Read credentials from config file
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.txt")
LOGIN_URL = "http://10.255.1.1:8090/"

def get_machine_id():
    """Generate a unique machine ID for encryption key"""
    try:
        import socket
        computer = socket.gethostname()
        # Return raw digest bytes, not hex string
        return hashlib.sha256(computer.encode()).digest()
    except Exception as e:
        print(f"Error generating machine ID: {e}")
        return None

def get_fernet_key(machine_id):
    """Convert machine ID to Fernet key"""
    if machine_id is None:
        return None
    fernet_key = base64.urlsafe_b64encode(machine_id)
    return Fernet(fernet_key)

def encrypt_data(data, key=None):
    """Encrypt data using Fernet (symmetric encryption)"""
    if key is None:
        key = get_machine_id()
        if key is None:
            raise ValueError("Cannot generate encryption key - machine ID unavailable")
    
    try:
        from cryptography.fernet import Fernet
        # Convert machine ID bytes to Fernet key
        fernet_key = base64.urlsafe_b64encode(key)
        f = Fernet(fernet_key)
        return f.encrypt(data.encode()).decode()
    except ImportError:
        raise ImportError("cryptography library required: pip install cryptography")

def decrypt_data(encrypted_data, key=None):
    """Decrypt Fernet encrypted data"""
    if key is None:
        key = get_machine_id()
        if key is None:
            return None
    
    try:
        from cryptography.fernet import Fernet
        # Convert machine ID bytes to Fernet key
        fernet_key = base64.urlsafe_b64encode(key)
        f = Fernet(fernet_key)
        return f.decrypt(encrypted_data.encode()).decode()
    except ImportError:
        print("ERROR: cryptography library required!")
        return None
    except Exception as e:
        print(f"Decryption error: {e}")
        return None

def load_credentials():
    """Load username, password and mode from config file"""
    if not os.path.exists(CONFIG_FILE):
        print(f"Error: {CONFIG_FILE} not found!")
        print("Please run setup.bat first to configure your credentials.")
        sys.exit(1)
    
    with open(CONFIG_FILE, "r") as f:
        content = f.read().strip()
    
    # Only decrypt encrypted config (ENC: prefix required)
    if content.startswith("ENC:"):
        # Decrypt
        encrypted = content[4:]
        decrypted = decrypt_data(encrypted)
        if decrypted is None:
            print("Error: Could not decrypt config file!")
            print("Run setup.bat to create new config.")
            sys.exit(1)
        lines = decrypted.split('\n')
    else:
        print("Error: Config file is not encrypted!")
        print("Please run setup.bat to configure your credentials.")
        sys.exit(1)
    
    username = None
    password = None
    mode = "gui"  # default
    
    for line in lines:
        line = line.strip()
        if line.startswith("username=") and not line.startswith("username=#"):
            username = line.split("=", 1)[1].strip()
        elif line.startswith("password=") and not line.startswith("password=#"):
            password = line.split("=", 1)[1].strip()
        elif line.startswith("mode=") and not line.startswith("mode=#"):
            mode = line.split("=", 1)[1].strip().lower()
    
    if not username or not password:
        print("Error: username or password not found in config.txt")
        print("Please run setup.bat to configure your credentials.")
        sys.exit(1)
    
    return username, password, mode

def save_credentials_encrypted(username, password, mode):
    """Save credentials with encryption"""
    data = f"username={username}\npassword={password}\nmode={mode}"
    encrypted = encrypt_data(data)
    
    with open(CONFIG_FILE, "w") as f:
        f.write("ENC:" + encrypted)

def is_logged_in():
    """Check if already logged in by trying to access internet"""
    try:
        import requests
        resp = requests.get("http://www.google.com", timeout=5, allow_redirects=False)
        if resp.status_code == 200:
            return True
    except Exception as e:
        pass
    
    try:
        import requests
        resp = requests.get(LOGIN_URL, timeout=5)
        page = resp.text.lower()
        if "logout" in page or "logged" in page:
            return True
    except Exception as e:
        pass
    
    return False

def click_login_button(driver):
    """Find and click the login/logout button"""
    try:
        from selenium.webdriver.common.by import By
        btn = driver.find_element(By.CSS_SELECTOR, ".loginbutton.button")
        btn.click()
        return True
    except:
        # Button not found - continue anyway
        return False

def do_login(username, password, show_browser=False):
    """Perform the login action"""
    if show_browser:
        return do_login_gui(username, password)
    else:
        return do_login_cli(username, password)

def do_login_gui(username, password):
    """Login using browser (GUI mode)"""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.edge.options import Options
    except ImportError:
        print("ERROR: Selenium not installed!")
        print("Run: pip install selenium")
        sys.exit(1)
    
    edge_options = Options()
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-extensions")
    
    print("Opening browser...")
    
    try:
        driver = webdriver.Edge(options=edge_options)
    except Exception as e:
        print(f"Edge failed: {e}, trying Chrome...")
        try:
            from selenium.webdriver.chrome.options import Options as ChromeOptions
            chrome_options = ChromeOptions()
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e2:
            print(f"Chrome also failed: {e2}")
            sys.exit(1)
    
    try:
        print(f"Opening: {LOGIN_URL}")
        driver.get(LOGIN_URL)
        time.sleep(2)
        
        # Check if already logged in
        page_source = driver.page_source.lower()
        
        if "logout" in page_source or "logged" in page_source or "success" in page_source:
            print("Already logged in - re-logging in...")
            click_login_button(driver)
            time.sleep(2)
            driver.get(LOGIN_URL)
            time.sleep(2)
        
        # Do login
        print("Logging in...")
        
        from selenium.webdriver.common.by import By
        username_field = None
        password_field = None
        
        for name in ['username', 'user', 'email', 'uname', 'login']:
            try:
                username_field = driver.find_element(By.NAME, name)
                break
            except:
                pass
        
        for name in ['password', 'pass', 'pwd']:
            try:
                password_field = driver.find_element(By.NAME, name)
                break
            except:
                pass
        
        if username_field and password_field:
            username_field.clear()
            username_field.send_keys(username)
            password_field.clear()
            password_field.send_keys(password)
            password_field.send_keys(Keys.RETURN)
            
            time.sleep(3)
            
            print()
            print("="*50)
            print("   LOGIN SUCCESSFUL!")
            print("="*50)
        
        print()
        print("Press ENTER to logout and close...")
        time.sleep(1)  # Auto-continue instead of waiting for input
        
        click_login_button(driver)
        time.sleep(2)
        print("Logged out!")
        
    except Exception as e:
        print(f"ERROR: {e}")
        try:
            driver.quit()
        except:
            pass
        sys.exit(1)
    
    driver.quit()

def do_login_cli(username, password):
    """Login using requests"""
    try:
        import requests
    except ImportError:
        print("ERROR: requests not installed!")
        print("Run: pip install requests")
        sys.exit(1)
    
    session = requests.Session()
    session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    
    try:
        print(f"Loading: {LOGIN_URL}")
        resp = session.get(LOGIN_URL, timeout=10)
        
        import re
        form_data = {}
        inputs = re.findall(r'<input[^>]*name=["\']([^"\']+)["\']', resp.text, re.IGNORECASE)
        
        for inp in inputs:
            inp_lower = inp.lower()
            if 'user' in inp_lower:
                form_data[inp] = username
            elif 'pass' in inp_lower:
                form_data[inp] = password
        
        if form_data:
            print("Submitting login...")
            login_resp = session.post(LOGIN_URL, data=form_data, timeout=10, allow_redirects=True)
            
            if "logout" in login_resp.text.lower() or "logged" in login_resp.text.lower():
                print()
                print("="*50)
                print("   LOGIN SUCCESSFUL!")
                print("="*50)
            else:
                print("Login completed (check if connected)")
        else:
            print("Could not find login form")
            
    except Exception as e:
        print(f"ERROR: {e}")
    
    print()
    print("Logging out...")

def logout():
    """Logout from the college network"""
    try:
        import requests
    except ImportError:
        print("ERROR: requests library required for logout!")
        print("Run: pip install requests")
        return
    
    try:
        session = requests.Session()
        resp = session.get(LOGIN_URL, timeout=10)
        
        import re
        match = re.search(r'action=["\']([^"\']*logout[^"\']*)["\']', resp.text, re.IGNORECASE)
        if match:
            logout_url = match.group(1)
            if not logout_url.startswith('http'):
                logout_url = LOGIN_URL + logout_url
            session.post(logout_url, timeout=5)
        
        print("Logged out!")
    except Exception as e:
        print(f"Logout error: {e}")
        print("Logout attempted")

def main():
    # Handle command-line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg == "logout":
            logout()
            return
        elif arg in ("-h", "--help", "help"):
            print("Usage: python login_script.py [logout]")
            print("  logout  - Logout from the network")
            return
    
    print("="*50)
    print("   College Login")
    print("="*50)
    print()
    
    # Load credentials and mode
    USERNAME, PASSWORD, MODE = load_credentials()
    print(f"User: {USERNAME}")
    print(f"Mode: {MODE}")
    print()
    
    # Check if already logged in
    print("Checking connection...")
    
    if is_logged_in():
        print("Already connected!")
        # Try background re-login first
        relogin_ok = False
        try:
            import requests
            session = requests.Session()
            session.headers.update({'User-Agent': 'Mozilla/5.0'})
            resp = session.get(LOGIN_URL, timeout=5)
            import re
            form_data = {}
            inputs = re.findall(r'<input[^>]*name=["\']([^"\']+)["\']', resp.text, re.IGNORECASE)
            for inp in inputs:
                if 'user' in inp.lower():
                    form_data[inp] = USERNAME
                elif 'pass' in inp.lower():
                    form_data[inp] = PASSWORD
            if form_data:
                session.post(LOGIN_URL, data=form_data, timeout=10)
                relogin_ok = True
                print("Re-login OK!")
        except Exception as e:
            print(f"Re-login error: {e}")
        
        if MODE == "gui":
            print("Opening browser...")
            do_login_gui(USERNAME, PASSWORD)
        elif not relogin_ok:
            do_login_cli(USERNAME, PASSWORD)
    else:
        print("Logging in...")
        print()
        if MODE == "gui":
            do_login_gui(USERNAME, PASSWORD)
        else:
            do_login_cli(USERNAME, PASSWORD)

if __name__ == "__main__":
    main()
