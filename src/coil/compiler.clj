; The COIL compiler. It reads a program and writes RISC-V assembly.
; So far, the program must be a single integer.

; Character codes
(def new-line 10)
(def space 32)
(def comma 44)
(def colon 58)

; Reading

(defn read-characters []
  (let [code (read-character)]
    (if code
      (cons code (read-characters))
      '())))

; Compiling. The result of any expression is left in a0.

; The assembler works out the tagged form of an integer: twice the number, plus 1.
(defn compile-integer [digits]
  (let [tagged (concat digits (symbol-to-characters '*2+1))]
    (list (list 'li 'a0 (characters-to-symbol tagged)))))

(defn compile-program [digits]
  (concat
    '((.globl program)
      (label program))
    (compile-integer digits)
    '((ret))))

; Writing

(defn write-characters [codes]
  (if (empty? codes)
    nil
    (let [code (first codes)]
      (write-character code)
      (write-characters (rest codes)))))

(defn write-symbol [name]
  (write-characters (symbol-to-characters name)))

(defn write-operands [operands separator]
  (if (empty? operands)
    nil
    (let [operand (first operands)]
      (write-character separator)
      (write-symbol operand)
      (write-operands (rest operands) comma))))

(defn write-label [name]
  (write-symbol name)
  (write-character colon))

(defn write-instruction [instruction]
  (write-symbol (first instruction))
  (write-operands (rest instruction) space))

(defn write-line [line]
  (if (= (first line) 'label)
    (write-label (first (rest line)))
    (write-instruction line))
  (write-character new-line))

(defn write-lines [lines]
  (if (empty? lines)
    nil
    (let [line (first lines)]
      (write-line line)
      (write-lines (rest lines)))))

(write-lines (compile-program (read-characters)))
