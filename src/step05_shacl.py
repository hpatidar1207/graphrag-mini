# step05_shacl.py

"""
Step 5: SHACL Validation

SHACL validates RDF data.

Data graph  = actual RDF facts
Shapes graph = validation rules

We will create:
1. Valid RDF data
2. Some wrong RDF data
3. SHACL rules
4. Validation report
"""


from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD
from pyshacl import validate


# -----------------------------
# 1. Namespaces
# -----------------------------

EX = Namespace("http://example.org/geopolitics/")
SH = Namespace("http://www.w3.org/ns/shacl#")


# -----------------------------
# 2. Create data graph
# -----------------------------

data_graph = Graph()

data_graph.bind("ex", EX)
data_graph.bind("rdf", RDF)
data_graph.bind("rdfs", RDFS)
data_graph.bind("owl", OWL)
data_graph.bind("xsd", XSD)


# -----------------------------
# 3. Define ontology classes
# -----------------------------

for class_uri in [EX.Country, EX.Capital, EX.Region]:
    data_graph.add((class_uri, RDF.type, OWL.Class))


# -----------------------------
# 4. Define individuals
# -----------------------------

data_graph.add((EX.India, RDF.type, EX.Country))
data_graph.add((EX.China, RDF.type, EX.Country))
data_graph.add((EX.Pakistan, RDF.type, EX.Country))

data_graph.add((EX.NewDelhi, RDF.type, EX.Capital))
data_graph.add((EX.Beijing, RDF.type, EX.Capital))
data_graph.add((EX.Islamabad, RDF.type, EX.Capital))

data_graph.add((EX.Tibet, RDF.type, EX.Region))
data_graph.add((EX.Ladakh, RDF.type, EX.Region))


# -----------------------------
# 5. Add valid facts
# -----------------------------

data_graph.add((EX.India, EX.name, Literal("India")))
data_graph.add((EX.China, EX.name, Literal("China")))
data_graph.add((EX.Pakistan, EX.name, Literal("Pakistan")))

data_graph.add((EX.NewDelhi, EX.name, Literal("New Delhi")))
data_graph.add((EX.Beijing, EX.name, Literal("Beijing")))
data_graph.add((EX.Islamabad, EX.name, Literal("Islamabad")))

data_graph.add((EX.Tibet, EX.name, Literal("Tibet")))
data_graph.add((EX.Ladakh, EX.name, Literal("Ladakh")))

data_graph.add((EX.India, EX.borders, EX.China))
data_graph.add((EX.India, EX.borders, EX.Pakistan))

data_graph.add((EX.India, EX.hasCapital, EX.NewDelhi))
data_graph.add((EX.China, EX.hasCapital, EX.Beijing))
data_graph.add((EX.Pakistan, EX.hasCapital, EX.Islamabad))

data_graph.add((EX.China, EX.hasRegion, EX.Tibet))
data_graph.add((EX.Ladakh, EX.faces, EX.Tibet))
data_graph.add((EX.Ladakh, EX.partOf, EX.India))


# -----------------------------
# 6. Add deliberately wrong facts
# -----------------------------
# Wrong 1:
# Ladakh is a Region.
# But here we wrongly say Ladakh has a capital.

data_graph.add((EX.Ladakh, EX.hasCapital, EX.NewDelhi))


# Wrong 2:
# India already has New Delhi as capital.
# Here we wrongly add Tibet as another capital.
# Tibet is a Region, not a Capital.

data_graph.add((EX.India, EX.hasCapital, EX.Tibet))


# Wrong 3:
# name should be a string.
# Here we wrongly use Beijing as an entity.

data_graph.add((EX.China, EX.name, EX.Beijing))


# -----------------------------
# 7. Create SHACL shapes graph
# -----------------------------

shapes_graph = Graph()

shapes_graph.bind("ex", EX)
shapes_graph.bind("sh", SH)
shapes_graph.bind("xsd", XSD)


# -----------------------------
# 8. Country shape
# -----------------------------

