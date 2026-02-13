from neo4j import GraphDatabase
import pandas as pd

# Neo4j connection
uri = "bolt://localhost:7687"  # Change if needed
user = "neo4j"
password = "neo4j123"

driver = GraphDatabase.driver(uri, auth=(user, password))

def push_transactions_to_neo4j(file_path="transactions.csv"):
    df = pd.read_csv(file_path)

    with driver.session() as session:
        for _, row in df.iterrows():
            # Skip incomplete rows
            if pd.isna(row['sender_name']) or pd.isna(row['receiver_name']):
                continue

            query = """
            MERGE (s:Customer {name: $sender_name, account_id: $sender_account_id})
            MERGE (r:Customer {name: $receiver_name, account_id: $receiver_account_id})
            CREATE (s)-[:TRANSFERRED {
                amount: $amount,
                currency: $currency,
                location: $location,
                risk_score: $risk_score,
                timestamp: $timestamp
            }]->(r)
            """
            session.run(query, {
                "sender_name": row["sender_name"],
                "sender_account_id": row["sender_account_id"],
                "receiver_name": row["receiver_name"],
                "receiver_account_id": row["receiver_account_id"],
                "amount": row["amount"],
                "currency": row["currency"],
                "location": row["location"],
                "risk_score": row["risk_score"],
                "timestamp": row["timestamp"]
            })
    print("✅ Transactions pushed to Neo4j!")

if __name__ == "__main__":
    push_transactions_to_neo4j()
