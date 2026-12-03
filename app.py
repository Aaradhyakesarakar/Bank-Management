import json
import os
import random
import string

import streamlit as st

DB_FILE = "data.json"
MAX_DEPOSIT = 10000

st.set_page_config(page_title="Python Bank", page_icon="🏦", layout="centered")


# ---------------------------------------------------------------- storage
def load_data():
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r") as fs:
            return json.load(fs)
    except (json.JSONDecodeError, OSError):
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        json.dump(data, fs, indent=2)


def generate_account(existing):
    taken = {u["accountNo"] for u in existing}
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*()_", k=1)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if acc not in taken:
            return acc


def find_user(data, account_no, pin):
    """Return the matching user dict (same object as in `data`) or None."""
    try:
        pin = int(pin)
    except (TypeError, ValueError):
        return None
    for u in data:
        if u["accountNo"] == account_no.strip() and u["pin"] == pin:
            return u
    return None


def valid_pin(pin_text):
    return pin_text.isdigit() and len(pin_text) == 4 and pin_text[0] != "0"


# ---------------------------------------------------------------- shared UI
def login_fields(prefix):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"{prefix}_acc")
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"{prefix}_pin")
    return acc, pin


# ---------------------------------------------------------------- pages
def page_home():
    data = load_data()
    st.title("🏦 Python Bank")
    st.caption("A simple bank management system built with Python & Streamlit.")

    c1, c2 = st.columns(2)
    c1.metric("Total accounts", len(data))
    c2.metric("Total funds held", f"₹ {sum(u['balance'] for u in data):,}")

    st.markdown(
        """
        ### What you can do
        - ➕ **Create** a new account
        - 💰 **Deposit** money (up to ₹10,000 per transaction)
        - 💸 **Withdraw** money
        - 📄 **View** your account details
        - ✏️ **Update** your profile
        - 🗑️ **Delete** your account

        Use the menu on the left to get started.
        """
    )
    st.info("This is a demo app. Please don't enter real personal or banking information.")


def page_create():
    st.header("➕ Create account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Full name")
        age = st.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        phone = st.text_input("Contact number")
        email = st.text_input("Email")
        pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4,
                            help="Must be exactly 4 digits and cannot start with 0.")
        submitted = st.form_submit_button("Create account", use_container_width=True)

    if submitted:
        if not name.strip() or not phone.strip() or not email.strip():
            st.error("Please fill in all the fields.")
        elif age < 18:
            st.error("You must be at least 18 years old to open an account.")
        elif not valid_pin(pin):
            st.error("PIN must be exactly 4 digits (and cannot start with 0).")
        else:
            data = load_data()
            info = {
                "name": name.strip(),
                "age": int(age),
                "Phone": phone.strip(),
                "email": email.strip(),
                "pin": int(pin),
                "accountNo": generate_account(data),
                "balance": 0,
            }
            data.append(info)
            save_data(data)
            st.success("Bank account created successfully! 🎉")
            st.warning("Save your account number — you'll need it to log in to every action.")
            st.code(info["accountNo"], language=None)
            st.json({k: v for k, v in info.items() if k != "pin"})


def page_deposit():
    st.header("💰 Deposit money")
    with st.form("deposit_form"):
        acc, pin = login_fields("dep")
        amount = st.number_input("Amount (₹)", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Deposit", use_container_width=True)

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > MAX_DEPOSIT:
            st.error(f"Sorry, you can deposit at most ₹{MAX_DEPOSIT:,} at a time.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"₹{int(amount):,} deposited successfully.")
            st.metric("New balance", f"₹ {user['balance']:,}")
            st.balloons()


def page_withdraw():
    st.header("💸 Withdraw money")
    with st.form("withdraw_form"):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount (₹)", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Withdraw", use_container_width=True)

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        elif amount <= 0:
            st.error("Invalid amount.")
        elif user["balance"] < amount:
            st.error("Insufficient funds.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"₹{int(amount):,} withdrawn successfully.")
            st.metric("Remaining balance", f"₹ {user['balance']:,}")


def page_details():
    st.header("📄 Account details")
    with st.form("details_form"):
        acc, pin = login_fields("det")
        submitted = st.form_submit_button("Show details", use_container_width=True)

    if submitted:
        user = find_user(load_data(), acc, pin)
        if not user:
            st.error("No such user exists.")
        else:
            st.metric("Balance", f"₹ {user['balance']:,}")
            st.markdown(
                f"""
                | Field | Value |
                |---|---|
                | **Name** | {user['name']} |
                | **Age** | {user['age']} |
                | **Phone** | {user['Phone']} |
                | **Email** | {user['email']} |
                | **Account No.** | `{user['accountNo']}` |
                """
            )


def page_update():
    st.header("✏️ Update details")
    st.caption("Leave a field empty if you don't want to change it. "
               "Account number and balance can't be changed.")
    with st.form("update_form"):
        acc, pin = login_fields("upd")
        st.divider()
        new_name = st.text_input("New name")
        new_age = st.text_input("New age")
        new_email = st.text_input("New email")
        new_phone = st.text_input("New contact number")
        new_pin = st.text_input("New PIN (4 digits)", type="password", max_chars=4)
        submitted = st.form_submit_button("Update", use_container_width=True)

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
            return

        updated_age = user["age"]
        if new_age.strip():
            if not new_age.strip().isdigit():
                st.error("Age must be a number.")
                return
            updated_age = int(new_age)

        updated_pin = user["pin"]
        if new_pin.strip():
            if not valid_pin(new_pin.strip()):
                st.error("PIN must be exactly 4 digits (and cannot start with 0).")
                return
            updated_pin = int(new_pin)

        if updated_age < 18:
            st.error("Invalid age — must be 18 or above.")
            return

        user["name"] = new_name.strip() or user["name"]
        user["email"] = new_email.strip() or user["email"]
        user["Phone"] = new_phone.strip() or user["Phone"]
        user["age"] = updated_age
        user["pin"] = updated_pin
        save_data(data)
        st.success("Details updated successfully ✅")


def page_delete():
    st.header("🗑️ Delete account")
    with st.form("delete_form"):
        acc, pin = login_fields("del")
        confirm = st.checkbox("I understand this action cannot be undone.")
        submitted = st.form_submit_button("Delete my account", use_container_width=True)

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif not confirm:
            st.info("Account not deleted — please tick the confirmation box first.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User account deleted successfully.")


# ---------------------------------------------------------------- router
PAGES = {
    "🏠 Home": page_home,
    "➕ Create account": page_create,
    "💰 Deposit": page_deposit,
    "💸 Withdraw": page_withdraw,
    "📄 Show details": page_details,
    "✏️ Update details": page_update,
    "🗑️ Delete account": page_delete,
}

st.sidebar.title("🏦 Python Bank")
choice = st.sidebar.radio("Menu", list(PAGES.keys()), label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption("Demo project • Built with Streamlit")

PAGES[choice]()