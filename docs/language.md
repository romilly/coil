# The language

COIL is a small subset of [Clojure](https://clojure.org), with a few additions. [Differences from Clojure](differences-from-clojure.md) lists where the two disagree.

In the examples, `; =>` shows the output. You can try them in [the REPL](repl.md).

## Programs and output

A program is a series of expressions, which are evaluated in order.

- If the program writes any characters, they are its output. Otherwise the output is the value of its last expression.
- An empty program has no output.
- Text from `;` to the end of a line is a comment. Commas count as spaces.
- Square brackets mean the same as round ones. They help the reader to see lists of names.

## Values

| Value | Written as | Notes |
|---|---|---|
| Integer | `42`, `-7` | 31 bits, from -1073741824 to 1073741823 |
| Symbol | `'total` | a name used as a value |
| List | `'(1 2 3)`, `'()` | may hold any values, including other lists |
| Function | `(fn [x] x)` | prints as `<function>` |
| True and false | `true`, `false` | |
| Nothing | `nil` | |

Only `false` and `nil` count as false in a test. The integer 0 and the empty list count as true.

The result of integer arithmetic wraps round if it does not fit in 31 bits. An integer in the source that does not fit is an error.

```clojure
(+ 1073741823 1) ; => -1073741824
(if 0 'yes 'no)  ; => yes
```

## Special forms

| Form | Meaning |
|---|---|
| `(def name value)` | Give a global name a value. Returns the value. |
| `(defn name [parameters] body)` | Define a function. Short for `def` with `fn`. |
| `(fn [parameters] body)` | Make a function. It keeps the local names that it can see. |
| `(let [name value ...] body)` | Give local names values, one after another. |
| `(if test when-true when-false)` | Choose between two expressions. The last may be left out, and is then `nil`. |
| `(cond test value ...)` | Give the value for the first test that is true, or `nil` if there is none. |
| `(do body)` | Evaluate expressions in order. |
| `(quote value)` or `'value` | Give the value itself, without evaluating it. |
| `(declare name)` | Does nothing. Clojure needs it before a name is used early. |

A body may hold several expressions. Its value is that of the last one, or `nil` if there are none.

```clojure
(let [x 1 y (+ x 1)] (list x y))              ; => (1 2)
(defn sign [n] (cond (< n 0) -1 (= n 0) 0 true 1))
(list (sign -5) (sign 0) (sign 9))            ; => (-1 0 1)
(def add-five (let [n 5] (fn [x] (+ x n))))
(add-five 10)                                 ; => 15
```

Global names are looked up when they are used, so a function can refer to one that is defined later.

If the last thing a function does is to call another, the call does not use up any stack. So a function can loop by calling itself.

## Primitives

Arguments are evaluated from left to right.

### Arithmetic

| Primitive | Arguments | Result |
|---|---|---|
| `+` | any number | the sum, or 0 if there are none |
| `-` | one or more | the first minus the others, or the negative of a single number |
| `*` | any number | the product, or 1 if there are none |
| `quot` | two | the whole part of a division, rounded towards zero |
| `rem` | two | the remainder, with the sign of the first number |

```clojure
(quot -7 2) ; => -3
(rem -7 2)  ; => -1
```

### Bits

| Primitive | Arguments | Result |
|---|---|---|
| `bit-and` | two or more | the bits that are 1 in every number |
| `bit-or` | two or more | the bits that are 1 in any number |
| `bit-shift-left` | number, amount | the bits moved left |
| `bit-shift-right` | number, amount | the bits moved right, with copies of the sign moved in |

Only the lowest 6 bits of the amount count.

```clojure
(bit-and 12 10)        ; => 8
(bit-shift-left 3 4)   ; => 48
(bit-shift-right -5 1) ; => -3
```

### Comparison

| Primitive | Arguments | Result |
|---|---|---|
| `<` | one or more integers | `true` if each number is less than the next |
| `=` | one or more values | `true` if all are equal |

Lists are equal if their items are. A function is equal only to itself.

```clojure
(< 1 3 2)               ; => false
(= '(1 (a)) '(1 (a)))   ; => true
```

### Lists

These treat `nil` as an empty list.

| Primitive | Arguments | Result |
|---|---|---|
| `list` | any number | a list of the arguments |
| `cons` | item, list | a list with the item added at the front |
| `first` | list | the first item, or `nil` if there is none |
| `rest` | list | the list without its first item |
| `concat` | any number of lists | one list of all their items |
| `empty?` | list | `true` if it has no items |

```clojure
(cons 1 '(2 3))      ; => (1 2 3)
(first '())          ; => nil
(rest '(1 2 3))      ; => (2 3)
(concat '(1) '(2 3)) ; => (1 2 3)
```

### Kinds of value

`seq?`, `symbol?` and `integer?` each take one value. They return `true` if it is a list, a symbol or an integer. `nil` is not a list.

### Text

COIL has no strings. Text is a list of ASCII character codes. What happens with other codes is not decided.

| Primitive | Arguments | Result |
|---|---|---|
| `read-character` | none | the code of the next character of the input, or `nil` at the end |
| `write-character` | a code | `nil`, after writing the character |
| `symbol-to-characters` | a symbol | a list of the codes of its characters |
| `characters-to-symbol` | a list of codes | the symbol with those characters |
| `new-label` | none | a new symbol each time: `L1`, then `L2`, and so on |

```clojure
(write-character 72) (write-character 105) ; => Hi
(symbol-to-characters 'ab)                 ; => (97 98)
(characters-to-symbol '(97 98))            ; => ab
```

## Errors

After a mistake, the program writes `error` and stops. The output still includes anything it had already written.

These are errors:

- a missing or extra bracket, or a malformed integer
- a name that has no value
- calling something that is not a function
- the wrong number of arguments, or the wrong kind
- dividing by zero
- running out of memory or stack

A program that cannot be read does not run at all. Other mistakes matter only if the program reaches them.

To find out what went wrong, try the program in [the REPL](repl.md), which explains mistakes. From Python, use the interpreter's `run_unguarded` in place of `run`. It raises an exception that explains the mistake.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
