"""Resolved tree serializer from 0176 Pack, with the documented Length row."""

class Pack:
    def __init__(self):
        self.pool = {}
        self.ids = {}

    def pool_ref(self, value):
        if value in self.ids:
            return self.ids[value]
        if type(value) is int and value >= 0:
            row = value
        elif type(value) is tuple:
            row = ["tuple", [self.pool_ref(x) for x in value]]
        else:
            raise ValueError("expected natural or tuple input")
        name = f"v{len(self.pool)}"
        self.ids[value] = name
        self.pool[name] = row
        return name

    def definition(self, d, params, body):
        sites = {}
        def write(ex, env):
            tag, *a = ex
            n = f"s{len(sites):04d}"
            sites[n] = None
            if tag == "local":
                row = [tag, env[a[0]]]
            elif tag == "literal":
                row = [tag, self.pool_ref(a[0])]
            elif tag in ("tuple",):
                row = [tag, [write(child, env) for child in a[0]]]
            elif tag in ("call", "prim"):
                row = [tag, a[0], [write(child, env) for child in a[1]]]
            elif tag == "let":
                row = [tag, write(a[1], env), write(a[2], {**env, a[0]: f"{d}.{n}"})]
            elif tag == "length":
                row = [tag, write(a[0], env)]
            elif tag == "get":
                row = [tag, write(a[0], env), write(a[1], env)]
            elif tag == "case":
                row = [tag, a[0], a[1], write(a[2], env)]
            elif tag == "case_of":
                row = [tag, write(a[0], env), a[1],
                       [[j, write(child, {**env, var: f"{d}.{n}.b{i}"})]
                        for i, (j, var, child) in enumerate(a[2])],
                       None if a[3] is None else write(a[3], env)]
            else:
                raise ValueError("unknown DSL operation " + tag)
            sites[n] = row
            return n
        root = write(body, {x: f"{d}.{x}" for x in params})
        return {"parameters": list(params), "root": root, "sites": sites}

