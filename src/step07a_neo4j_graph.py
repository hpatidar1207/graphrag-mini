# step07a_neo4j_graph.py

"""
Step 7A: Neo4j Graph Foundation

Goal:
1. Connect Python to local Neo4j
2. Clear old learning graph data
3. Create nodes
4. Create relationships
5. Query graph facts

This is the foundation for GraphRAG.
GraphRAG = graph retrieval + LLM generation.
"""


import os
from neo4j import GraphDatabase


# -----------------------------
# 1. Neo4j connection settings
# -----------------------------

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USERNAME = "neo4j"
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_DATABASE = "neo4j"


if not NEO4J_PASSWORD:
    raise ValueError(
        "NEO4J_PASSWORD is not set. "
        "Run this in PowerShell first: "
        '$env:NEO4J_PASSWORD="your_password_here"'
    )


# -----------------------------
# 2. Create Neo4j driver
# -----------------------------

driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
)


# -----------------------------
# 3. Test connection
# -----------------------------

def test_connection():
    driver.verify_connectivity()
    print("Connected to Neo4j successfully.")


# -----------------------------
# 4. Clear previous learning graph
# -----------------------------

def clear_graph():
    query = """
    MATCH (n)
    DETACH DELETE n
    """

    driver.execute_query(
        query,
        database_=NEO4J_DATABASE
    )

    print("Old graph data cleared.")


# -----------------------------
# 5. Create uniqueness constraints
# -----------------------------
# Constraint avoids duplicate nodes with same id.

def create_constraints():
    queries = [
        """
        CREATE CONSTRAINT country_id_unique IF NOT EXISTS
        FOR (n:Country)
        REQUIRE n.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT capital_id_unique IF NOT EXISTS
        FOR (n:Capital)
        REQUIRE n.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT region_id_unique IF NOT EXISTS
        FOR (n:Region)
        REQUIRE n.id IS UNIQUE
        """
    ]

    for query in queries:
        driver.execute_query(
            query,
            database_=NEO4J_DATABASE
        )

    print("Constraints created.")


# -----------------------------
# 6. Create nodes
# -----------------------------

def create_nodes():
    countries = [
        {
            "id": "india",
            "name": "India",
            "region": "South Asia"
        },
        {
            "id": "china",
            "name": "China",
            "region": "East Asia"
        },
        {
            "id": "pakistan",
            "name": "Pakistan",
            "region": "South Asia"
        }
    ]

    capitals = [
        {
            "id": "new_delhi",
            "name": "New Delhi"
        },
        {
            "id": "beijing",
            "name": "Beijing"
        },
        {
            "id": "islamabad",
            "name": "Islamabad"
        }
    ]

    regions = [
        {
            "id": "tibet",
            "name": "Tibet",
            "controlled_by": "China"
        },
        {
            "id": "ladakh",
            "name": "Ladakh",
            "part_of": "India"
        }
    ]

    country_query = """
    UNWIND $countries AS country
    MERGE (c:Country {id: country.id})
    SET c.name = country.name,
        c.region = country.region
    """

    capital_query = """
    UNWIND $capitals AS capital
    MERGE (c:Capital {id: capital.id})
    SET c.name = capital.name
    """

    region_query = """
    UNWIND $regions AS region
    MERGE (r:Region {id: region.id})
    SET r.name = region.name,
        r.controlled_by = region.controlled_by,
        r.part_of = region.part_of
    """

    driver.execute_query(
        country_query,
        countries=countries,
        database_=NEO4J_DATABASE
    )

    driver.execute_query(
        capital_query,
        capitals=capitals,
        database_=NEO4J_DATABASE
    )

    driver.execute_query(
        region_query,
        regions=regions,
        database_=NEO4J_DATABASE
    )

    print("Nodes created.")


# -----------------------------
# 7. Create relationships
# -----------------------------

