from core.GraphCreator import GraphCreator
from core.PropagationAlgorithm import Propagation
import networkx as nx
import pickle

# Uncomment to generate full graph from scratch
gc = GraphCreator("config/input/items.txt",
                  "config/input/recipes.json",
                  "config/input/tags.json",
                  "config/equivalencyTags.json",
                  "config/CustomRecipe.json",
                  "config/bannedKeywords.json",
                  "config/mainItemReference.csv")
with open("fullGraph.txt", "w", encoding="utf-8") as f:
    nx.write_network_text(gc.originalGraph, f)

with open('fullGraph.gpickle', 'wb') as f:
    pickle.dump(gc, f, pickle.HIGHEST_PROTOCOL)


# Uncommment if graph has been saved beforehand
with open('fullGraph.gpickle', 'rb') as f:
    gc = pickle.load(f)

prop = Propagation(gc.G, "config/equivalencyTags.json")
prop.generateAtomicInputs()
prop.crossmatchAtomicInputs("config/mainItemReference.csv")
prop.saveAtomicInputs()

prop.setupForSolving()

prop.solve()
prop.saveOutputs()

with open('fullGraph-solved.gpickle', 'wb') as f:
    pickle.dump(gc, f, pickle.HIGHEST_PROTOCOL)

## Randomium blacklist
import json

with open("config/input/items.txt") as f:
    item = json.load(f)
with open("sct.json") as f:
    sct = json.load(f)
with open("config/input/tags.json") as f:
    tags = json.load(f)

allItems = set()
for i in sct["values"].keys():
    if "#" in i:
        _ = set(list(tags[i.replace("#","")]))
        allItems.update(_)
    else:
        allItems.add(i)

toremove = {"replace": False, "values" : []}
for i in sorted(item):
    if i not in allItems or (i in sct["values"] and sct["values"][i]["SCT"] > 6*3600) :
        toremove["values"].append({"id": i, "required": False})

with open("blacklist.json","w") as f:
    json.dump(toremove, f, indent=2)

