# step04_ontology.py

"""
Step 4: Ontology

An ontology defines the structure of knowledge.

It defines:

1. Classes
2. Object properties
3. Datatype properties
4. Domain
5. Range
6. Individuals

We use RDFLib to create a small ontology.
"""


from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD


# -----------------------------
# 1. Create graph
# -----------------------------

graph = Graph()


# -----------------------------
# 2. Create namespace
# -----------------------------

EX = Namespace("http://example.org/geopolitics/")

graph.bind("ex", EX)
graph.bind("rdf", RDF)
graph.bind("rdfs", RDFS)
graph.bind("owl", OWL)
graph.bind("xsd", XSD)


# -----------------------------
# 3. Define classes
# -----------------------------

classes = [
    EX.Country,
    EX.Capital,
    EX.Region
]

for class_uri in classes:
    graph.add((class_uri, RDF.type, OWL.Class))


# -----------------------------
# 4. Define object properties
# -----------------------------

object_properties = [
    {
        "property": EX.borders,
        "domain": EX.Country,
        "range": EX.Country
    },
    {
        "property": EX.hasCapital,
        "domain": EX.Country,
        "range": EX.Capital
    },
    {
        "property": EX.hasRegion,
        "domain": EX.Country,
        "range": EX.Region
    },
    {
        "property": EX.faces,
        "domain": EX.Region,
        "range": EX.Region
    },
    {
        "property": EX.partOf,
        "domain": EX.Region,
        "range": EX.Country
    }
]

for item in object_properties:
    graph.add((item["property"], RDF.type, OWL.ObjectProperty))
    graph.add((item["property"], RDFS.domain, item["domain"]))
    graph.add((item["property"], RDFS.range, item["range"]))


# -----------------------------
# 5. Define datatype properties
# -----------------------------

datatype_properties = [
    {
        "property": EX.name,
        "domain": OWL.Thing,
        "range": XSD.string
    }
]

for item in datatype_properties:
    graph.add((item["property"], RDF.type, OWL.DatatypeProperty))
    graph.add((item["property"], RDFS.domain, item["domain"]))
    graph.add((item["property"], RDFS.range, item["range"]))


# -----------------------------
# 6. Add individuals
# -----------------------------

graph.add((EX.India, RDF.type, EX.Country))
graph.add((EX.China, RDF.type, EX.Country))
graph.add((EX.Pakistan, RDF.type, EX.Country))

graph.add((EX.NewDelhi, RDF.type, EX.Capital))
graph.add((EX.Beijing, RDF.type, EX.Capital))
graph.add((EX.Islamabad, RDF.type, EX.Capital))

graph.add((EX.Tibet, RDF.type, EX.Region))
graph.add((EX.Ladakh, RDF.type, EX.Region))


# -----------------------------
# 7. Add names
# -----------------------------

graph.add((EX.India, EX.name, Literal("India")))
graph.add((EX.China, EX.name, Literal("China")))
graph.add((EX.Pakistan, EX.name, Literal("Pakistan")))

graph.add((EX.NewDelhi, EX.name, Literal("New Delhi")))
graph.add((EX.Beijing, EX.name, Literal("Beijing")))
graph.add((EX.Islamabad, EX.name, Literal("Islamabad")))

graph.add((EX.Tibet, EX.name, Literal("Tibet")))
graph.add((EX.Ladakh, EX.name, Literal("Ladakh")))


# -----------------------------
# 8. Add valid facts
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
# 9. Print ontology classes
# -----------------------------

def print_classes(rdf_graph):
    print("\nONTOLOGY CLASSES\n")

    for subject, predicate, obj in rdf_graph.triples((None, RDF.type, OWL.Class)):
        print(subject)


# -----------------------------
# 10. Print object properties
# -----------------------------

def print_object_properties(rdf_graph):
    print("\nOBJECT PROPERTIES\n")

    for prop, predicate, obj in rdf_graph.triples((None, RDF.type, OWL.ObjectProperty)):
        domain = rdf_graph.value(prop, RDFS.domain)
        range_value = rdf_graph.value(prop, RDFS.range)

        print(f"Property: {prop}")
        print(f"Domain:   {domain}")
        print(f"Range:    {range_value}")
        print("-" * 50)


# -----------------------------
# 11. Print datatype properties
# -----------------------------

def print_datatype_properties(rdf_graph):
    print("\nDATATYPE PROPERTIES\n")

    for prop, predicate, obj in rdf_graph.triples((None, RDF.type, OWL.DatatypeProperty)):
        domain = rdf_graph.value(prop, RDFS.domain)
        range_value = rdf_graph.value(prop, RDFS.range)

        print(f"Property: {prop}")
        print(f"Domain:   {domain}")
        print(f"Range:    {range_value}")
        print("-" * 50)


# -----------------------------
# 12. Save ontology graph
# -----------------------------

def save_graph(rdf_graph):
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "step04_ontology.ttl"

    rdf_graph.serialize(destination=str(output_file), format="turtle")

    print(f"\nOntology saved to: {output_file}")


# -----------------------------
# 13. Main program
# -----------------------------

if __name__ == "__main__":
    print_classes(graph)
    print_object_properties(graph)
    print_datatype_properties(graph)
    save_graph(graph)