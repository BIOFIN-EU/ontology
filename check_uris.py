from rdflib import Graph, URIRef

# Load your RDF file
g = Graph()
g.parse("biofineu.rdf", format="xml")

# Your ontology's base URI
BIOFIN_BASE = "https://w3id.org/biofineu/"

# Standard prefixes to separate
STANDARD_PREFIXES = {
    "http://www.w3.org/", "http://xmlns.com/", "http://purl.org/",
    "http://creativecommons.org/", "http://schema.org/"
}

# Collect all URIs from the graph
all_uris = set()
for s, p, o in g:
    if isinstance(s, URIRef):
        all_uris.add(str(s))
    if isinstance(o, URIRef):
        all_uris.add(str(o))
    if isinstance(p, URIRef):
        all_uris.add(str(p))

# Separate URIs
external_uris = []
standard_uris = []

for uri in sorted(all_uris):
    if not uri.startswith(BIOFIN_BASE):
        # Check if it's a standard URI
        if any(uri.startswith(prefix) for prefix in STANDARD_PREFIXES):
            standard_uris.append(uri)
        else:
            external_uris.append(uri)

# Save to separate files
with open("external_uris.txt", "w") as f:
    for uri in external_uris:
        f.write(uri + "\n")

with open("standard_external_uris.txt", "w") as f:
    for uri in standard_uris:
        f.write(uri + "\n")

print(f"Saved {len(external_uris)} custom external URIs to external_uris.txt")
print(f"Saved {len(standard_uris)} standard URIs to standard_external_uris.txt")
print("\nFirst few custom external URIs:")
for uri in external_uris[:10]:
    print(f"  {uri}")
