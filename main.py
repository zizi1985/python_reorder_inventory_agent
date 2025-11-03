import schedule
import time
from utils import read_inventory, write_inventory, needs_reorder, build_owner_email, send_email, OWNER_EMAIL
from datetime import datetime, timezone
import pandas as pd

CHECK_INTERVAL_MIN = 2  # minutes

def job():
    try:
        df = read_inventory()
    except Exception as e:
        print("Error reading inventory:", e)
        return
    alerts = []
    for _, row in df.iterrows():
        if needs_reorder(row):
            alerts.append(row.to_dict())
    if not alerts:
        print(f"{datetime.now()}: No items need reorder.")
        return
    for item in alerts:
        subject, body = build_owner_email(item)
        try:
            send_email(OWNER_EMAIL, subject, body)
            print(f"Sent owner email for {item.get('sku')}")
        except Exception as e:
            print("Failed to send owner email:", e)
            # update notes to indicate failure
            try:
                df.loc[df["sku"]==item.get("sku"), "notes"] = (df.loc[df["sku"]==item.get("sku"), "notes"].fillna("") + " | Owner email failed to send")
                write_inventory(df)
            except Exception:
                pass

if __name__ == "__main__":
    schedule.every(CHECK_INTERVAL_MIN).minutes.do(job)
    print("Starting scheduler (press Ctrl+C to stop)...")
    job()  # run immediately once
    while True:
        schedule.run_pending()
        time.sleep(1)
