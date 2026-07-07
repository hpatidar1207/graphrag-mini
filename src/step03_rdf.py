# step03_rdf.py

"""
Step 3: RDF Graph

RDF stores facts as triples:

Subject -> Predicate -> Object

Example:
ex:India ex:borders ex:China .

In RDF, subjects and predicates are usually URI references.
Objects can be URI references or literals.
"""


from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF


# -----------------------------
# 1. Create RDF graph
# -----------------------------

graph = Graph()


# -----------------------------
# 2. Create namespace
# -----------------------------
# Namespace means a base URI.
# We use it to create clean RDF identifiers.

EX = Namespace("http://example.org/geopolitics/")


# -----------------------------
# 3. Bind prefix
# -----------------------------
# This allows output like ex:India instead of full URI.

graph.bind("ex", EX)


# -----------------------------
# 4. Add entity type triples
# -----------------------------
# These triples define what type each entity is.

graph.add((EX.India, RDF.type, EX.Country))
graph.add((EX.China, RDF.type, EX.Country))
graph.add((EX.Pakistan, RDF.type, EX.Country))

graph.add((EX.NewDelhi, RDF.type, EX.Capital))
graph.add((EX.Beijing, RDF.type, EX.Capital))
graph.add((EX.Islamabad, RDF.type, EX.Capital))

graph.add((EX.Tibet, RDF.type, EX.Region))
graph.add((EX.Ladakh, RDF.type, EX.Region))


# -----------------------------
# 5. Add name properties
# -----------------------------
# Literals are plain values like text, number, date.

graph.add((EX.India, EX.name, Literal("India")))
graph.add((EX.China, EX.name, Literal("China")))
graph.add((EX.Pakistan, EX.name, Literal("Pakistan")))

graph.add((EX.NewDelhi, EX.name, Literal("New Delhi")))
graph.add((EX.Beijing, EX.name, Literal("Beijing")))
graph.add((EX.Islamabad, EX.name, Literal("Islamabad")))

graph.add((EX.Tibet, EX.name, Literal("Tibet")))
graph.add((EX.Ladakh, EX.name, Literal("Ladakh")))


# -----------------------------
# 6. Add relationship triples
# -----------------------------

graph.add((EX.India, EX.borders, EX.China))
graph.add((EX.India, EX.borders, EX.Pakistan))

graph.add((EX.India, EX.hasCapital, EX.NewDelhi))
graph.add((EX.China, EX.hasCapital, EX.Beijing))
graph.add((EX.Pakistan, EX.hasCapital, EX.Islamabad))

graph.add((EX.China, EX.hasRegion, EX.Tibet))
graph.add((EX.Ladakh, EX.faces, EX.Tibet))
graph.add((EX.Ladakh, EX.partOf, EX.India))


# -----------------------------
# 7. Print all RDF triples
# -----------------------------

def print_all_triples(rdf_graph):
    print("\nALL RDF TRIPLES\n")

    for subject, predicate, obj in rdf_graph:
        print(f"{subject}  {predicate}  {obj}")


# -----------------------------
# 8. Find facts about one entity
# -----------------------------

def find_facts_about_entity(rdf_graph, entity_uri):
    print(f"\nFACTS ABOUT {entity_uri}\n")

    for subject, predicate, obj in rdf_graph.triples((entity_uri, None, None)):
        print(f"{subject}  {predicate}  {obj}")


# -----------------------------
# 9. Export RDF as Turtle file
# -----------------------------

def save_graph_as_turtle(rdf_graph):
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "step03_graph.ttl"

    rdf_graph.serialize(destination=str(output_file), format="turtle")

    print(f"\nRDF graph saved to: {output_file}")


# -----------------------------
# 10. Main program
# -----------------------------

if __name__ == "__main__":
    print_all_triples(graph)

    find_facts_about_entity(graph, EX.India)

    save_graph_as_turtle(graph)