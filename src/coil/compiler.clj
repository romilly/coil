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

; Compiling
;
; The compiled form of an expression is a list of instructions, which leave
; the value of the expression in a0.

; The assembler works out the tagged form: twice the number, plus 1.
(defn compile-integer [number]
  (let [tagged (concat (integer-to-characters number)
                       (symbol-to-characters '*2+1))]
    (list (list 'li 'a0 (characters-to-symbol tagged)))))

; A mistake in the program matters only if it is reached, so it compiles to
; code that prints an error and stops.
(def mistake '((j stop_with_error)))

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

(declare compile-expression)

(defn compile-each [expressions]
  (if (empty? expressions)
    '()
    (concat (compile-expression (first expressions))
            (compile-each (rest expressions)))))

; The value of the last expression is left in a0.
(defn compile-body [expressions]
  (if (empty? expressions)
    (compile-constant nil)
    (compile-each expressions)))

; Clearing bit 3 turns nil into false, which is zero.
(defn compile-branches [test when-true when-false]
  (let [else-label (new-label)
        end-label  (new-label)]
    (concat
      (compile-expression test)
      (list '(andi t0 a0 -9)
            (list 'beqz 't0 else-label))
      (compile-expression when-true)
      (list (list 'j end-label)
            (list 'label else-label))
      (compile-expression when-false)
      (list (list 'label end-label)))))

; Without an else branch, the third argument is nil, which is what we want.
(defn compile-if [arguments]
  (if (< 1 (length arguments) 4)
    (compile-branches (first arguments)
                      (second arguments)
                      (second (rest arguments)))
    mistake))

; Each test but the first belongs to the else branch of the one before it.
(defn compile-cond [clauses]
  (cond
    (empty? clauses) (compile-constant nil)
    (= (length clauses) 1) mistake
    true (compile-branches (first clauses)
                           (second clauses)
                           (cons 'cond (rest (rest clauses))))))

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

; Find the entry for a name in a table like the one above, or nil.
(defn look-up [name table]
  (cond
    (empty? table) nil
    (= name (first (first table))) (first table)
    true (look-up name (rest table))))

(defn compile-arguments [arguments]
  (if (empty? arguments)
    '()
    (concat (compile-expression (first arguments))
            '((addi sp sp -4)
              (sw a0 (0 sp)))
            (compile-arguments (rest arguments)))))

(defn compile-call [name arguments]
  (let [entry (look-up name routines)]
    (if entry
      (concat (compile-arguments arguments)
              (list (list 'li 'a0 (length arguments))
                    (list 'call (second entry))))
      mistake)))

(defn compile-global [name]
  (list (list 'la 'a1 (list 'global name))
        '(call load_global)))

(defn compile-def [name value]
  (if (symbol? name)
    (concat (compile-expression value)
            (list (list 'la 'a1 (list 'global name))
                  '(sw a0 (0 a1))))
    mistake))

(defn compile-form [operator arguments]
  (cond
    (= operator 'quote) (compile-quote arguments)
    (= operator 'do) (compile-body arguments)
    (= operator 'def) (if (= (length arguments) 2)
                       (compile-def (first arguments) (second arguments))
                       mistake)
    (= operator 'declare) (compile-constant nil)
    (= operator 'if) (compile-if arguments)
    (= operator 'cond) (compile-cond arguments)
    true (compile-call operator arguments)))

(defn compile-expression [expression]
  (cond
    (symbol? expression) (compile-global expression)
    (= expression '()) (compile-constant expression)
    (seq? expression) (compile-form (first expression) (rest expression))
    true (compile-constant expression)))

; The global names that the instructions use, without repeats. Only la
; instructions use them.
(defn globals-in [instructions found]
  (if (empty? instructions)
    found
    (let [instruction (first instructions)
          name        (second (rest instruction))]
      (cond
        (= (first instruction) 'la) (globals-in (rest instructions)
                                                (if (member? name found)
                                                  found
                                                  (cons name found)))
        true (globals-in (rest instructions) found)))))

; One word of memory for each name. 32 marks a name that is not defined yet.
(defn define-globals [names]
  (if (empty? names)
    '()
    (concat (list (list 'label (first names))
                  '(.word 32))
            (define-globals (rest names)))))

(defn compile-program [expressions]
  (let [instructions (compile-each expressions)]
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
