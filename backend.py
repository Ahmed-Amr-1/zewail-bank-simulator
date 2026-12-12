import hashlib
import random
import time

# ===== الإعدادات العامة =====
APP_TITLE = "Zewail Bank"
MAX_LOGIN_ATTEMPTS = 3

# ===== قاعدة البيانات في الذاكرة =====
db = {"users": {}}
login_attempts = {}
current_user = None

# ===== دوال مساعدة (Backend Logic) =====
def hash_password(password):
    """تشفير كلمة المرور باستخدام SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def now():
    """الحصول على الوقت الحالي بتنسيق مقروء"""
    return time.strftime("%Y-%m-%d %H:%M:%S")

def gen_iban():
    """توليد رقم IBAN عشوائي"""
    return "EG" + "".join(str(random.randint(0, 9)) for _ in range(18))

def create_account_logic(username, password):
    """منطق إنشاء حساب جديد"""
    if not username or not password:
        return False, "Enter username and password"
    if username in db["users"]:
        return False, "Username exists"
    if len(password) < 6:
        return False, "Password must be 6+ characters"
    
    db["users"][username] = {
        "password": hash_password(password),
        "balance": 0.0,
        "iban": gen_iban(),
        "transactions": [],
        "created_at": now()
    }
    return True, "Account created! Please login."

def login_logic(username, password):
    """منطق تسجيل الدخول"""
    global current_user
    if not username or not password:
        return False, "Enter username and password"
    
    if username in login_attempts:
        attempts, last_time = login_attempts[username]
        if attempts >= MAX_LOGIN_ATTEMPTS and (time.time() - last_time) < 300:
            return False, "Locked: Too many attempts. Wait 5 minutes."
        elif (time.time() - last_time) >= 300:
            login_attempts[username] = [0, time.time()]
            
    hashed = hash_password(password)
    if username in db["users"] and db["users"][username]["password"] == hashed:
        current_user = username
        if username in login_attempts:
            del login_attempts[username]
        return True, f"Welcome {username}!"
    
    if username not in login_attempts:
        login_attempts[username] = [0, time.time()]
    attempts, _ = login_attempts[username]
    login_attempts[username] = [attempts + 1, time.time()]
    remaining = MAX_LOGIN_ATTEMPTS - (attempts + 1)
    
    if remaining > 0:
        return False, f"Invalid credentials. {remaining} attempts left."
    else:
        return False, "Account locked. Try again in 5 minutes."

def deposit_logic(amount_str):
    """منطق الإيداع"""
    global current_user
    if not current_user:
        return False, "Not logged in"
    try:
        v = round(float(amount_str), 2)
        if v <= 0:
            raise ValueError
    except:
        return False, "Invalid amount"
    
    db["users"][current_user]["balance"] += v
    db["users"][current_user]["transactions"].append({
        "time": now(),
        "type": "Deposit",
        "amount": v
    })
    return True, f"Deposited {v} EGP"

def withdraw_logic(amount_str):
    """منطق السحب"""
    global current_user
    if not current_user:
        return False, "Not logged in"
    try:
        v = round(float(amount_str), 2)
        if v <= 0:
            raise ValueError
    except:
        return False, "Invalid amount"
    
    if v > db["users"][current_user]["balance"]:
        return False, "Insufficient funds"
    
    db["users"][current_user]["balance"] -= v
    db["users"][current_user]["transactions"].append({
        "time": now(),
        "type": "Withdraw",
        "amount": v
    })
    return True, f"Withdrew {v} EGP"

def get_user_data():
    """الحصول على بيانات المستخدم الحالي"""
    if not current_user:
        return None
    return db["users"][current_user]

def logout_logic():
    """منطق تسجيل الخروج"""
    global current_user
    current_user = None
    return True, "Logged out successfully."
