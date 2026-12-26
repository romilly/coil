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
; A scope describes one point in the program. It is a list of three items:
; - the local names that are visible there. For a name on the stack, the entry
;   is (name offset), where the offset is from the frame pointer, s0. For a
;   captured name, it is (name captured index offset), where the index is the
;   place in the list of captured values, and the offset is that of the
;   function holding the list
; - the depth: how many words are on the stack below the frame pointer
; - for the last thing that a function does, the count of the function's
;   parameters, and nil everywhere else. A call there is a tail call

(def top-level '(() 0 nil))

(defn scope-names [scope]
  (first scope))

(defn scope-depth [scope]
  (second scope))

(defn scope-tail [scope]
  (second (rest scope)))

; The scope for something that is not the last thing a function does.
(defn not-last [scope]
  (list (scope-names scope) (scope-depth scope) nil))

; The scope after an argument is pushed on the stack.
(defn deeper [scope]
  (list (scope-names scope) (+ 1 (scope-depth scope)) nil))

; The scope after a word is pushed that is the value of a name.
(defn with-local [name scope]
  (let [depth (+ 1 (scope-depth scope))
        entry (list name (* -4 depth))]
    (list (cons entry (scope-names scope)) depth (scope-tail scope))))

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

(declare compile-constant)

(defn compile-items [items]
  (if (empty? items)
    '()
    (concat (compile-constant (first items))
            push
            (compile-items (rest items)))))

; Quoted lists and symbols are built each time they are evaluated.
(defn compile-list [items]
  (concat (compile-items items)
          (list (list 'li 'a0 (length items))
                '(call make_list))))

(defn compile-symbol [name]
  (concat (compile-list (symbol-to-characters name))
          '((call make_symbol))))

; The numbers are the words that represent these values: see values.inc.
(defn compile-constant [value]
  (cond
    (integer? value) (compile-integer value)
    (= value false) '((li a0 0))
    (= value nil) '((li a0 8))
    (= value true) '((li a0 16))
    (= value '()) '((li a0 24))
    (symbol? value) (compile-symbol value)
    true (compile-list value)))

(defn compile-quote [arguments]
  (if (= (length arguments) 1)
    (compile-constant (first arguments))
    mistake))

; Step along the list in a0.
(defn skip-items [count]
  (if (= count 0)
    '()
    (cons '(lw a0 (2 a0)) (skip-items (- count 1)))))

; Fetch the function, then its list of captured values, then one item of that.
; The distances allow for the tags of the pointers: see values.inc.
(defn compile-captured [index offset]
  (concat (list (list 'lw 'a0 (list offset 's0))
                '(lw a0 (-2 a0)))
          (skip-items index)
          '((lw a0 (-2 a0)))))

(defn compile-local [place]
  (if (= (first place) 'captured)
    (compile-captured (second place) (second (rest place)))
    (list (list 'lw 'a0 (list (first place) 's0)))))

(defn compile-name [name scope]
  (let [local (look-up name (scope-names scope))]
    (if local
      (compile-local (rest local))
      (list (list 'la 'a1 (list 'global name))
            '(call load_global)))))

(defn compile-each [expressions scope]
  (cond
    (empty? expressions) '()
    (empty? (rest expressions)) (compile-expression (first expressions) scope)
    true (concat (compile-expression (first expressions) (not-last scope))
                 (compile-each (rest expressions) scope))))

; The value of the last expression is left in a0.
(defn compile-body [expressions scope]
  (if (empty? expressions)
    (compile-constant nil)
    (compile-each expressions scope)))

(defn compile-def [arguments scope]
  (if (= (length arguments) 2)
    (if (symbol? (first arguments))
      (concat (compile-expression (second arguments) (not-last scope))
              (list (list 'la 'a1 (list 'global (first arguments)))
                    '(sw a0 (0 a1))))
      mistake)
    mistake))

; Clearing bit 3 turns nil into false, which is zero.
(defn compile-branches [test when-true when-false scope]
  (let [else-label (new-label)
        end-label  (new-label)]
    (concat
      (compile-expression test (not-last scope))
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
    (concat (compile-expression (second bindings) (not-last scope))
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

; Calls
;
; The caller puts the function on the stack, then its arguments from left to
; right, and their count in a0. The function removes its arguments, and the
; caller removes the function.

(defn compile-arguments [arguments scope]
  (if (empty? arguments)
    '()
    (concat (compile-expression (first arguments) scope)
            push
            (compile-arguments (rest arguments) (deeper scope)))))

; A tail call replaces the current function, so it never comes back here.
(defn compile-jump [scope]
  (if (scope-tail scope)
    (list (list 'li 'a1 (scope-tail scope))
          '(j tail_call))
    '((call call_function)
      (addi sp sp 4))))

(defn compile-call [function arguments scope]
  (concat (compile-expression function (not-last scope))
          push
          (compile-arguments arguments (deeper scope))
          (list (list 'li 'a0 (length arguments)))
          (compile-jump scope)))

; Functions
;
; While a function runs, its part of the stack looks like this. Each word is
; 4 bytes, and the first line has the highest address.
;
;   the function itself
;   its arguments, from first to last
;   the return address
;   the caller's frame pointer         <- s0 points here
;   local names, and arguments for calls that are being prepared

; Parameters are above the frame pointer. A later one hides an earlier one
; that has the same name.
(defn parameter-names [parameters offset names]
  (if (empty? parameters)
    names
    (parameter-names (rest parameters)
                     (- offset 4)
                     (cons (list (first parameters) offset) names))))

; Every local name that is visible where a function is made is captured.
(defn captured-names [names index offset]
  (if (empty? names)
    '()
    (cons (list (first (first names)) 'captured index offset)
          (captured-names (rest names) (+ index 1) offset))))

(defn function-scope [parameters outer-names]
  (let [count    (length parameters)
        captured (captured-names outer-names 0 (* 4 (+ 2 count)))]
    (list (parameter-names parameters (* 4 (+ 1 count)) captured)
          0
          count)))

(defn compile-function-body [parameters body outer-names]
  (let [count (length parameters)]
    (concat
      '((addi sp sp -8)
        (sw ra (4 sp))
        (sw s0 (0 sp))
        (mv s0 sp))
      (list (list 'li 'a1 count)
            '(call check_call))
      (compile-body body (function-scope parameters outer-names))
      '((mv sp s0)
        (lw s0 (0 sp))
        (lw ra (4 sp)))
      (list (list 'addi 'sp 'sp (+ 8 (* 4 count)))
            '(ret)))))

(defn all-symbols? [items]
  (cond
    (empty? items) true
    (symbol? (first items)) (all-symbols? (rest items))
    true false))

(defn parameters? [items]
  (if (seq? items)
    (all-symbols? items)
    false))

(defn names-of [entries]
  (if (empty? entries)
    '()
    (cons (first (first entries)) (names-of (rest entries)))))

; Make a list of the values of the names.
(defn compile-captures [names scope]
  (concat (compile-arguments names scope)
          (list (list 'li 'a0 (length names))
                '(call make_list))))

; The code of a function sits in the middle of the code that makes it, which
; has to jump over it.
(defn compile-function [parameters body scope]
  (let [code-label (new-label)
        end-label  (new-label)]
    (concat
      (list (list 'j end-label)
            (list 'label code-label))
      (compile-function-body parameters body (scope-names scope))
      (list (list 'label end-label))
      (compile-captures (names-of (scope-names scope)) scope)
      (list (list 'la 'a1 code-label)
            '(call make_function)))))

(defn compile-fn [arguments scope]
  (if (parameters? (first arguments))
    (compile-function (first arguments) (rest arguments) scope)
    mistake))

(defn compile-defn [arguments scope]
  (compile-def (list (first arguments) (cons 'fn (rest arguments))) scope))

(defn compile-form [operator arguments scope]
  (cond
    (= operator 'quote) (compile-quote arguments)
    (= operator 'declare) (compile-constant nil)
    (= operator 'def) (compile-def arguments scope)
    (= operator 'defn) (compile-defn arguments scope)
    (= operator 'fn) (compile-fn arguments scope)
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

(defn global? [operand]
  (if (seq? operand)
    (= (first operand) 'global)
    false))

(defn add-if-new [item items]
  (if (member? item items)
    items
    (cons item items)))

; The global names that the instructions refer to, listed once each.
(defn globals-in [instructions found]
  (if (empty? instructions)
    found
    (let [instruction (first instructions)
          operand     (second (rest instruction))]
      (globals-in (rest instructions)
                  (if (global? operand)
                    (add-if-new operand found)
                    found)))))

; The names of the primitives, and what the runtime calls their values.
(def primitives
  '((+ add_value)
    (- subtract_value)
    (* multiply_value)
    (quot quotient_value)
    (rem remainder_value)
    (bit-and bit_and_value)
    (bit-or bit_or_value)
    (bit-shift-left shift_left_value)
    (bit-shift-right shift_right_value)
    (< is_less_value)
    (= equal_value)
    (cons cons_value)
    (first first_value)
    (rest rest_value)
    (list make_list_value)
    (concat concat_value)
    (empty? is_empty_value)
    (seq? is_list_value)
    (symbol? is_symbol_value)
    (integer? is_integer_value)
    (symbol-to-characters symbol_to_characters_value)
    (characters-to-symbol characters_to_symbol_value)
    (write-character write_character_value)
    (read-character read_character_value)
    (new-label new_label_value)))

; 32 marks a name that has no value yet.
(defn starting-value [name]
  (let [entry (look-up name primitives)]
    (if entry
      (second entry)
      32)))

; One word of memory for each name.
(defn define-globals [globals]
  (if (empty? globals)
    '()
    (let [global (first globals)]
      (concat (list (list 'label global)
                    (list '.word (starting-value (second global))))
              (define-globals (rest globals))))))

(defn compile-program [expressions]
  (let [instructions (compile-each expressions top-level)]
    (concat
      '((.globl program)
        (label program))
      instructions
      (if (empty? expressions)
        '((j stop))
        '((j print_last_value)))
      ; The garbage collector needs to know where the global names are.
      '((.data)
        (.balign 4)
        (.globl globals_start)
        (.globl globals_end)
        (label globals_start))
      (define-globals (globals-in instructions '()))
      '((label globals_end)))))

(write-lines (compile-program (read-expressions (read-characters))))
