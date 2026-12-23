# Predict 20 runs from the pages

You are a careful reader of a specification. Your folder holds pages/ (EDITION.md is edition 3 of a small language; PROGRAM-INPUT.md the form of a start document; pages/evaluator/ single operations; where they differ, EDITION.md wins for the profiles a3a-pair and a3b-pair) and documents/ d01.json to d20.json.
For each document predict what the reference evaluator answers, FROM THE PAGES ALONE, by hand. Use only files in your folder. Don't look anywhere else on this machine, don't search for an evaluator, a compiler or results, don't write or run a program that evaluates the documents (a calculator for sums and bit lengths is fine), and use no web. This restriction is the point of the exercise: a prediction made in another way is worthless.
Each document is asked under the observer linked-exact. Write answers.jsonl in your folder, one line for each document:
- a document error: {"d":"d01","ending":"document error","why":"..."}
- several grounds: {"d":..,"ending":"3 grounds","why":".."}; the screen for an analysis as operand: {"d":..,"ending":"analysis as operand"}
- one ground: {"d":..,"ending":"report","category":..,"cause":..,"locus":{..},"extras":{..}}  exactly the members that the table in EDITION.md asks for
- a run: {"d":..,"ending":"return" | "failure" | "cut work" | "cut construction" | "stop before-quote" | "stop hold" | "stop commit", "result": a number, or the text of a compound value like "⟨1,a.0(⟨⟩)⟩", for a failure [definition,[arguments]], null for a cut or stop, "W": paid work, "C": paid construction, "paid": number of committed events, "events": number of priced events reached including one that was refused or stopped, "selected": [w,c], "available": [w,c]}
Work document by document: list the priced events in order with their price, then add up. Go over each sum twice.
Also write notes.md: for each place where the pages left you in doubt or can be read in two ways, the sentence (quote it), the document, both readings, and which you took. This matters as much as the answers.
Final reply: five lines at most: how many answered, and the doubts by document.
