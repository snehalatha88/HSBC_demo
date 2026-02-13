from neo4j import GraphDatabase

uri = "bolt://localhost:7687"
user = "neo4j"
password = "YourActualPasswordHere"

try:
    driver = GraphDatabase.driver(uri, auth=(user, password))
    with driver.session() as session:
        result = session.run("RETURN 1 AS test")
        print("Neo4j connection successful! Result:", result.single()["test"])
except Exception as e:
    print("Neo4j connection failed:", e)
