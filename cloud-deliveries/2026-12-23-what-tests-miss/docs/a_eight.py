# The eight that the card asks for. Each stands here whatever the search finds.
P, L = (lambda x="d.p": ["local", x]), (lambda x: ["literal", x])
def one(sites, parameters=("p",)): return {"parameters": list(parameters), "root": "r", "sites": sites}
