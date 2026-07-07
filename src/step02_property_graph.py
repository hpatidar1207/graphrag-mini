# step02_property_graph.py

"""
Step 2: Property Graph

A property graph has:

1. Nodes
2. Node labels
3. Node properties
4. Relationships
5. Relationship types
6. Relationship properties

This is the graph model used by Neo4j.
"""


# -----------------------------
# 1. Define nodes
# -----------------------------

nodes = {
    "india": {
        "id": "india",
        "label": "Country",
        "properties": {
            "name": "India",
            "region": "South Asia"
        }
    },
    "china": {
        "id": "china",
        "label": "Country",
        "properties": {
            "name": "China",
            "region": "East Asia"
        }
    },
    "pakistan": {
        "id": "pakistan",
        "label": "Country",
        "properties": {
            "name": "Pakistan",
            "region": "South Asia"
        }
    },
    "new_delhi": {
        "id": "new_delhi",
        "label": "Capital",
        "properties": {
            "name": "New Delhi",
            "country": "India"
        }
    },
    "beijing": {
        "id": "beijing",
        "label": "Capital",
        "properties": {
            "name": "Beijing",
            "country": "China"
        }
    },
    "islamabad": {
        "id": "islamabad",
        "label": "Capital",
        "properties": {
            "name": "Islamabad",
            "country": "Pakistan"
        }
    },
    "tibet": {
        "id": "tibet",
        "label": "Region",
        "properties": {
            "name": "Tibet",
            "controlled_by": "China"
        }
    },
    "ladakh": {
        "id": "ladakh",
        "label": "Region",
        "properties": {
            "name": "Ladakh",
            "part_of": "India"
        }
    }
}


# -----------------------------
# 2. Define relationships
# -----------------------------

relationships = [
    {
        "start_node": "india",
        "type": "BORDERS",
        "end_node": "china",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "india",
        "type": "BORDERS",
        "end_node": "pakistan",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "india",
        "type": "HAS_CAPITAL",
        "end_node": "new_delhi",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "china",
        "type": "HAS_CAPITAL",
        "end_node": "beijing",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "pakistan",
        "type": "HAS_CAPITAL",
        "end_node": "islamabad",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "china",
        "type": "HAS_REGION",
        "end_node": "tibet",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    },
    {
        "start_node": "ladakh",
        "type": "FACES",
        "end_node": "tibet",
        "properties": {
            "source": "manual_entry",
            "confidence": "medium"
        }
    },
    {
        "start_node": "ladakh",
        "type": "PART_OF",
        "end_node": "india",
        "properties": {
            "source": "manual_entry",
            "confidence": "high"
        }
    }
]


# -----------------------------
# 3. Print all nodes
# -----------------------------

def print_all_nodes(nodes_dict):
    print("\nALL NODES\n")

    for node_id, node_data in nodes_dict.items():
        print(f"Node ID: {node_id}")
        print(f"Label: {node_data['label']}")
        print(f"Properties: {node_data['properties']}")
        print("-" * 40)


# -----------------------------
# 4. Print all relationships
# -----------------------------

def print_all_relationships(nodes_dict, relationship_list):
    print("\nALL RELATIONSHIPS\n")

    for rel in relationship_list:
        start_node = nodes_dict[rel["start_node"]]["properties"]["name"]
        end_node = nodes_dict[rel["end_node"]]["properties"]["name"]
        rel_type = rel["type"]
        rel_props = rel["properties"]

        print(f"{start_node} -[{rel_type} {rel_props}]-> {end_node}")


# -----------------------------
# 5. Find nodes by label
# -----------------------------

def find_nodes_by_label(nodes_dict, label_name):
    results = []

    for node_id, node_data in nodes_dict.items():
        if node_data["label"].lower() == label_name.lower():
            results.append(node_data)

    return results


# -----------------------------
# 6. Find relationships from a node
# -----------------------------

def find_relationships_from_node(nodes_dict, relationship_list, node_name):
    results = []

    for rel in relationship_list:
        start_node_data = nodes_dict[rel["start_node"]]
        start_node_name = start_node_data["properties"]["name"]

        if start_node_name.lower() == node_name.lower():
            results.append(rel)

    return results


# -----------------------------
# 7. Main program
# -----------------------------

if __name__ == "__main__":
    print_all_nodes(nodes)

    print_all_relationships(nodes, relationships)

    print("\nALL COUNTRY NODES\n")
    country_nodes = find_nodes_by_label(nodes, "Country")

    for node in country_nodes:
        print(node["properties"]["name"])

    print("\nRELATIONSHIPS FROM INDIA\n")
    india_relationships = find_relationships_from_node(
        nodes,
        relationships,
        "India"
    )

    for rel in india_relationships:
        start_name = nodes[rel["start_node"]]["properties"]["name"]
        end_name = nodes[rel["end_node"]]["properties"]["name"]

        print(f"{start_name} -[{rel['type']}]-> {end_name}")