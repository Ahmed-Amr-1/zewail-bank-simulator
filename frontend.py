import tkinter as tk
from tkinter import messagebox
import backend  # استيراد منطق العمل من ملف عمر

# ===== إعدادات الواجهة =====
root = tk.Tk()
root.title(backend.APP_TITLE)
root.geometry("900x600")
root.configure(bg="white")

# ===== Sidebar =====
sidebar = tk.Frame(root, width=220, bg="white")
sidebar.pack(side="left", fill="y", padx=10, pady=10)

user_label = tk.Label(sidebar, text="Not logged in", bg="white", fg="black", font=("Arial", 11))
user_label.pack(pady=(0, 20))

btn_home = tk.Button(sidebar, text="🏠 Home", width=20)
btn_home.pack(pady=5)
btn_deposit = tk.Button(sidebar, text="💰 Deposit", width=20)
btn_deposit.pack(pady=5)
btn_withdraw = tk.Button(sidebar, text="💸 Withdraw", width=20)
btn_withdraw.pack(pady=5)

logout_btn = tk.Button(sidebar, text="🚪 Logout", bg="#ffcccc")
logout_btn.pack(side="bottom", pady=10)
logout_btn.pack_forget()

# ===== Main Frames =====
main = tk.Frame(root, bg="white")
main.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

auth_frame = tk.Frame(main, bg="white")
auth_frame.place(relx=0.5, rely=0.5, anchor="center")

home_frame = tk.Frame(main, bg="white")
home_frame.place(relwidth=1, relheight=1, x=0, y=0)

deposit_frame = tk.Frame(main, bg="white")
deposit_frame.place(relwidth=1, relheight=1, x=0, y=0)

withdraw_frame = tk.Frame(main, bg="white")
withdraw_frame.place(relwidth=1, relheight=1, x=0, y=0)

# ===== Auth Frame UI =====
tk.Label(auth_frame, text=f"🏦 {backend.APP_TITLE}", bg="white", fg="black", font=("Arial", 24, "bold")).pack(pady=(20, 5))
tk.Label(auth_frame, text="Login or create an account", bg="white", fg="black", font=("Arial", 12)).pack(pady=(0, 10))

form = tk.Frame(auth_frame, bg="white")
form.pack(pady=10)

tk.Label(form, text="Username", bg="white", fg="black").grid(row=0, column=0, padx=5, pady=5, sticky="w")
u_entry = tk.Entry(form, width=30)
u_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(form, text="Password", bg="white", fg="black").grid(row=1, column=0, padx=5, pady=5, sticky="w")
p_entry = tk.Entry(form, width=30, show="*")
p_entry.grid(row=1, column=1, padx=5, pady=5)

btn_frame = tk.Frame(form, bg="white")
btn_frame.grid(row=2, column=0, columnspan=2, pady=10)

btn_login = tk.Button(btn_frame, text="🔐 Login", width=15)
btn_login.grid(row=0, column=0, padx=5)
btn_signup = tk.Button(btn_frame, text="📝 Sign Up", width=15)
btn_signup.grid(row=0, column=1, padx=5)

# ===== Home Frame UI =====
balance_label = tk.Label(home_frame, text="Balance: 0.00 EGP", bg="white", fg="black", font=("Arial", 22, "bold"))
balance_label.pack(pady=15)

tk.Label(home_frame, text="Recent Transactions", bg="white", fg="black", font=("Arial", 14, "bold")).pack(pady=(10, 5))
tx_box = tk.Text(home_frame, width=60, height=15)
tx_box.pack(pady=10)

# ===== Deposit Frame UI =====
tk.Label(deposit_frame, text="💰 Deposit", bg="white", fg="black", font=("Arial", 22, "bold")).pack(pady=15)
deposit_entry = tk.Entry(deposit_frame, width=30)
deposit_entry.pack(pady=10)
deposit_btn = tk.Button(deposit_frame, text="Deposit")
deposit_btn.pack(pady=10)

# ===== Withdraw Frame UI =====
tk.Label(withdraw_frame, text="💸 Withdraw", bg="white", fg="black", font=("Arial", 22, "bold")).pack(pady=15)
withdraw_entry = tk.Entry(withdraw_frame, width=30)
withdraw_entry.pack(pady=10)
withdraw_btn = tk.Button(withdraw_frame, text="Withdraw")
withdraw_btn.pack(pady=10)

# ===== UI Functions =====
def update_home_ui():
    user_data = backend.get_user_data()
    if not user_data:
        balance_label.config(text="Balance: -")
        tx_box.delete("1.0", "end")
        tx_box.insert("1.0", "Not logged in")
        return
    
    bal = user_data.get("balance", 0.0)
    balance_label.config(text=f"Balance: {bal:.2f} EGP")
    tx_box.delete("1.0", "end")
    txs = user_data.get("transactions", [])[-10:]
    if not txs:
        tx_box.insert("1.0", "No transactions yet.")
        return
    lines = [f"{t['time']} | {t['type']} | {t['amount']:.2f}" for t in reversed(txs)]
    tx_box.insert("1.0", "\n".join(lines))

def show_frame(frame):
    auth_frame.lower()
    home_frame.lower()
    deposit_frame.lower()
    withdraw_frame.lower()
    frame.lift()
    update_home_ui()

def handle_login():
    success, msg = backend.login_logic(u_entry.get().strip(), p_entry.get().strip())
    if success:
        user_label.config(text=f"👤 @{backend.current_user}")
        logout_btn.pack(side="bottom", pady=10)
        messagebox.showinfo("Welcome", msg)
        show_frame(home_frame)
    else:
        messagebox.showerror("Error", msg)

def handle_signup():
    success, msg = backend.create_account_logic(u_entry.get().strip(), p_entry.get().strip())
    if success:
        messagebox.showinfo("Success", msg)
        p_entry.delete(0, "end")
    else:
        messagebox.showerror("Error", msg)

def handle_deposit():
    success, msg = backend.deposit_logic(deposit_entry.get().strip())
    if success:
        messagebox.showinfo("Success", msg)
        deposit_entry.delete(0, "end")
        update_home_ui()
    else:
        messagebox.showerror("Error", msg)

def handle_withdraw():
    amt = withdraw_entry.get().strip()
    if not amt:
        messagebox.showerror("Error", "Enter amount")
        return
    if messagebox.askyesno("Confirm", f"Confirm withdrawal?"):
        success, msg = backend.withdraw_logic(amt)
        if success:
            messagebox.showinfo("Success", msg)
            withdraw_entry.delete(0, "end")
            update_home_ui()
        else:
            messagebox.showerror("Error", msg)

def handle_logout():
    backend.logout_logic()
    user_label.config(text="Not logged in")
    logout_btn.pack_forget()
    show_frame(auth_frame)
    messagebox.showinfo("Logout", "Logged out successfully.")

# ===== Button Commands =====
btn_home.config(command=lambda: show_frame(home_frame))
btn_deposit.config(command=lambda: show_frame(deposit_frame))
btn_withdraw.config(command=lambda: show_frame(withdraw_frame))
deposit_btn.config(command=handle_deposit)
withdraw_btn.config(command=handle_withdraw)
btn_login.config(command=handle_login)
btn_signup.config(command=handle_signup)
logout_btn.config(command=handle_logout)

# Start App
show_frame(auth_frame)
root.mainloop()

