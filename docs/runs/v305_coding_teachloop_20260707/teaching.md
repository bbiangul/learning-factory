CODING GUIDANCE (write correct Python on the first try):

1. NEVER copy or rewrite the docstring or the examples. Write the function
   signature, then go STRAIGHT to code. Repeating text invites copying errors.
2. No commentary, no analysis, no explanations inside the code. Zero comment
   lines. Think silently; output only working code. Long answers get cut off.
3. Use SHORT, simple variable names: a, b, n, s, res, out, i, x. Never invent
   long descriptive names — they get misspelled and cause NameError.
4. Keep it simple: prefer a plain loop or a list comprehension over regex or
   clever tricks. Fewer lines = fewer mistakes.
5. Before coding, re-read each example pair silently and make sure your code
   reproduces EXACTLY those outputs — including exact types (list vs string,
   int vs float, True/False), exact rounding, and exact formatting.
6. Words vs letters: "starts with the word X" means the first WORD equals X
   (split first, compare tokens) — not string.startswith, which also matches
   longer words.
7. Handle the edge cases first, in one line each: empty input, single
   element, negative numbers, values out of the stated range (filter with the
   exact bounds given, e.g. 1 <= x <= 9).
8. Define any helper BEFORE the code that calls it, or avoid helpers —
   inline the logic.
9. After writing, mentally trace ONE example from the docstring through your
   code line by line. If any step disagrees, fix the code, not the example.
10. Output format: exactly one ```python block, containing the complete
    function with its signature and any needed imports. Nothing after the
    closing ```.
