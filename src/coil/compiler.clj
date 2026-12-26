; The COIL compiler. It reads a program and writes RISC-V assembly.

; Character codes
(def new-line 10)
(def space 32)
(def double-quote 34)
(def quote-mark 39)
(def open-round 40)
(def close-round 41)
(def plus 43)
(def comma 44)
(def minus 45)
(def zero 48)
(def nine 57)
(def colon 58)
(def semicolon 59)
(def open-square 91)
(def close-square 93)

(def smallest-integer -1073741824)

; Lists

(defn second [items]
  (first (rest items)))

(defn length [items]
  (if (empty? items)
    0
    (+ 1 (length (rest items)))))

(defn member? [item items]
  (cond
    (empty? items) false
    (= item (first items)) true
    true (member? item (rest items))))

; Reading
;
; A function that reads part of the program returns a list of two items:
; what it read, and the characters that remain.

(defn remaining [result]
  (second result))

(defn read-characters []
  (let [code (read-character)]
    (if code
      (cons code (read-characters))
      '())))

(defn space? [code]
  (if (= code comma)
    true
    (< code (+ space 1))))

(defn skip-comment [characters]
  (cond
    (empty? characters) characters
    (= (first characters) new-line) characters
    true (skip-comment (rest characters))))

(defn skip-spaces [characters]
  (cond
    (empty? characters) characters
    (space? (first characters)) (skip-spaces (rest characters))
    (= (first characters) semicolon) (skip-spaces (skip-comment characters))
    true characters))

(def word-ends
  (list semicolon quote-mark open-round close-round open-square close-square))

(defn ends-word? [code]
  (if (space? code)
    true
    (member? code word-ends)))

(defn read-word [characters]
  (cond
    (empty? characters) (list '() characters)
    (ends-word? (first characters)) (list '() characters)
    true (let [others (read-word (rest characters))]
           (list (cons (first characters) (first others))
                 (remaining others)))))

; Stop the compiler, because the program cannot be read. Taking the first item
; of a symbol is an error, and the symbol says what went wrong.
(defn fail [reason]
  (first reason))

(defn digit? [code]
  (< (- zero 1) code (+ nine 1)))

(defn all-digits? [codes]
  (cond
    (empty? codes) true
    (digit? (first codes)) (all-digits? (rest codes))
    true false))

; As in Clojure, only the number 0 itself may start with a zero.
(defn well-formed? [digits]
  (if (= (first digits) zero)
    (empty? (rest digits))
    (all-digits? digits)))

; Check that ten times the number, minus the digit, is not below the smallest
; integer. The first test makes sure that the second cannot overflow.
(defn room-for-digit? [number digit]
  (cond
    (< number (quot smallest-integer 10)) false
    (< (* 10 number) (+ smallest-integer digit)) false
    true true))

; This builds the negative of the number, because the smallest integer has no
; positive counterpart.
(defn add-digits [number digits]
  (if (empty? digits)
    number
    (let [digit (- (first digits) zero)]
      (if (room-for-digit? number digit)
        (add-digits (- (* 10 number) digit) (rest digits))
        (fail 'integer-too-large)))))

(defn digits-to-negative [digits]
  (if (well-formed? digits)
    (add-digits 0 digits)
    (fail 'malformed-integer)))

(defn digits-to-positive [digits]
  (let [negative (digits-to-negative digits)]
    (if (= negative smallest-integer)
      (fail 'integer-too-large)
      (- negative))))

(defn word-to-integer [word]
  (cond
    (= (first word) minus) (digits-to-negative (rest word))
    (= (first word) plus) (digits-to-positive (rest word))
    true (digits-to-positive word)))

; Quoting true, false or nil does not make a symbol, so compare characters.
(def true-word '(116 114 117 101))
(def false-word '(102 97 108 115 101))
(def nil-word '(110 105 108))

(defn sign? [code]
  (if (= code plus)
    true
    (= code minus)))

(defn starts-with-digit? [word]
  (if (empty? word)
    false
    (digit? (first word))))

(defn integer-word? [word]
  (if (sign? (first word))
    (starts-with-digit? (rest word))
    (starts-with-digit? word)))

(defn word-value [word]
  (cond
    (= word true-word) true
    (= word false-word) false
    (= word nil-word) nil
    (integer-word? word) (word-to-integer word)
    true (characters-to-symbol word)))

; A word is empty if a closing bracket is out of place or missing.
(defn read-value [characters]
  (let [word (read-word characters)]
    (if (empty? (first word))
      (fail 'bracket-out-of-place)
      (list (word-value (first word)) (remaining word)))))

(declare read-expression)

(defn read-items [characters closing-bracket]
  (let [characters (skip-spaces characters)]
    (if (= (first characters) closing-bracket)
      (list '() (rest characters))
      (let [item   (read-expression characters)
            others (read-items (remaining item) closing-bracket)]
        (list (cons (first item) (first others))
              (remaining others))))))

(defn read-quoted [characters]
  (let [expression (read-expression characters)]
    (list (list 'quote (first expression)) (remaining expression))))

(defn read-expression [characters]
  (let [characters (skip-spaces characters)
        code       (first characters)]
    (cond
      (= code open-round) (read-items (rest characters) close-round)
      (= code open-square) (read-items (rest characters) close-square)
      (= code quote-mark) (read-quoted (rest characters))
      true (read-value characters))))

(defn read-expressions [characters]
  (let [characters (skip-spaces characters)]
    (if (empty? characters)
      '()
      (let [expression (read-expression characters)]
        (cons (first expression)
              (read-expressions (remaining expression)))))))

; Writing

(defn write-characters [codes]
  (if (empty? codes)
    nil
    (do
      (write-character (first codes))
      (write-characters (rest codes)))))

(defn write-symbol [name]
  (write-characters (symbol-to-characters name)))

; Like the reader, this works on the negative of the number.
(defn digits-of [negative]
  (let [last-digit (- zero (rem negative 10))
        others     (quot negative 10)]
    (if (= others 0)
      (list last-digit)
      (concat (digits-of others) (list last-digit)))))

(defn integer-to-characters [number]
  (if (< number 0)
    (cons minus (digits-of number))
    (digits-of (- number))))

; Quotes let the assembler accept names such as empty?. The prefix keeps them
; apart from every other label.
(defn write-global [name]
  (write-character double-quote)
  (write-symbol 'global)
  (write-character colon)
  (write-symbol name)
  (write-character double-quote))

(declare write-operand)

; Write an operand such as (4 sp) as 4(sp).
(defn write-address [offset register]
  (write-operand offset)
  (write-character open-round)
  (write-operand register)
  (write-character close-round))

(defn write-operand [operand]
  (cond
    (integer? operand) (write-characters (integer-to-characters operand))
    (symbol? operand) (write-symbol operand)
    (= (first operand) 'global) (write-global (second operand))
    true (write-address (first operand) (second operand))))

(defn write-operands [operands separator]
  (if (empty? operands)
    nil
    (do
      (write-character separator)
      (write-operand (first operands))
      (write-operands (rest operands) comma))))

(defn write-instruction [instruction]
  (write-symbol (first instruction))
  (write-operands (rest instruction) space))

(defn write-label [name]
  (write-operand name)
  (write-character colon))

(defn write-line [line]
  (if (= (first line) 'label)
    (write-label (second line))
    (write-instruction line))
  (write-character new-line))

(defn write-lines [lines]
  (if (empty? lines)
    nil
    (do
      (write-line (first lines))
      (write-lines (rest lines)))))

; Scopes
;
; A scope describes one point in the program. It is a list of two items:
; - the local names that are visible there, each with its distance from the
;   frame pointer, s0
; - the depth: how many words are on the stack below the frame pointer

(def top-level '(() 0))

(defn scope-names [scope]
  (first scope))

(defn scope-depth [scope]
  (second scope))

; The scope after one more word is pushed on the stack.
(defn deeper [scope]
  (list (scope-names scope) (+ 1 (scope-depth scope))))

; The scope after a word is pushed that is the value of a name.
(defn with-local [name scope]
  (let [depth (+ 1 (scope-depth scope))
        entry (list name (* -4 depth))]
    (list (cons entry (scope-names scope)) depth)))

; Find the entry for a name in a table, or nil. The first item of each entry
; is its name.
(defn look-up [name table]
  (cond
    (empty? table) nil
    (= name (first (first table))) (first table)
    true (look-up name (rest table))))

; Compiling
;
; The compiled form of an expression is a list of instructions, which leave
; the value of the expression in a0.

(declare compile-expression)

; A mistake in the program matters only if it is reached, so it compiles to
; code that prints an error and stops.
(def mistake '((j stop_with_error)))

(def push
  '((addi sp sp -4)
    (sw a0 (0 sp))))

; The assembler works out the tagged form: twice the number, plus 1.
(defn compile-integer [number]
  (let [tagged (concat (integer-to-characters number)
                       (symbol-to-characters '*2+1))]
    (list (list 'li 'a0 (characters-to-symbol tagged)))))

; The numbers are the words that represent these values: see values.inc.
; So far, quoted symbols and lists with items cannot be compiled.
(defn compile-constant [value]
  (cond
    (integer? value) (compile-integer value)
    (= value false) '((li a0 0))
    (= value nil) '((li a0 8))
    (= value true) '((li a0 16))
    (= value '()) '((li a0 24))
    true mistake))

(defn compile-quote [arguments]
  (if (= (length arguments) 1)
    (compile-constant (first arguments))
    mistake))

(defn compile-name [name scope]
  (let [local (look-up name (scope-names scope))]
    (if local
      (list (list 'lw 'a0 (list (second local) 's0)))
      (list (list 'la 'a1 (list 'global name))
            '(call load_global)))))

(defn compile-each [expressions scope]
  (if (empty? expressions)
    '()
    (concat (compile-expression (first expressions) scope)
            (compile-each (rest expressions) scope))))

; The value of the last expression is left in a0.
(defn compile-body [expressions scope]
  (if (empty? expressions)
    (compile-constant nil)
    (compile-each expressions scope)))

(defn compile-def [arguments scope]
  (if (= (length arguments) 2)
    (if (symbol? (first arguments))
      (concat (compile-expression (second arguments) scope)
              (list (list 'la 'a1 (list 'global (first arguments)))
                    '(sw a0 (0 a1))))
      mistake)
    mistake))

; Clearing bit 3 turns nil into false, which is zero.
(defn compile-branches [test when-true when-false scope]
  (let [else-label (new-label)
        end-label  (new-label)]
    (concat
      (compile-expression test scope)
      (list '(andi t0 a0 -9)
            (list 'beqz 't0 else-label))
      (compile-expression when-true scope)
      (list (list 'j end-label)
            (list 'label else-label))
      (compile-expression when-false scope)
      (list (list 'label end-label)))))

; Without an else branch, the third argument is nil, which is what we want.
(defn compile-if [arguments scope]
  (if (< 1 (length arguments) 4)
    (compile-branches (first arguments)
                      (second arguments)
                      (second (rest arguments))
                      scope)
    mistake))

; Each test but the first belongs to the else branch of the one before it.
(defn compile-cond [clauses scope]
  (cond
    (empty? clauses) (compile-constant nil)
    (= (length clauses) 1) mistake
    true (compile-branches (first clauses)
                           (second clauses)
                           (cons 'cond (rest (rest clauses)))
                           scope)))

; Each value stays on the stack while the body runs.
(defn compile-bindings [bindings body scope]
  (if (empty? bindings)
    (compile-body body scope)
    (concat (compile-expression (second bindings) scope)
            push
            (compile-bindings (rest (rest bindings))
                              body
                              (with-local (first bindings) scope))
            '((addi sp sp 4)))))

; Bindings are a list of names, each followed by its value.
(defn bindings? [items]
  (cond
    (seq? items) (cond
                   (empty? items) true
                   (empty? (rest items)) false
                   (symbol? (first items)) (bindings? (rest (rest items)))
                   true false)
    true false))

(defn compile-let [arguments scope]
  (if (bindings? (first arguments))
    (compile-bindings (first arguments) (rest arguments) scope)
    mistake))

; The runtime routine for each primitive. These follow the same convention:
; the arguments are on the stack, with the last one on top, and a0 holds
; their count.
(def routines
  '((+ add)
    (- subtract)
    (* multiply)
    (quot quotient)
    (rem remainder)
    (< is_less)
    (= equal)))

(defn compile-arguments [arguments scope]
  (if (empty? arguments)
    '()
    (concat (compile-expression (first arguments) scope)
            push
            (compile-arguments (rest arguments) (deeper scope)))))

(defn compile-call [name arguments scope]
  (let [entry (look-up name routines)]
    (if entry
      (concat (compile-arguments arguments scope)
              (list (list 'li 'a0 (length arguments))
                    (list 'call (second entry))))
      mistake)))

(defn compile-form [operator arguments scope]
  (cond
    (= operator 'quote) (compile-quote arguments)
    (= operator 'declare) (compile-constant nil)
    (= operator 'def) (compile-def arguments scope)
    (= operator 'do) (compile-body arguments scope)
    (= operator 'if) (compile-if arguments scope)
    (= operator 'cond) (compile-cond arguments scope)
    (= operator 'let) (compile-let arguments scope)
    true (compile-call operator arguments scope)))

(defn compile-expression [expression scope]
  (cond
    (symbol? expression) (compile-name expression scope)
    (= expression '()) (compile-constant expression)
    (seq? expression) (compile-form (first expression) (rest expression) scope)
    true (compile-constant expression)))

; Whole programs

; Only la instructions refer to global names. List those names once each.
(defn globals-in [instructions found]
  (if (empty? instructions)
    found
    (let [instruction (first instructions)
          operand     (second (rest instruction))]
      (globals-in (rest instructions)
                  (cond
                    (= (first instruction) 'label) found
                    (member? operand found) found
                    (= (first instruction) 'la) (cons operand found)
                    true found)))))

; One word of memory for each name. 32 marks a name that is not defined yet.
(defn define-globals [names]
  (if (empty? names)
    '()
    (concat (list (list 'label (first names))
                  '(.word 32))
            (define-globals (rest names)))))

(defn compile-program [expressions]
  (let [instructions (compile-each expressions top-level)]
    (concat
      '((.globl program)
        (label program))
      instructions
      (if (empty? expressions)
        '((j stop))
        '((j print_last_value)))
      '((.data)
        (.balign 4))
      (define-globals (globals-in instructions '())))))

(write-lines (compile-program (read-expressions (read-characters))))
