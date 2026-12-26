# Differences from Clojure

Most COIL programs also run in Clojure, with the same results. The tests check this by running a shared set of programs through both. This page lists the differences.

## Different results

| | COIL | Clojure |
|---|---|---|
| Integers | 31 bits, and results wrap round | 64 bits |
| An integer with a leading zero, such as `010` | an error | an octal number, 8 |
| `[a b]` | a list | a vector |
| `(seq? '[a b])` | `true` | `false` |
| `(def x 5)` returns | the value, 5 | a var, which prints as something like `#'user/x` |
| An empty program | prints nothing | `nil` |
| Tail calls | never use up the stack | use it up, unless written with `recur` |
| Using a name before it is defined | works, if it has a value by the time it is reached | needs `declare` |
| A mistake such as an unknown name | reported when the program reaches it | may be reported even in code that never runs |

## Only in COIL

Clojure does not have `read-character`, `write-character`, `symbol-to-characters`, `characters-to-symbol` or `new-label`. The tests define them for Clojure, in `tests/run_programs.clj`.

## Not in COIL

COIL leaves out vectors, maps, sets, strings, keywords, lazy sequences, macros, floating point numbers, loops with `recur`, and everything to do with Java.

There is no `:else`, so the last branch of a `cond` uses `true` as its test:

```clojure
(cond (< 2 1) 'less true 'not-less) ; => not-less
```

To ask whether something is a list, use `seq?`. In Clojure, `(list? (cons 1 '(2)))` is `false`.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
