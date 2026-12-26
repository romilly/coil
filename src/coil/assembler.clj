; The COIL assembler. It reads the assembly that the COIL compiler writes, and
; writes machine code: 8 hexadecimal digits for each word of 32 bits.
;
; The formats of the instructions are in chapter 2 of the RISC-V manual,
; "RV32I Base Integer Instruction Set".

; Character codes
(def new-line 10)
(def space 32)
(def double-quote 34)
(def open-round 40)
(def close-round 41)
(def comma 44)
(def minus 45)
(def zero 48)
(def nine 57)
(def colon 58)
(def letter-a 97)

; Lists

(defn second [items]
  (first (rest items)))

(defn third [items]
  (second (rest items)))

(defn fourth [items]
  (third (rest items)))

(defn member? [item items]
  (cond
    (empty? items) false
    (= item (first items)) true
    true (member? item (rest items))))

; Add the items to the front of the others, one at a time. This turns them
; round.
(defn turn-onto [others items]
  (if (empty? items)
    others
    (turn-onto (cons (first items) others) (rest items))))

(defn turn-round [items]
  (turn-onto '() items))

; Stop the assembler, because it cannot handle its input. Taking the first item
; of a symbol is an error, and the symbol says what went wrong.
(defn fail [reason]
  (first reason))

(defn last-item [items]
  (if (empty? (rest items))
    (first items)
    (last-item (rest items))))

(defn without-last [items]
  (if (empty? (rest items))
    '()
    (cons (first items) (without-last (rest items)))))

; Each item of a table is a list of a name and its value.
(defn find-value [name table]
  (cond
    (empty? table) (fail 'unknown-name)
    (= name (first (first table))) (second (first table))
    true (find-value name (rest table))))

; Reading
;
; The assembler reads one line at a time, and splits it into words. A function
; that reads part of a line returns a list of two items: what it read, and the
; characters that remain.

; The result is nil at the end of the input. The characters of the line so far
; are in reverse order, because it is quicker to add to the front of a list.
(defn read-line-after [characters]
  (let [code (read-character)]
    (cond
      (= code new-line) (turn-round characters)
      code (read-line-after (cons code characters))
      true nil)))

(defn read-next-line []
  (read-line-after '()))

(def separators
  (list space comma open-round close-round))

(defn separator? [code]
  (member? code separators))

(defn double-quote? [code]
  (= code double-quote))

(defn not-digit? [code]
  (if (< code zero)
    true
    (< nine code)))

(defn read-until [ends? characters]
  (cond
    (empty? characters) (list '() '())
    (ends? (first characters)) (list '() characters)
    true (let [others (read-until ends? (rest characters))]
           (list (cons (first characters) (first others))
                 (second others)))))

; This builds the negative of the number, because the smallest integer has no
; positive counterpart.
(defn digits-to-negative [digits number]
  (if (empty? digits)
    number
    (digits-to-negative (rest digits)
                        (- (* 10 number) (- (first digits) zero)))))

; The compiler writes *2+1 after a number to mean the word for that integer.
(def tag-mark '(42 50 43 49))

(defn number-value [number mark]
  (cond
    (empty? mark) number
    (= mark tag-mark) (list 'tagged number)
    true (fail 'malformed-number)))

(defn read-number [word]
  (if (= (first word) minus)
    (let [result (read-until not-digit? (rest word))]
      (number-value (digits-to-negative (first result) 0) (second result)))
    (let [result (read-until not-digit? word)]
      (number-value (- (digits-to-negative (first result) 0)) (second result)))))

(defn word-value [word]
  (cond
    (= (first word) minus) (read-number word)
    (not-digit? (first word)) (characters-to-symbol word)
    true (read-number word)))

; For example, the words of   lw a0,4(sp)   are   (lw a0 4 sp)
; Quotes go around the names that could contain a separator.
(defn split-line [line]
  (cond
    (empty? line) '()
    (separator? (first line)) (split-line (rest line))

    (double-quote? (first line))
    (let [result (read-until double-quote? (rest line))]
      (cons (characters-to-symbol (first result))
            (split-line (rest (second result)))))

    true
    (let [result (read-until separator? line)]
      (cons (word-value (first result))
            (split-line (second result))))))

; A label is alone on its line, and has a colon after it.
(defn label-line? [line]
  (= (last-item line) colon))

(defn label-in [line]
  (first (split-line (without-last line))))

; Making machine code
;
; A COIL integer is too small for a whole word, so each word is a list of its
; upper and lower 16 bits.

(def registers
  '((zero 0) (ra 1) (sp 2)
    (t0 5) (t1 6) (t2 7) (s0 8) (s1 9)
    (a0 10) (a1 11) (a2 12) (a3 13) (a4 14) (a5 15) (a6 16) (a7 17)
    (s2 18) (s3 19) (s4 20) (s5 21) (s6 22) (s7 23) (s8 24) (s9 25)
    (s10 26) (s11 27) (t3 28) (t4 29) (t5 30) (t6 31)))

(defn register-number [name]
  (find-value name registers))

; The lowest 7 bits of an instruction say what kind it is.
(def load-code 3)
(def calculate-code 19)
(def add-to-address-code 23)
(def store-code 35)
(def load-upper-code 55)
(def branch-code 99)
(def jump-to-register-code 103)
(def jump-code 111)

; Check that a signed number fits in this many bits. If it does, the bits above
; them are all copies of the sign.
(defn check-size [number size]
  (if (member? (bit-shift-right number (- size 1)) '(0 -1))
    number
    (fail 'number-too-large)))

; Most instructions have a field of 12 bits, two registers, and a field of 3
; bits that says which operation to do.
(defn short-format [top-12-bits source operation target code]
  (list
    (bit-or (bit-shift-left (bit-and top-12-bits 4095) 4)
            (bit-shift-right source 1))
    (bit-or (bit-shift-left (bit-and source 1) 15)
            (bit-shift-left operation 12)
            (bit-shift-left target 7)
            code)))

; The others have a field of 20 bits and one register.
(defn long-format [top-20-bits target code]
  (list
    (bit-and (bit-shift-right top-20-bits 4) 65535)
    (bit-or (bit-shift-left (bit-and top-20-bits 15) 12)
            (bit-shift-left target 7)
            code)))

(defn add-number [target source number]
  (short-format (check-size number 12) source 0 target calculate-code))

(defn and-number [target source number]
  (short-format (check-size number 12) source 7 target calculate-code))

(defn load-word [target offset source]
  (short-format (check-size offset 12) source 2 target load-code))

; A store has no target, so the lowest 5 bits of the offset go there instead.
(defn store-word [value offset address]
  (let [offset (check-size offset 12)]
    (short-format (bit-or (bit-shift-left (bit-shift-right offset 5) 5) value)
                  address
                  2
                  (bit-and offset 31)
                  store-code)))

(defn jump-to-register [target source offset]
  (short-format offset source 0 target jump-to-register-code))

; A larger number is loaded in two steps: its upper 20 bits, then its lower 12.
; The second step adds a signed number. If that is negative, the first step
; must load 1 more, and adding 2048 before shifting does that.

(defn upper-20-bits [number]
  (bit-shift-right (+ number 2048) 12))

(defn lower-12-bits [number]
  (- number (bit-shift-left (upper-20-bits number) 12)))

; Load the word for a COIL integer, which is twice the integer plus 1. That may
; not fit in a COIL integer itself, so work with the integer, which has one bit
; fewer below the upper 20. The upper part shifts in two steps, because adding
; 1024 first could overflow.
(defn load-tagged [target number]
  (if (< -1025 number 1024)
    (list (add-number target 0 (+ (* 2 number) 1)))
    (let [upper (bit-shift-right (+ (bit-shift-right number 10) 1) 1)
          half  (- number (bit-shift-left upper 11))]
      (list
        (long-format upper target load-upper-code)
        (add-number target target (+ (* 2 half) 1))))))

(defn load-number [target number]
  (if (integer? number)
    (list (add-number target 0 number))
    (load-tagged target (second number))))

(defn number-to-word [number]
  (list (bit-and (bit-shift-right number 16) 65535)
        (bit-and number 65535)))

; Return the list of words for an instruction that does not refer to a label.
(defn encode [instruction]
  (let [operation (first instruction)
        one       (second instruction)
        two       (third instruction)
        three     (fourth instruction)]
    (cond
      (= operation 'addi)
      (list (add-number (register-number one) (register-number two) three))

      (= operation 'andi)
      (list (and-number (register-number one) (register-number two) three))

      (= operation 'mv)
      (list (add-number (register-number one) (register-number two) 0))

      (= operation 'li)
      (load-number (register-number one) two)

      (= operation 'lw)
      (list (load-word (register-number one) two (register-number three)))

      (= operation 'sw)
      (list (store-word (register-number one) two (register-number three)))

      (= operation 'ret)
      (list (jump-to-register 0 1 0))

      true
      (fail 'unknown-instruction))))

; Referring to labels
;
; A jump, a branch or a call gives the distance to a label from its own address.

; Take some bits out of a number. The lowest bit of a number is bit 0.
(defn bits-of [number lowest-bit size]
  (bit-and (bit-shift-right number lowest-bit)
           (- (bit-shift-left 1 size) 1)))

; The distance is always even, so bit 0 is left out. The manual explains the
; order of the others, which makes the processor simpler.
(defn branch-if-equal [left right distance]
  (let [distance (check-size distance 13)]
    (short-format (bit-or (bit-shift-left (bits-of distance 12 1) 11)
                          (bit-shift-left (bits-of distance 5 6) 5)
                          right)
                  left
                  0
                  (bit-or (bit-shift-left (bits-of distance 1 4) 1)
                          (bits-of distance 11 1))
                  branch-code)))

(defn jump [distance]
  (let [distance (check-size distance 21)]
    (long-format (bit-or (bit-shift-left (bits-of distance 20 1) 19)
                         (bit-shift-left (bits-of distance 1 10) 9)
                         (bit-shift-left (bits-of distance 11 1) 8)
                         (bits-of distance 12 8))
                 0
                 jump-code)))

; Put an address that is this far away into a register.
(defn load-address [target distance]
  (list
    (long-format (upper-20-bits distance) target add-to-address-code)
    (add-number target target (lower-12-bits distance))))

; A call leaves the return address in the register ra, which is number 1.
(defn call [distance]
  (list
    (long-format (upper-20-bits distance) 1 add-to-address-code)
    (jump-to-register 1 1 (lower-12-bits distance))))

(def referring-operations '(call la j beqz .word))

(defn refers? [instruction]
  (member? (first instruction) referring-operations))

(defn value-of [operand labels]
  (if (symbol? operand)
    (find-value operand labels)
    operand))

; Return the list of words for an instruction that refers to a label.
(defn encode-reference [instruction address labels]
  (let [operation (first instruction)
        one       (second instruction)
        two       (third instruction)]
    (cond
      (= operation 'call)
      (call (- (find-value one labels) address))

      (= operation 'la)
      (load-address (register-number one) (- (find-value two labels) address))

      (= operation 'j)
      (list (jump (- (find-value one labels) address)))

      (= operation 'beqz)
      (list (branch-if-equal (register-number one)
                             0
                             (- (find-value two labels) address)))

      true
      (list (number-to-word (value-of one labels))))))

; Writing

(defn write-digit [digit]
  (write-character
    (if (< digit 10)
      (+ zero digit)
      (+ letter-a (- digit 10)))))

(defn write-half [half]
  (write-digit (bit-shift-right half 12))
  (write-digit (bit-and (bit-shift-right half 8) 15))
  (write-digit (bit-and (bit-shift-right half 4) 15))
  (write-digit (bit-and half 15)))

(defn write-words [words]
  (if (empty? words)
    nil
    (let [word (first words)]
      (write-half (first word))
      (write-half (second word))
      (write-character new-line)
      (write-words (rest words)))))

; The two passes
;
; The first pass turns each line into a list of items. An item is either a word
; of machine code, or an instruction that refers to a label. Those have to wait
; until every label has an address. Items take up much less memory than text.

(defn word? [item]
  (integer? (first item)))

; The number of bytes that an item will take up.
(defn size-of [item]
  (if (member? (first item) '(call la))
    8
    4))

(defn total-size [items total]
  (if (empty? items)
    total
    (total-size (rest items) (+ total (size-of (first items))))))

; These lines tell the GNU assembler things that this one does not need to know.
(def ignored-operations '(.globl .data .balign))

(defn items-in [instruction]
  (cond
    (refers? instruction) (list instruction)
    (member? (first instruction) ignored-operations) '()
    true (encode instruction)))

(defn write-items [items address labels]
  (if (empty? items)
    nil
    (let [item (first items)]
      (write-words (if (word? item)
                     (list item)
                     (encode-reference item address labels)))
      (write-items (rest items) (+ address (size-of item)) labels))))

; Both lists are built in reverse, because it is quicker to add to the front.
; Turning the labels round also puts the runtime's names first, which makes the
; most common names the quickest to find.
(defn assemble-from [start address items labels]
  (let [line (read-next-line)]
    (cond
      (= line nil)
      (write-items (turn-round items) start (turn-round labels))

      (label-line? line)
      (assemble-from start
                     address
                     items
                     (cons (list (label-in line) address) labels))

      true
      (let [instruction (split-line line)]
        (if (= (first instruction) '.equ)
          (assemble-from start address items (cons (rest instruction) labels))
          (let [new-items (items-in instruction)]
            (assemble-from start
                           (total-size new-items address)
                           (turn-onto items new-items)
                           labels)))))))

; The first line of the input is the address where the program will go.
(let [start (first (split-line (read-next-line)))]
  (assemble-from start start '() '()))
