import pandas as pd
import uuid
import random
from datetime import datetime
import time
import os

# -----------------------------------------
# CONFIGURATION
# -----------------------------------------
TPS_MIN = 50
TPS_MAX = 100
FRAUD_PER_200_MIN = 2
FRAUD_PER_200_MAX = 5
FILE_PATH = "transactions.csv"

# -----------------------------------------
# STATIC CUSTOMER NETWORK (Stable Accounts)
# -----------------------------------------
customers = {
    "Teju": "ACC1001",
    "Sneha": "ACC1002",
    "Aswini": "ACC1003",
    "Meghana": "ACC1004",
    "Karthik": "ACC1005",
    "Roop": "ACC1006",
    "Sakeeb": "ACC1007",
    "Vaishu": "ACC1008",
    "Abinaya": "ACC1009",
    "Riya": "ACC1010",
    "Prakash": "ACC1011",
    "Pranay": "ACC1012"
}

customer_names = list(customers.keys())

# -----------------------------------------
# TRANSACTION GENERATOR
# -----------------------------------------
def generate_transaction(is_fraud=False):

    sender = random.choice(customer_names)
    receiver = random.choice([c for c in customer_names if c != sender])

    if is_fraud:
        risk_score = round(random.uniform(0.8, 1.0), 2)
        amount = round(random.uniform(5000, 20000), 2)
    else:
        risk_score = round(random.uniform(0.1, 0.6), 2)
        amount = round(random.uniform(10, 5000), 2)

    return {
        "transaction_id": str(uuid.uuid4()),
        "sender_name": sender,
        "sender_account_id": customers[sender],
        "receiver_name": receiver,
        "receiver_account_id": customers[receiver],
        "amount": amount,
        "currency": "₹",
        "location": random.choice(["NY", "LA", "TX", "FL", "CA"]),
        "risk_score": risk_score,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# -----------------------------------------
# MAIN LIVE STREAM ENGINE (FIXED FRAUD LOGIC)
# -----------------------------------------
def start_live_stream():

    total_tx_counter = 0
    next_fraud_trigger = 200  # first fraud injection at 200

    while True:

        transactions_this_second = random.randint(TPS_MIN, TPS_MAX)
        batch = []
        fraud_count = 0

        # Trigger fraud when crossing 200 block
        if total_tx_counter >= next_fraud_trigger:
            fraud_count = random.randint(FRAUD_PER_200_MIN, FRAUD_PER_200_MAX)
            next_fraud_trigger += 200  # move to next 200 block

        for _ in range(transactions_this_second):

            if fraud_count > 0:
                batch.append(generate_transaction(is_fraud=True))
                fraud_count -= 1
            else:
                batch.append(generate_transaction(is_fraud=False))

            total_tx_counter += 1

        df = pd.DataFrame(batch)

        if not os.path.exists(FILE_PATH):
            df.to_csv(FILE_PATH, index=False)
        else:
            df.to_csv(FILE_PATH, mode='a', header=False, index=False)

        print(f"⚡ Generated {transactions_this_second} tx | Total: {total_tx_counter}")

        time.sleep(1)

# -----------------------------------------
# START SYSTEM
# -----------------------------------------
if __name__ == "__main__":
    start_live_stream()
