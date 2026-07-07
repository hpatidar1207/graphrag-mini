# step01_knowledge_graph.py

"""
Step 1: Basic Knowledge Graph

A knowledge graph stores facts as triples:

Subject -> Predicate -> Object

Example:
India -> borders -> China
"""


# -----------------------------
# 1. Define triples
# -----------------------------

knowledge_graph = [
    ("India", "borders", "China"),
    ("India", "borders", "Pakistan"),
    ("India", "has_capital", "New Delhi"),
    ("China", "has_capital", "Beijing"),
    ("Pakistan", "has_capital", "Islamabad"),
    ("China", "has_region", "Tibet"),
    ("Tibet", "opposite_to", "India"),
    ("Ladakh", "part_of", "India"),
    ("Ladakh", "faces", "Tibet"),
]


# -----------------------------
# 2. Print all facts
# -----------------------------

def print_all_facts(graph):
    print("\nALL FACTS IN THE KNOWLEDGE GRAPH\n")

    for subject, predicate, obj in graph:
        print(f"{subject} --{predicate}--> {obj}")


# -----------------------------
# 3. Search facts by subject
# -----------------------------

def find_by_subject(graph, subject_name):
    results = []

    for subject, predicate, obj in graph:
        if subject.lower() == subject_name.lower():
            results.append((subject, predicate, obj))

    return results


# -----------------------------
# 4. Search facts by object
# -----------------------------

def find_by_object(graph, object_name):
    results = []

    for subject, predicate, obj in graph:
        if obj.lower() == object_name.lower():
            results.append((subject, predicate, obj))

    return results


# -----------------------------
# 5. Search relationship between two entities
# -----------------------------

def find_relationship(graph, entity_1, entity_2):
    results = []

    for subject, predicate, obj in graph:
        if subject.lower() == entity_1.lower() and obj.lower() == entity_2.lower():
            results.append((subject, predicate, obj))

    return results


# -----------------------------
# 6. Main program
# -----------------------------

if __name__ == "__main__":
    print_all_facts(knowledge_graph)

    print("\nFACTS ABOUT INDIA\n")
    india_facts = find_by_subject(knowledge_graph, "India")

    for subject, predicate, obj in india_facts:
        print(f"{subject} --{predicate}--> {obj}")

    print("\nFACTS POINTING TO INDIA\n")
    pointing_to_india = find_by_object(knowledge_graph, "India")

    for subject, predicate, obj in pointing_to_india:
        print(f"{subject} --{predicate}--> {obj}")

    print("\nRELATIONSHIP BETWEEN LADAKH AND TIBET\n")
    relationship = find_relationship(knowledge_graph, "Ladakh", "Tibet")

    for subject, predicate, obj in relationship:
        print(f"{subject} --{predicate}--> {obj}")
        
        





