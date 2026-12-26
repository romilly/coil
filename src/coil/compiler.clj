; The COIL compiler. It reads a program and writes RISC-V assembly.

; Character codes
(def new-line 10)
(def space 32)
(def plus 43)
(def comma 44)
(def minus 45)
(def zero 48)
(def nine 57)
(def colon 58)
(def semicolon 59)

; Reading
;
; A function that reads part of the program returns a list of two items:
; what it read, and the characters that remain.

(defn remaining [result]
  (first (rest result)))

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

(defn ends-word? [code]
  (cond
    (space? code) true
    true (= code semicolon)))

(defn read-word [characters]
  (cond
    (empty? characters) (list '() characters)
    (ends-word? (first characters)) (list '() characters)
    true (let [others (read-word (rest characters))]
           (list (cons (first characters) (first others))
                 (remaining others)))))

; This builds the negative of the number, because the smallest integer has no
; positive counterpart.
(defn add-digits [number digits]
  (if (empty? digits)
    number
    (let [digit (- (first digits) zero)]
      (add-digits (- (* 10 number) digit) (rest digits)))))

(defn word-to-integer [word]
  (cond
    (= (first word) minus) (add-digits 0 (rest word))
    (= (first word) plus) (- (add-digits 0 (rest word)))
    true (- (add-digits 0 word))))

(defn read-expression [characters]
  (let [word (read-word characters)]
    (list (word-to-integer (first word)) (remaining word))))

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

(defn write-operands [operands separator]
  (if (empty? operands)
    nil
    (do
      (write-character separator)
      (write-symbol (first operands))
      (write-operands (rest operands) comma))))

(defn write-instruction [instruction]
  (write-symbol (first instruction))
  (write-operands (rest instruction) space))

(defn write-label [name]
  (write-symbol name)
  (write-character colon))

(defn write-line [line]
  (if (= (first line) 'label)
    (write-label (first (rest line)))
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

; This too works on the negative of the number.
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

; The assembler works out the tagged form: twice the number, plus 1.
(defn compile-integer [number]
  (let [tagged (concat (integer-to-characters number)
                       (symbol-to-characters '*2+1))]
    (list (list 'li 'a0 (characters-to-symbol tagged)))))

(defn compile-expression [expression]
  (compile-integer expression))

(defn compile-each [expressions]
  (if (empty? expressions)
    '()
    (concat (compile-expression (first expressions))
            (compile-each (rest expressions)))))

(defn compile-program [expressions]
  (concat
    '((.globl program)
      (label program))
    (compile-each expressions)
    (if (empty? expressions)
      '((j stop))
      '((j print_last_value)))))

(write-lines (compile-program (read-expressions (read-characters))))