def create_relationships():
    query = """
    MATCH (india:Country {id: "india"})
    MATCH (china:Country {id: "china"})
    MATCH (pakistan:Country {id: "pakistan"})

    MATCH (newDelhi:Capital {id: "new_delhi"})
    MATCH (beijing:Capital {id: "beijing"})
    MATCH (islamabad:Capital {id: "islamabad"})

    MATCH (tibet:Region {id: "tibet"})
    MATCH (ladakh:Region {id: "ladakh"})

    MERGE (india)-[:BORDERS {source: "manual_entry", confidence: "high"}]->(china)
    MERGE (india)-[:BORDERS {source: "manual_entry", confidence: "high"}]->(pakistan)

    MERGE (india)-[:HAS_CAPITAL {source: "manual_entry", confidence: "high"}]->(newDelhi)
    MERGE (china)-[:HAS_CAPITAL {source: "manual_entry", confidence: "high"}]->(beijing)
    MERGE (pakistan)-[:HAS_CAPITAL {source: "manual_entry", confidence: "high"}]->(islamabad)

    MERGE (china)-[:HAS_REGION {source: "manual_entry", confidence: "high"}]->(tibet)
    MERGE (ladakh)-[:FACES {source: "manual_entry", confidence: "medium"}]->(tibet)
    MERGE (ladakh)-[:PART_OF {source: "manual_entry", confidence: "high"}]->(india)
    """

    driver.execute_query(
        query,
        database_=NEO4J_DATABASE
    )

    print("Relationships created.")
    
# -----------------------------
# 8. Print all graph facts
# -----------------------------

def print_all_graph_facts():
    query = """
    MATCH (a)-[r]->(b)
    RETURN
        a.name AS start_node,
        labels(a)[0] AS start_label,
        type(r) AS relationship,
        b.name AS end_node,
        labels(b)[0] AS end_label,
        r.source AS source,
        r.confidence AS confidence
    ORDER BY start_node, relationship, end_node
    """

    records, summary, keys = driver.execute_query(
        query,
        database_=NEO4J_DATABASE
    )

    print("\nALL GRAPH FACTS\n")

    for record in records:
        print(
            f"{record['start_node']} "
            f"({record['start_label']}) "
            f"-[{record['relationship']} "
            f"source={record['source']}, "
            f"confidence={record['confidence']}]-> "
            f"{record['end_node']} "
            f"({record['end_label']})"
        )


# -----------------------------
# 9. Query facts about one entity
# -----------------------------

def query_entity_facts(entity_name):
    query = """
    MATCH (a)-[r]->(b)
    WHERE toLower(a.name) = toLower($entity_name)
    RETURN
        a.name AS start_node,
        type(r) AS relationship,
        b.name AS end_node
    ORDER BY relationship, end_node
    """

    records, summary, keys = driver.execute_query(
        query,
        entity_name=entity_name,
        database_=NEO4J_DATABASE
    )

    print(f"\nFACTS ABOUT {entity_name.upper()}\n")

    if not records:
        print("No facts found.")
        return

    for record in records:
        print(
            f"{record['start_node']} "
            f"-[{record['relationship']}]-> "
            f"{record['end_node']}"
        )


# -----------------------------
# 10. Query two-hop graph context
# -----------------------------
# This is important for GraphRAG.
# It retrieves direct and nearby graph facts.

def query_two_hop_context(entity_name):
    query = """
    MATCH path = (a)-[*1..2]-(b)
    WHERE toLower(a.name) = toLower($entity_name)
    RETURN path
    LIMIT 20
    """

    records, summary, keys = driver.execute_query(
        query,
        entity_name=entity_name,
        database_=NEO4J_DATABASE
    )

    print(f"\nTWO-HOP GRAPH CONTEXT FOR {entity_name.upper()}\n")

    if not records:
        print("No graph context found.")
        return

    for index, record in enumerate(records, start=1):
        path = record["path"]

        nodes = path.nodes
        relationships = path.relationships

        print(f"Path {index}:")

        for i, rel in enumerate(relationships):
            start_node = nodes[i]
            end_node = nodes[i + 1]

            start_name = start_node.get("name")
            end_name = end_node.get("name")
            rel_type = rel.type

            print(f"  {start_name} -[{rel_type}]- {end_name}")

        print("-" * 50)


# -----------------------------
# 11. Main program
# -----------------------------

def main():
    print("\nSTEP 7A: NEO4J GRAPH FOUNDATION\n")

    test_connection()
    clear_graph()
    create_constraints()
    create_nodes()
    create_relationships()

    print_all_graph_facts()

    query_entity_facts("India")

    query_two_hop_context("Ladakh")

    driver.close()


if __name__ == "__main__":
    main()