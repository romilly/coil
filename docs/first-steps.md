# First steps in COIL

This tutorial takes about ten minutes. You will meet the main ideas of the language, and finish by writing functions that work on lists.

Do the [Two Minute Tutorial](two-minute-tutorial.md) first. Then start COIL with `python -m coil`, and type each example after the prompt.

## Numbers

Everything that you ask COIL to do is written in the same way: an opening bracket, what to do, the values to do it to, and a closing bracket.

```text
coil> (+ 1 2 3)
6
coil> (* 2 (+ 3 4))
14
coil> (quot 17 5)
3
coil> (rem 17 5)
2
```

The inner brackets are worked out first. `quot` divides, and gives a whole number. `rem` gives what is left over.

## Names

`def` gives a value a name:

```text
coil> (def width 6)
6
coil> (def height 7)
7
coil> (* width height)
42
```

## Functions

`defn` makes a function. Its name comes first, then the names of its inputs in square brackets, then what to work out.

If you press Enter before the brackets are all closed, COIL lets you carry on:

```text
coil> (defn area [width height]
  ...   (* width height))
<function>
coil> (area 3 5)
15
```

If you get lost, press Enter on an empty line to start again.

## Decisions

`<` and `=` compare values. The answer is `true` or `false`.

```text
coil> (< 2 3)
true
coil> (= 2 3)
false
```

`if` uses an answer to choose between two values:

```text
coil> (defn larger [a b]
  ...   (if (< a b) b a))
<function>
coil> (larger 4 9)
9
```

## Lists

A list is a row of values in brackets. A quote mark goes in front, so that COIL does not try to use the first value as a function.

```text
coil> (def primes '(2 3 5 7))
(2 3 5 7)
coil> (first primes)
2
coil> (rest primes)
(3 5 7)
coil> (cons 1 primes)
(1 2 3 5 7)
coil> primes
(2 3 5 7)
```

`cons` makes a new list with one more value at the front. As the last line shows, it does not change the old one. Nothing in COIL ever changes a list.

## Working through a list

COIL has no loops. A function that works through a list deals with the first item, then calls itself to deal with the rest. It stops when the list is empty.

```text
coil> (defn total [items]
  ...   (if (empty? items)
  ...     0
  ...     (+ (first items) (total (rest items)))))
<function>
coil> (total primes)
17
```

So the total of `(2 3 5 7)` is 2 plus the total of `(3 5 7)`, and so on, until the total of an empty list, which is 0.

## Functions that use functions

A function is a value too, so you can pass one to another. This one makes a new list, by using the function `f` on each item:

```text
coil> (defn each [f items]
  ...   (if (empty? items)
  ...     '()
  ...     (cons (f (first items)) (each f (rest items)))))
<function>
coil> (defn square [n] (* n n))
<function>
coil> (each square primes)
(4 9 25 49)
```

`fn` makes a function without naming it, which is handy when you need it only once:

```text
coil> (each (fn [n] (+ n 1)) primes)
(3 4 6 8)
```

## Try it yourself

Write a function called `count-items` that says how many items a list has. It is very like `total`. This is how it should work, once you have written it:

| You type | COIL answers |
|---|---|
| `(count-items primes)` | `4` |
| `(count-items '())` | `0` |

If you are stuck, the first few lines of [the compiler](https://github.com/romilly/coil/blob/main/src/coil/compiler.clj) define a function called `length`, which does the same thing.

## Where next?

You now know enough to start reading the compiler, which uses these same ideas throughout.

- [How the compiler works](how-the-compiler-works.md) is a guide to it.
- [The language](language.md) lists everything that COIL can do.
- [The REPL](repl.md) describes the prompt in full.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