shapes_graph.add((EX.CountryShape, RDF.type, SH.NodeShape))
shapes_graph.add((EX.CountryShape, SH.targetClass, EX.Country))

# Country must have exactly one capital.
shapes_graph.add((EX.CountryShape, SH.property, EX.CountryCapitalShape))
shapes_graph.add((EX.CountryCapitalShape, SH.path, EX.hasCapital))
shapes_graph.add((EX.CountryCapitalShape, SH.minCount, Literal(1)))
shapes_graph.add((EX.CountryCapitalShape, SH.maxCount, Literal(1)))
shapes_graph.add((EX.CountryCapitalShape, SH.class_, EX.Capital))

# Country name must be a string.
shapes_graph.add((EX.CountryShape, SH.property, EX.CountryNameShape))
shapes_graph.add((EX.CountryNameShape, SH.path, EX.name))
shapes_graph.add((EX.CountryNameShape, SH.minCount, Literal(1)))
shapes_graph.add((EX.CountryNameShape, SH.datatype, XSD.string))

# Country borders must point to another Country.
shapes_graph.add((EX.CountryShape, SH.property, EX.CountryBorderShape))
shapes_graph.add((EX.CountryBorderShape, SH.path, EX.borders))
shapes_graph.add((EX.CountryBorderShape, SH.class_, EX.Country))


# -----------------------------
# 9. Region shape
# -----------------------------

shapes_graph.add((EX.RegionShape, RDF.type, SH.NodeShape))
shapes_graph.add((EX.RegionShape, SH.targetClass, EX.Region))

# Region name must be a string.
shapes_graph.add((EX.RegionShape, SH.property, EX.RegionNameShape))
shapes_graph.add((EX.RegionNameShape, SH.path, EX.name))
shapes_graph.add((EX.RegionNameShape, SH.minCount, Literal(1)))
shapes_graph.add((EX.RegionNameShape, SH.datatype, XSD.string))

# Region faces must point to Region.
shapes_graph.add((EX.RegionShape, SH.property, EX.RegionFacesShape))
shapes_graph.add((EX.RegionFacesShape, SH.path, EX.faces))
shapes_graph.add((EX.RegionFacesShape, SH.class_, EX.Region))

# Region partOf must point to Country.
shapes_graph.add((EX.RegionShape, SH.property, EX.RegionPartOfShape))
shapes_graph.add((EX.RegionPartOfShape, SH.path, EX.partOf))
shapes_graph.add((EX.RegionPartOfShape, SH.class_, EX.Country))


# -----------------------------
# 10. hasCapital subject rule
# -----------------------------
# Any subject using hasCapital must be a Country.

shapes_graph.add((EX.HasCapitalSubjectShape, RDF.type, SH.NodeShape))
shapes_graph.add((EX.HasCapitalSubjectShape, SH.targetSubjectsOf, EX.hasCapital))
shapes_graph.add((EX.HasCapitalSubjectShape, SH.class_, EX.Country))


# -----------------------------
# 11. Validate graph
# -----------------------------

def run_validation():
    conforms, results_graph, results_text = validate(
        data_graph=data_graph,
        shacl_graph=shapes_graph,
        inference="rdfs",
        abort_on_first=False,
        allow_infos=True,
        allow_warnings=True
    )

    print("\nSHACL VALIDATION RESULT\n")
    print(f"Conforms: {conforms}")

    print("\nVALIDATION REPORT\n")
    print(results_text)

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    data_file = output_dir / "step05_data_graph.ttl"
    shapes_file = output_dir / "step05_shapes_graph.ttl"
    report_file = output_dir / "step05_validation_report.ttl"

    data_graph.serialize(destination=str(data_file), format="turtle")
    shapes_graph.serialize(destination=str(shapes_file), format="turtle")
    results_graph.serialize(destination=str(report_file), format="turtle")

    print(f"\nData graph saved to: {data_file}")
    print(f"Shapes graph saved to: {shapes_file}")
    print(f"Validation report saved to: {report_file}")


# -----------------------------
# 12. Main program
# -----------------------------

if __name__ == "__main__":
    run_validation()