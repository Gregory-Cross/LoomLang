"""Everything about the names of values, and about the member `interned`. No other module asks which
of the two namings is in force.

A name is what a record writes for a value: the label of a pool entry, ["canonical","natural-zero"],
["builtin","empty-tuple"], ["builtin","none"] or ["formed",k].

Both namings give the values of the document and the two constants the same names (EDITION.md, E3-c,
"Seed every catalogue natural and the rooted compound closure"; README.md, "The new names").
They differ in the values that a run forms:

  today   EDITION.md, E3-c: equal content gets the name back that it already has. The table of
          contents is kept to the end of the run, so it grows with the number of different values
          formed. That is the rule itself: a name outlives its value.
  new     README.md, "The new names": the k-th formation is called k. Nothing is looked up and nothing is kept.
"""
from document import children_first
from values import Case, Natural, Tuple

CANONICAL_ZERO = ('canonical', 'natural-zero')
# The rows that form a value. All others select one that exists.
FORMATIONS = ('add.natural', 'sub.natural', 'compare.same-width', 'compare.different-width', 'length.tuple', 'tuple.form', 'case.form')


class Catalogue:
    """The values that the document brings, by label, and the two constants."""

    def __init__(self, start):
        """Of the pool, every natural and the compounds that a root leads to (contract 44). Other compounds have no name."""
        literals = [site.label for d in start.definitions.values() for site in d.sites.values() if site.form == 'literal']
        roots = [start.admissions[start.offered[0]]] + literals + start.builtin_pool
        naturals = [label for label, entry in start.pool.items() if entry[0] == 'natural']
        self.values = {}
        for label in children_first(start.pool, naturals + roots):
            self.values[label] = self.value(label, start.pool[label])
        self.has_zero = ('natural', 0) in start.pool.values()
        by_content = {content(value): value for value in self.values.values()}
        self.empty_tuple = by_content.get(('tuple',)) or Tuple((), ('builtin', 'empty-tuple'))
        none = Case('option', 2, 0, self.empty_tuple, ('builtin', 'none'))
        self.none = by_content.get(content(none)) or none

    def value(self, label, entry):
        if entry[0] == 'natural':
            return Natural(entry[1], label if entry[1] else CANONICAL_ZERO)
        if entry[0] == 'tuple':
            return Tuple(tuple(self.values[child] for child in entry[1]), label)
        _, choice, count, number, payload = entry
        return Case(choice, count, number, self.values[payload], label)


def content(value):
    """The key of a value: its content, with names for the values inside it."""
    if value.kind == 'natural':
        return value.number
    if value.kind == 'tuple':
        return ('tuple',) + tuple(field.name for field in value.fields)
    return 'case', value.choice, value.count, value.number, value.payload.name


class TodaysNames:
    def __init__(self, catalogue):
        self.next = 1
        self.known = {content(value): value.name for value in list(catalogue.values.values()) + [catalogue.empty_tuple, catalogue.none]}

    def name(self, value):
        """Names a value at the Commit that forms it. Returns what the record writes beside the name."""
        key = content(value)
        interned = key in self.known
        if not interned:
            self.known[key] = ('formed', self.next)
            self.next += 1
        value.name = self.known[key]
        return {'interned': interned}


class NewNames:
    def __init__(self, _):
        self.next = 1

    def name(self, value):
        value.name = ('formed', self.next)
        self.next += 1
        return {}


NAMINGS = {'today': TodaysNames, 'new': NewNames}
