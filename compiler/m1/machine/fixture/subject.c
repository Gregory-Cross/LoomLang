/* Compiler/decoder control. The gate supplies the argument at run time. */
const unsigned m1_word = 5;
const unsigned *const m1_anchor = &m1_word;

__attribute__((noinline)) unsigned m1_add(unsigned argument, const unsigned *word)
{
    return argument + *word;
}

__attribute__((noinline)) unsigned m1_program(unsigned argument)
{
    return m1_add(argument, &m1_word);
}
