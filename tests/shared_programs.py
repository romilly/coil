"""Small COIL programs with their expected output.

Every implementation of COIL must give these results.
"""

PROGRAMS: dict[str, str] = {
    # Integers
    "42": "42",
    "+5": "5",
    "-1073741824": "-1073741824",
    "1073741823": "1073741823",
    "1073741824": "error",
    "-1073741825": "error",
    "1_000": "error",
    "010": "error",
    # Arithmetic, which wraps at 31 bits
    "(+ 1 2)": "3",
    "(+)": "0",
    "(+ 5)": "5",
    "(+ 1 2 3)": "6",
    "(+ 1073741823 1)": "-1073741824",
    "(- 5)": "-5",
    "(- 2 5)": "-3",
    "(- 10 2 3)": "5",
    "(*)": "1",
    "(* 5)": "5",
    "(* 2 3 4)": "24",
    "(* 1073741823 2)": "-2",
    "(quot -7 2)": "-3",
    "(rem -7 2)": "-1",
    "(quot 7 -2)": "-3",
    "(rem 7 -2)": "1",
    "(quot -1073741824 -1)": "-1073741824",
    "(+ (* 2 3) (- 10 4))": "12",
    # Comparison
    "(< -1 1)": "true",
    "(< 1)": "true",
    "(< 1 2 3)": "true",
    "(< 1 3 2)": "false",
    "(= 1)": "true",
    "(= 2 2)": "true",
    "(= 2 2 2)": "true",
    "(= 2 2 3)": "false",
    "(= 0 false)": "false",
    "(= 'a 'a)": "true",
    "(= 'a 'b)": "false",
    "(= '(1 (a)) (list 1 (list 'a)))": "true",
    "(= '(1 2) '(1))": "false",
    "(= '(0) '(false))": "false",
    # A function is equal only to itself
    "(= (fn [x] x) (fn [x] x))": "false",
    "(let [f (fn [x] x)] (= f f))": "true",
    # Only the last value is printed
    "1 2": "2",
    "": "",
    # Spacing and comments
    "(+ 1 2) ; a comment": "3",
    "1 ; one\n2": "2",
    "; only a comment": "",
    "(+ 1,2)": "3",
    # Names
    "(def x 5) (+ x 1)": "6",
    "(def x 1) (def x 2) x": "2",
    "x (def x 5)": "error",
    "(let [x 1 y (+ x 1)] (+ x y))": "3",
    "(let [x 1] (def z 7) (+ x z))": "8",
    "(let [x 1])": "nil",
    "(let [x 1 x (+ x 1)] x)": "2",
    "(+ 10 (let [x 1] x) 100)": "111",
    "(def x 1) (let [x 2] x) x": "1",
    "(let [x 1] (let [y 2] (+ x y)))": "3",
    # Choices: only false and nil count as false
    "true": "true",
    "false": "false",
    "(if false 1 2)": "2",
    "(if nil 1 2)": "2",
    "(if 0 1 2)": "1",
    "(if false 1)": "nil",
    "(if true 1)": "1",
    "(cond false 1 (= 2 2) 2 true 3)": "2",
    "(cond)": "nil",
    "(cond false 1)": "nil",
    # Functions
    "(fn [x] x)": "<function>",
    "((fn [x] (+ x 1)) 5)": "6",
    "(((fn [x] (fn [y] (+ x y))) 1) 2)": "3",
    "((((fn [x] (fn [y] (fn [z] (list x y z)))) 1) 2) 3)": "(1 2 3)",
    "(let [x 1 f (fn [] x) x 2] (f))": "1",
    "(defn adder [n] (fn [x] (+ x n))) (list ((adder 1) 1) ((adder 10) 1))": "(2 11)",
    "(defn f [n] (let [g (fn [m] (if (= m 0) n (f m)))] (g (- n 1)))) (f 5)": "1",
    "(defn increment [x] (+ x 1)) (increment 5)": "6",
    "((fn [x] 1 x) 5)": "5",
    "((fn []))": "nil",
    "((fn [x y] (- x y)) 7 2)": "5",
    "((fn [x x] x) 1 2)": "2",
    "((fn [x] (let [y 1] (+ x y))) 5)": "6",
    "(defn twice [f x] (f (f x))) (twice (fn [n] (* n n)) 3)": "81",
    "((if true + -) 7 2)": "9",
    "(let [+ -] (+ 7 2))": "5",
    "+": "<function>",
    "(defn f [x] (def y x) (+ y 1)) (f 5)": "6",
    # Deep recursion, and tail calls that must not use up the stack
    "(defn sum [n] (if (= n 0) 0 (+ n (sum (+ n -1))))) (sum 1000)": "500500",
    "(defn countdown [n] (if (= n 0) n (countdown (+ n -1)))) (countdown 100000)": "0",
    "(defn down [n] (let [m (- n 1)] (cond (= n 0) 0 true (down m)))) (down 100000)": "0",
    "(declare b) (defn a [n] (b n 1)) (defn b [n m] (if (= n 0) m (a (- n m)))) (a 100000)": "1",
    # Quoting
    "(quote a)": "a",
    "'a": "a",
    "''a": "(quote a)",
    "'(a (b 1) true)": "(a (b 1) true)",
    "'[a b]": "(a b)",
    "'()": "()",
    "()": "()",
    # nil
    "nil": "nil",
    "'nil": "nil",
    "(list nil 1)": "(nil 1)",
    "(= nil nil)": "true",
    "(= nil false)": "false",
    "(= nil '())": "false",
    # Lists, where nil counts as an empty list
    "(cons 1 '(2 3))": "(1 2 3)",
    "(cons 'a '())": "(a)",
    "(cons 1 nil)": "(1)",
    "(first '(1 2))": "1",
    "(first '())": "nil",
    "(first nil)": "nil",
    "(rest '(1 2 3))": "(2 3)",
    "(rest '(1))": "()",
    "(rest '())": "()",
    "(rest nil)": "()",
    "(list)": "()",
    "(list 1 (+ 1 1) 'a)": "(1 2 a)",
    "(concat)": "()",
    "(concat '(1) '() '(2 3))": "(1 2 3)",
    "(concat nil '(1) nil)": "(1)",
    "(empty? '())": "true",
    "(empty? '(1))": "false",
    "(empty? nil)": "true",
    "(defn length [items]\n"
    "  (if (empty? items)\n"
    "    0\n"
    "    (+ 1 (length (rest items)))))\n"
    "\n"
    "(length '(a b c))   ; 3\n": "3",
    # Kinds of value
    "(seq? '(1))": "true",
    "(seq? '())": "true",
    "(seq? nil)": "false",
    "(seq? 5)": "false",
    "(symbol? 'a)": "true",
    "(symbol? 5)": "false",
    "(symbol? 'true)": "false",
    "(symbol? 'nil)": "false",
    "(integer? 5)": "true",
    "(integer? 'a)": "false",
    "(integer? true)": "false",
    # Writing. The last value is printed only if nothing was written
    "(write-character 65)": "A",
    "(write-character 72) (write-character 105) 7": "Hi",
    "(if (write-character 65) (write-character 66) (write-character 67))": "AC",
    "(write-character 65) missing": "Aerror",
    "(write-character true)": "error",
    # Symbols and their characters
    "(symbol-to-characters 'ab)": "(97 98)",
    "(characters-to-symbol '(97 98))": "ab",
    "(= 'ab (characters-to-symbol '(97 98)))": "true",
    "(symbol? (characters-to-symbol '(97)))": "true",
    "(symbol-to-characters 5)": "error",
    "(characters-to-symbol 5)": "error",
    "(characters-to-symbol '(a))": "error",
    # Labels
    "(new-label)": "L1",
    "(list (new-label) (new-label))": "(L1 L2)",
    "(symbol? (new-label))": "true",
    # Several expressions in a row
    "(do)": "nil",
    "(do 1 2)": "2",
    "(do (write-character 65) (write-character 66))": "AB",
    # Using a function before it is defined
    "(declare f) (defn g [] (f)) (defn f [] 5) (g)": "5",
    "(defn skip [n] (if (= n 0) (new-label) (do (new-label) (skip (- n 1))))) (skip 119)": "L120",
    # Bits
    "(bit-and 12 10)": "8",
    "(bit-and 15 7 3)": "3",
    "(bit-and -4 4095)": "4092",
    "(bit-or 12 10)": "14",
    "(bit-or 1 2 4)": "7",
    "(bit-or -8 1)": "-7",
    # Mistakes
    "missing": "error",
    "missing 1": "error",
    "(+ 1 2": "error",
    ")": "error",
    "(1 2)": "error",
    "(nil)": "error",
    "((fn [x] x))": "error",
    "((fn [x] x) 1 2)": "error",
    "((fn [f] (f f)) (fn [f] (do (f f) 1)))": "error",
    "(fn [1] 2)": "error",
    "((fn [n] (missing) n) 1)": "error",
    "(-)": "error",
    "(<)": "error",
    "(=)": "error",
    "(< 1 true)": "error",
    "(+ true 1)": "error",
    "(+ nil 1)": "error",
    "(quot 1 0)": "error",
    "(rem 1 0)": "error",
    "(quot 1 2 3)": "error",
    "(bit-and 1)": "error",
    "(bit-or 1 true)": "error",
    "(if true)": "error",
    "(cond false)": "error",
    "(quote a b)": "error",
    "(let [x] 1)": "error",
    "(first 5)": "error",
    "(first 0)": "error",
    "(rest 5)": "error",
    "(cons 1 2)": "error",
    "(concat '(1) 2)": "error",
    "(empty? 5)": "error",
}

# Programs that read, each with its input text.
PROGRAMS_WITH_INPUT: dict[tuple[str, str], str] = {
    ("(read-character)", "A"): "65",
    ("(read-character) (read-character)", "AB"): "66",
    ("(read-character)", ""): "nil",
    ("(read-character) (read-character)", "A"): "nil",
    (
        "(defn copy [code]\n"
        "  (cond code (let []\n"
        "               (write-character code)\n"
        "               (copy (read-character)))))\n"
        "(copy (read-character))",
        "two\nlines\n",
    ): "two\nlines\n",
}

# Every program and its input, with the expected output.
RUNS: dict[tuple[str, str], str] = {
    (source, ""): expected for source, expected in PROGRAMS.items()
} | PROGRAMS_WITH_INPUT

# The programs that cannot even be read, because of a mistake.
UNREADABLE = ["1073741824", "-1073741825", "1_000", "010", "(+ 1 2", ")"]
