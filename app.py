from flask import Flask, request, jsonify, redirect
from utils import read_inventory, write_inventory, send_supplier_po, OWNER_EMAIL
from datetime import datetime, timezone
import pandas as pd

app = Flask(__name__)

@app.route("/confirm")
def confirm():
    sku = request.args.get("sku")
    if not sku:
        return "Missing sku", 400
    df = read_inventory()
    idx = df.index[df["sku"] == sku].tolist()
    if not idx:
        return f"SKU {sku} not found", 404
    i = idx[0]
    row = df.loc[i].to_dict()
    # send PO to supplier (may raise)
    try:
        send_supplier_po(row, owner_email=OWNER_EMAIL)
    except Exception as e:
        return f"Error sending supplier email: {e}", 500
    # update last_checked and notes
    df.at[i, "last_checked"] = datetime.now(timezone.utc).isoformat()
    notes = df.at[i, "notes"] if "notes" in df.columns else ""
    new_note = (notes + " | Confirmed by owner via email") if notes else "Confirmed by owner via email"
    df.at[i, "notes"] = new_note
    write_inventory(df)
    return f"Order confirmed for {sku}. Supplier notified."

@app.route("/reject")
def reject():
    sku = request.args.get("sku")
    if not sku:
        return "Missing sku", 400
    df = read_inventory()
    idx = df.index[df["sku"] == sku].tolist()
    if not idx:
        return f"SKU {sku} not found", 404
    i = idx[0]
    df.at[i, "last_checked"] = datetime.now(timezone.utc).isoformat()
    notes = df.at[i, "notes"] if "notes" in df.columns else ""
    new_note = (notes + " | Rejected by owner via email") if notes else "Rejected by owner via email"
    df.at[i, "notes"] = new_note
    write_inventory(df)
    return f"Order rejected for {sku}."
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
