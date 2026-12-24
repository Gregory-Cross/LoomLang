# How should people write Loom?

**What it is about.** A Loom program is a file of names in quotation marks. The sum 1 + 2 + … + n takes 119 lines. Nobody likes to type that. Here is the same program as a text:

```text
main(n) = sum(n, 0)

sum(n, so_far) =
  if n = 0 then so_far
  else sum(n - 1, so_far + n)
```

A small tool turns the text into the old file, and the old file into a text. Nothing in Loom changes: no rule, no price, no record. All 15 programs of the shelf go there and back without a changed byte.

**The form that lay here before** (0622) is honest and works, but it is still the old file, only without quotation marks: one line for each reading of a variable, and a name for each. I would not give it to people. A remark in it can also hide a line of the program that no editor shows.

## What is yours to decide

| Question | My lean | If it turns out wrong |
|---|---|---|
| **1. Part of an edition, or a tool beside it?** | A tool beside it. What counts stays the old file. | Cheap: a tool can be changed or thrown away. A form inside an edition is frozen, and each mend would need a new edition. |
| **2. One official form, or several?** | One. Others may exist, but pages, playground and messages speak one. | With several, people can't read each other's programs. Going back from several to one is the harder way. |
| **3. Who names the parts that the writer doesn't name?** The names stand in every record. | The rule in the tool: "the way from the nearest name you gave". It should be fixed before many programs exist. | **This is the dear one.** Another rule later gives every program written as text other names, so other files and other records. Old files stay valid. |
| **4. Does `-` mean "minus, but never below 0"?** | Yes, as the playground does; and brackets are demanded where + and − meet. | Medium: texts would have to be rewritten by a tool. If Loom gets negative numbers one day, `-` will be wanted for them. |
| **5. The signs:** `<a, b>` for tuples, `t[i]`, `truth.1` | As they are. `<` serves twice, but nobody stumbled in our small trial. | Cheap while it is a tool. |
| **6. Only plain Latin letters in names?** Others need quotation marks: `'λ'`. | Yes for now, because some foreign letters look exactly like Latin ones. | Cheap: allowing more later breaks nothing. |

**My lean in one sentence:** take the new form as a tool beside the edition, call it provisional, let two or three people write with it for some weeks, and fix question 3 before anyone builds an archive of texts.

**What it costs.** Records get 1 to 10 % longer, because the names say where something stands. The tool has about 760 lines of Python, and someone has to look after it. If you do nothing, nothing breaks: files are written by models today, and they manage.

**What I don't know.** No person has written with it. In a trial with three language models all programs came out right, also those in the old way; the new way was shorter and quicker.
