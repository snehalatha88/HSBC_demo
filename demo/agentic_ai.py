from neo4j import GraphDatabase
from config.neo4j_config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from config.sms_config import send_sms

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def get_suspicious_transactions(tx):
    query = """
    MATCH (t:Transaction)-[:SENT]->(s:Account)
    WHERE t.risk_score > 0.7
    RETURN t.transaction_id AS txn_id, s.name AS sender, t.amount AS amount, t.location AS location
    """
    return list(tx.run(query))

def process_transactions():
    with driver.session() as session:
        # ⚡ Updated for Neo4j Driver 5+
        suspicious = session.execute_read(get_suspicious_transactions)
        for txn in suspicious:
            # Send SMS to customer
            msg = f"⚠️ Transaction Alert: INR {txn['amount']} from your account. Approve? Yes(1)/No(0)"
            send_sms(msg, customer_number="+91XXXXXXXXXX")  # Replace with actual number
            print(f"SMS sent for txn {txn['txn_id']}")

if __name__ == "__main__":
    import time
    while True:
        process_transactions()
        time.sleep(5)  # check every 5 seconds
