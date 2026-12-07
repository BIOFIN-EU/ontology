# BIOFIN-EU Ontology
🇪🇺
*"This service was created in the context of BIOFIN-EU project (https://biofin-project.eu/). BIOFIN-EU has received funding from the EU’s Horizon Europe research and innovation programme under Grant Agreement no. 101135476."*

This repository contains the ontology developed for the BIOFIN-EU project to support biodiversity-informed financial decision-making.

## Ontology file

The Turtle (TTL) file is located at:
`./biofineu.ttl`

## Documentation and identifiers

The ontology is published with GitHub Pages:

- Documentation (HTML): https://biofin-eu.github.io/ontology/
- Turtle file: https://biofin-eu.github.io/ontology/biofineu.ttl

The terms of the ontology use the namespace `https://w3id.org/biofineu/`. Once registered at w3id.org, this address redirects to the pages above, so the identifiers stay the same if the ontology is moved.

`index.html` is generated from `biofineu.ttl` with [pyLODE](https://github.com/RDFLib/pyLODE). After changing the ontology, regenerate it:

```bash
pip install pylode==3.2.1
pylode biofineu.ttl -o index.html
```

## Usage

You can load, parse, or validate the ontology using any RDF toolkit or ontology editor that supports Turtle (e.g., Protégé, RDFlib, Apache Jena).

Example with RDFlib (Python):

```python
from rdflib import Graph

g = Graph()
g.parse("./biofineu.ttl", format="turtle")
print(f"Graph contains {len(g)} triples")
```

# License
This project code is licensed under the Apache License 2.0 license, see the LICENSE file for more details.
