# step07b_graphrag.py

"""
Step 7B: Basic GraphRAG using Neo4j + Ollama

Flow:

1. User asks a question
2. Code detects graph entities from the question
3. Neo4j retrieves graph facts around those entities
4. Retrieved graph facts are converted into context
5. Ollama generates answer using only graph context

This is GraphRAG at learning-project level.
"""


import os
from neo4j import GraphDatabase
from ollama import Client, ResponseError


# -----------------------------
# 1. Configuration
# -----------------------------

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USERNAME = "neo4j"
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_DATABASE = "neo4j"

OLLAMA_HOST = "http://localhost:11434"
LLM_MODEL = "llama3.2:latest"


if not NEO4J_PASSWORD:
    raise ValueError(
        "NEO4J_PASSWORD is not set. Run this first:\n"
        '$env:NEO4J_PASSWORD="your_password_here"'
    )


# -----------------------------
# 2. Create clients
# -----------------------------

neo4j_driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
)

ollama_client = Client(host=OLLAMA_HOST)


# -----------------------------
# 3. Test Neo4j connection
# -----------------------------

def test_neo4j_connection():
    neo4j_driver.verify_connectivity()
    print("Connected to Neo4j.")


# -----------------------------
# 4. Get all graph entities
# -----------------------------

def get_all_entities():
    query = """
    MATCH (n)
    WHERE n.name IS NOT NULL
    RETURN
        n.name AS name,
        labels(n)[0] AS label
    ORDER BY name
    """

    records, summary, keys = neo4j_driver.execute_query(
        query,
        database_=NEO4J_DATABASE
    )

    entities = []

    for record in records:
        entities.append({
            "name": record["name"],
            "label": record["label"]
        })

    return entities


# -----------------------------
# 5. Detect entities in question
# -----------------------------

def detect_entities(question, entities):
    """
    Simple entity detection.

    Example:
    Question: What is the relation between Ladakh and Tibet?
    Detected: Ladakh, Tibet

    This is not NLP.
    This is direct matching against Neo4j node names.
    """

    question_lower = question.lower()

    matched_entities = []

    for entity in entities:
        entity_name_lower = entity["name"].lower()

        if entity_name_lower in question_lower:
            matched_entities.append(entity)

    return matched_entities


# -----------------------------
# 6. Retrieve graph facts around entity
# -----------------------------

def retrieve_graph_context_for_entity(entity_name):
    """
    Retrieves all relationships within 2 hops of the entity.

    Example:
    Ladakh -> Tibet
    Ladakh -> India
    India -> China
    China -> Tibet
    """

    query = """
    MATCH (seed {name: $entity_name})
    MATCH path = (seed)-[*1..2]-(other)
    UNWIND relationships(path) AS rel
    WITH DISTINCT rel
    RETURN
        startNode(rel).name AS start_node,
        labels(startNode(rel))[0] AS start_label,
        type(rel) AS relationship,
        endNode(rel).name AS end_node,
        labels(endNode(rel))[0] AS end_label,
        rel.source AS source,
        rel.confidence AS confidence
    ORDER BY start_node, relationship, end_node
    LIMIT 50
    """

    records, summary, keys = neo4j_driver.execute_query(
        query,
        entity_name=entity_name,
        database_=NEO4J_DATABASE
    )

    facts = []

    for record in records:
        facts.append({
            "start_node": record["start_node"],
            "start_label": record["start_label"],
            "relationship": record["relationship"],
            "end_node": record["end_node"],
            "end_label": record["end_label"],
            "source": record["source"],
            "confidence": record["confidence"]
        })

    return facts


# -----------------------------
# 7. Retrieve graph context for question
# -----------------------------

def retrieve_graph_context(question):
    entities = get_all_entities()
    matched_entities = detect_entities(question, entities)

    if not matched_entities:
        return [], []

    all_facts = []
    seen = set()

    for entity in matched_entities:
        facts = retrieve_graph_context_for_entity(entity["name"])

        for fact in facts:
            fact_key = (
                fact["start_node"],
                fact["relationship"],
                fact["end_node"]
            )

            if fact_key not in seen:
                seen.add(fact_key)
                all_facts.append(fact)

    return matched_entities, all_facts


# -----------------------------
# 8. Format graph context
# -----------------------------

def format_graph_context(facts):
    if not facts:
        return "No graph facts found."

    context_lines = []

    for fact in facts:
        line = (
            f"{fact['start_node']} ({fact['start_label']}) "
            f"-[{fact['relationship']}; "
            f"source={fact['source']}; "
            f"confidence={fact['confidence']}]-> "
            f"{fact['end_node']} ({fact['end_label']})"
        )

        context_lines.append(line)

    return "\n".join(context_lines)


# -----------------------------
# 9. Generate answer with Ollama
# -----------------------------

def generate_graphrag_answer(question, graph_context):
    prompt = f"""
You are a GraphRAG assistant.

Use only the graph context given below.
Do not use outside knowledge.

Graph Context:
{graph_context}

Question:
{question}

Answering Rules:
1. Answer clearly.
2. Use only the graph facts.
3. If the answer is not present in the graph context, say:
   "The graph context does not contain this answer."
4. Mention the key graph relationships used.
"""

    try:
        response = ollama_client.generate(
            model=LLM_MODEL,
            prompt=prompt,
            stream=False
        )

        return response["response"]

    except ResponseError as error:
        print("\nOLLAMA MODEL ERROR")
        print(error)
        print(f"\nCheck model: ollama pull {LLM_MODEL}")
        raise

    except Exception as error:
        print("\nOLLAMA CONNECTION ERROR")
        print(error)
        print("\nCheck that Ollama is running.")
        raise


# -----------------------------
# 10. Main program
# -----------------------------

def main():
    print("\nSTEP 7B: BASIC GRAPHRAG\n")

    test_neo4j_connection()

    print("\nAsk questions about the graph.")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Question: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Stopped.")
            break

        if not question:
            print("Enter a question.")
            continue

        matched_entities, facts = retrieve_graph_context(question)

        print("\nDETECTED ENTITIES\n")

        if matched_entities:
            for entity in matched_entities:
                print(f"{entity['name']} ({entity['label']})")
        else:
            print("No matching graph entity found.")
            print("Use entity names present in the graph, such as India, China, Tibet, Ladakh.")
            continue

        graph_context = format_graph_context(facts)

        print("\nRETRIEVED GRAPH CONTEXT\n")
        print(graph_context)

        answer = generate_graphrag_answer(
            question=question,
            graph_context=graph_context
        )

        print("\nGRAPHRAG ANSWER\n")
        print(answer)
        print("\n" + "=" * 80 + "\n")

    neo4j_driver.close()


if __name__ == "__main__":
    main()