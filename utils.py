import os
import pandas as pd
from datetime import datetime, timedelta, timezone
import smtplib
from email.message import EmailMessage
from typing import Optional
import openai
from dotenv import load_dotenv

load_dotenv()

# Configs read from env
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")

OWNER_EMAIL = os.getenv("OWNER_EMAIL")
FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://localhost:5000")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

#CSV_PATH = "/data/inventory_sample.csv"  # fixed path as requested
CSV_PATH = os.path.join(os.path.dirname(__file__), "inventory_sample.csv")

def read_inventory():
    df = pd.read_csv(CSV_PATH, parse_dates=["last_checked"], keep_default_na=False)
    # Ensure last_checked parsed; if empty, set epoch
    if "last_checked" not in df.columns:
        df["last_checked"] = pd.NaT
    return df

def write_inventory(df: pd.DataFrame):
    df.to_csv(CSV_PATH, index=False)

def needs_reorder(row):
    try:
        on_hand = float(row["on_hand_qty"])
        threshold = float(row["reorder_threshold"])
    except Exception:
        return False
    if on_hand < threshold:
        # check last_checked > 24 hours
        last = row.get("last_checked")
        if pd.isna(last):
            return True
        if isinstance(last, str):
            last = pd.to_datetime(last)
        delta = datetime.now(timezone.utc) - last.to_pydatetime().replace(tzinfo=timezone.utc)
        return delta > timedelta(hours=24)
    return False

def send_email(to_email: str, subject: str, body: str, cc: Optional[str]=None):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    if cc:
        msg["Cc"] = cc
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(SMTP_USER, SMTP_PASS)
        smtp.send_message(msg)
    return True

def build_owner_email(item: dict):
    sku = item["sku"]
    desc = item.get("description","")
    on_hand = item["on_hand_qty"]
    threshold = item["reorder_threshold"]
    reorder_qty = item.get("reorder_qty", "")
    supplier = item.get("supplier_name","")
    supplier_email = item.get("supplier_email","")
    # confirmation links
    confirm_url = f"{FLASK_BASE_URL}/confirm?sku={sku}"
    reject_url = f"{FLASK_BASE_URL}/reject?sku={sku}"
    body = f"""Item requires reorder:

    SKU: {sku}
    Description: {desc}
    On hand: {on_hand}
    Threshold: {threshold}
    Recommended reorder qty: {reorder_qty}
    Supplier: {supplier} <{supplier_email}>

    Please choose:
    Confirm: {confirm_url}
    Reject: {reject_url}

    (These links will update the CSV and, if confirmed, send an email to the supplier.)
    """

    subject = f"[ACTION REQUIRED] Reorder approval for {sku}"
    return subject, body


def draft_po_with_llm(item: dict):
    # If OPENAI_API_KEY not set, fallback to simple template
    if not OPENAI_API_KEY:
        return simple_po_template(item)

    prompt = f"""Write a concise Purchase Order (PO) for this item to send to the supplier.
Include SKU, description, quantity to order, delivery address placeholder, and polite closing.
Item details:

{item}

Provide the PO in a plain-text email body.
"""

    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",  # example model; user may change it
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=400
        )
        po_text = resp["choices"][0]["message"]["content"].strip()
        return po_text
    except Exception as e:
        print("LLM error:", e)
        return simple_po_template(item)


def simple_po_template(item: dict):
    return f"""Purchase Order

SKU: {item.get('sku')}
Description: {item.get('description', '')}
Quantity: {item.get('reorder_qty', '')}
Supplier: {item.get('supplier_name', '')}

Delivery Address:
[Your delivery address here]

Please confirm receipt and expected delivery date.

Best regards,
Inventory Team
"""

def send_supplier_po(item: dict, owner_email=None):
    supplier_email = item.get("supplier_email")
    if not supplier_email:
        raise ValueError("No supplier email for item")

    po_body = draft_po_with_llm(item)
    subject = f"Purchase Order for SKU {item.get('sku')}"
    send_email(supplier_email, subject, po_body, cc=owner_email)
    return True
