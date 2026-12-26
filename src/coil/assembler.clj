; The COIL assembler. It reads assembly, such as the COIL compiler writes, and
; writes machine code: 8 hexadecimal digits for each word of 32 bits. After that
; come the names that the assembly shares, with their values.
;
; The formats of the instructions are in chapter 2 of the RISC-V manual,
; "RV32I Base Integer Instruction Set". Its last chapter lists the code numbers.

; Character codes
(def new-line 10)
(def space 32)
(def double-quote 34)
(def number-sign 35)
(def open-round 40)
(def close-round 41)
(def comma 44)
(def minus 45)
(def zero 48)
(def nine 57)
(def colon 58)
(def letter-a 97)
(def letter-f 102)
(def letter-x 120)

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

; Each entry in a table is a list that begins with a name. The result is nil if
; the name is not there.
(defn find-entry [name table]
  (cond
    (empty? table) nil
    (= name (first (first table))) (first table)
    true (find-entry name (rest table))))

(defn find-value [name table]
  (let [entry (find-entry name table)]
    (if entry
      (second entry)
      (fail 'unknown-name))))

; Numbers
;
; An instruction has 32 bits, but a COIL integer has only 31. So a word is a
; list of two integers: its upper 16 bits, and its lower 16 bits. A number is
; an integer if it fits, and a word if it does not.

; The lower part may be negative, or have more than 16 bits. If so, this
; carries from it to the upper part.
(defn make-word [upper lower]
  (list (bit-and (+ upper (bit-shift-right lower 16)) 65535)
        (bit-and lower 65535)))

(defn number-to-word [number]
  (if (integer? number)
    (make-word (bit-shift-right number 16) (bit-and number 65535))
    number))

; The number fits in an integer if its top two bits are the same.
(defn word-to-number [word]
  (let [upper        (first word)
        top-two-bits (bit-shift-right upper 14)]
    (cond
      (= top-two-bits 0) (+ (bit-shift-left upper 16) (second word))
      (= top-two-bits 3) (+ (bit-shift-left (- upper 65536) 16) (second word))
      true word)))

(defn add-numbers [number other]
  (let [left  (number-to-word number)
        right (number-to-word other)]
    (word-to-number (make-word (+ (first left) (first right))
                               (+ (second left) (second right))))))

(defn negate [number]
  (let [word (number-to-word number)]
    (word-to-number (make-word (- (first word)) (- (second word))))))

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

; A name or a number ends at one of these.
(defn ends-word? [code]
  (if (= code colon)
    true
    (separator? code)))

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

(defn not-hexadecimal-digit? [code]
  (cond
    (< code zero) true
    (< nine code letter-a) true
    true (< letter-f code)))

(defn digit-value [code]
  (if (< nine code)
    (+ 10 (- code letter-a))
    (- code zero)))

(defn digits-to-word [digits base word]
  (if (empty? digits)
    word
    (let [lower (+ (* base (second word)) (digit-value (first digits)))
          upper (+ (* base (first word)) (bit-shift-right lower 16))]
      (if (< upper 65536)
        (digits-to-word (rest digits) base (make-word upper (bit-and lower 65535)))
        (fail 'number-too-large)))))

(defn read-digits [ends? base characters]
  (let [result (read-until ends? characters)]
    (list (word-to-number (digits-to-word (first result) base '(0 0)))
          (second result))))

; Hexadecimal numbers begin with 0x.
(defn read-unsigned [characters]
  (if (= (second characters) letter-x)
    (read-digits not-hexadecimal-digit? 16 (rest (rest characters)))
    (read-digits not-digit? 10 characters)))

; The compiler writes *2+1 after a number to mean the word for that integer.
(def tag-mark '(42 50 43 49))

(defn apply-mark [number mark]
  (cond
    (empty? mark) number
    (= mark tag-mark) (add-numbers (add-numbers number number) 1)
    true (fail 'malformed-number)))

(defn read-number [characters]
  (if (= (first characters) minus)
    (let [result (read-unsigned (rest characters))]
      (apply-mark (negate (first result)) (second result)))
    (let [result (read-unsigned characters)]
      (apply-mark (first result) (second result)))))

; A minus sign on its own is part of a sum.
(defn number-text? [characters]
  (cond
    (= characters (list minus)) false
    (= (first characters) minus) true
    (not-digit? (first characters)) false
    true true))

(defn word-value [characters]
  (if (number-text? characters)
    (read-number characters)
    (characters-to-symbol characters)))

; The colon after a label becomes this symbol.
(def label-mark (characters-to-symbol (list colon)))

; For example, the words of   lw a0,4(sp)   are   (lw a0 4 sp)
; Quotes go around the names that could contain a separator. A number sign
; starts a comment, which goes on to the end of the line.
(defn split-line [line]
  (cond
    (empty? line) '()
    (separator? (first line)) (split-line (rest line))
    (= (first line) number-sign) '()
    (= (first line) colon) (cons label-mark (split-line (rest line)))

    (double-quote? (first line))
    (let [result (read-until double-quote? (rest line))]
      (cons (characters-to-symbol (first result))
            (split-line (rest (second result)))))

    true
    (let [result (read-until ends-word? line)]
      (cons (word-value (first result))
            (split-line (second result))))))

; Sums
;
; An operand can be a sum, such as   RESETS + 4   with spaces around the sign.
; Its form here is a list, such as   (+ RESETS 4)

(def signs '(+ -))

(defn join-sums [items]
  (cond
    (empty? (rest items)) items

    (member? (second items) signs)
    (join-sums (cons (list (second items) (first items) (third items))
                     (rest (rest (rest items)))))

    true
    (cons (first items) (join-sums (rest items)))))

; The names are a table of the values of constants and labels.
(defn value-of [operand names]
  (cond
    (integer? operand) operand
    (symbol? operand) (find-value operand names)
    (integer? (first operand)) operand  ; a number that needs a whole word

    true
    (let [left  (value-of (second operand) names)
          right (value-of (third operand) names)]
      (add-numbers left (if (= (first operand) (first signs))
                          right
                          (negate right))))))

; Fields
;
; An instruction is made of fields, each a few bits long.

(def registers
  '((zero 0) (ra 1) (sp 2)
    (t0 5) (t1 6) (t2 7) (s0 8) (s1 9)
    (a0 10) (a1 11) (a2 12) (a3 13) (a4 14) (a5 15) (a6 16) (a7 17)
    (s2 18) (s3 19) (s4 20) (s5 21) (s6 22) (s7 23) (s8 24) (s9 25)
    (s10 26) (s11 27) (t3 28) (t4 29) (t5 30) (t6 31)))

(defn register-number [name]
  (find-value name registers))

; Check that a signed number fits in this many bits. If it does, the bits above
; them are all copies of the sign.
(defn check-size [number size]
  (let [sign-bits (bit-shift-right number (- size 1))]
    (cond
      (= sign-bits 0) number
      (= sign-bits -1) number
      true (fail 'number-too-large))))

; Take some bits out of a number. The lowest bit of a number is bit 0.
(defn bits-of [number lowest-bit size]
  (bit-and (bit-shift-right number lowest-bit)
           (- (bit-shift-left 1 size) 1)))

; Most instructions have a field of 12 bits, two registers, and a field of 3
; bits that says which operation to do. The lowest 7 bits say what kind of
; instruction it is.
(defn short-word [top-12-bits source operation target kind]
  (list
    (bit-or (bit-shift-left (bit-and top-12-bits 4095) 4)
            (bit-shift-right source 1))
    (bit-or (bit-shift-left (bit-and source 1) 15)
            (bit-shift-left operation 12)
            (bit-shift-left target 7)
            kind)))

; The others have a field of 20 bits and one register.
(defn long-word [top-20-bits target kind]
  (list
    (bit-and (bit-shift-right top-20-bits 4) 65535)
    (bit-or (bit-shift-left (bit-and top-20-bits 15) 12)
            (bit-shift-left target 7)
            kind)))

; Formats
;
; There is a function for each way of laying out an instruction. Its arguments
; are the code numbers from the table of instructions, the operands, the table
; of names, and the address of the instruction. The result is a list of words.

; For example,   sub a0,a1,a2
(defn three-registers [codes operands names address]
  (list (short-word (bit-or (third codes)
                            (register-number (third operands)))
                    (register-number (second operands))
                    (second codes)
                    (register-number (first operands))
                    (first codes))))

; For example,   addi a0,a1,4
(defn with-number [codes operands names address]
  (list (short-word (check-size (value-of (third operands) names) 12)
                    (register-number (second operands))
                    (second codes)
                    (register-number (first operands))
                    (first codes))))

(defn check-shift [amount]
  (if (< -1 amount 32)
    amount
    (fail 'number-too-large)))

; For example,   slli a0,a1,4
(defn with-shift [codes operands names address]
  (list (short-word (bit-or (third codes)
                            (check-shift (value-of (third operands) names)))
                    (register-number (second operands))
                    (second codes)
                    (register-number (first operands))
                    (first codes))))

; For example,   lw a0,4(sp)
(defn with-place [codes operands names address]
  (list (short-word (check-size (value-of (second operands) names) 12)
                    (register-number (third operands))
                    (second codes)
                    (register-number (first operands))
                    (first codes))))

; For example,   sw a0,4(sp)   A store has no target, so the lowest 5 bits of
; the offset go there instead.
(defn store [codes operands names address]
  (let [offset (check-size (value-of (second operands) names) 12)]
    (list (short-word (bit-or (bit-shift-left (bit-shift-right offset 5) 5)
                              (register-number (first operands)))
                      (register-number (third operands))
                      (second codes)
                      (bit-and offset 31)
                      (first codes)))))

; These have no operands, so the table holds the whole of the top field.
(defn fixed [codes operands names address]
  (list (short-word (second codes) 0 0 0 (first codes))))

; A larger number is loaded in two steps: its upper 20 bits, then its lower 12.
; The second step adds a signed number. If that is negative, the first step
; must load 1 more, and adding 2048 before shifting does that.

(def calculate-kind 19)
(def add-to-address-kind 23)
(def load-upper-kind 55)
(def jump-to-register-kind 103)

(defn upper-20-bits [number]
  (bit-shift-right (+ number 2048) 12))

(defn lower-12-bits [number]
  (- number (bit-shift-left (upper-20-bits number) 12)))

(defn add-number [target source number]
  (short-word number source 0 target calculate-kind))

; For example,   li a0,5   If either step would do nothing, it is left out.
(defn load-number [codes operands names address]
  (let [target (register-number (first operands))
        word   (number-to-word (value-of (second operands) names))
        lower  (lower-12-bits (second word))
        upper  (bit-and (+ (bit-shift-left (first word) 4)
                           (upper-20-bits (second word)))
                        1048575)]
    (cond
      (= upper 0) (list (add-number target 0 lower))
      (= lower 0) (list (long-word upper target load-upper-kind))
      true (list (long-word upper target load-upper-kind)
                 (add-number target target lower)))))

; The rest refer to a label. A jump, a branch or a call gives the distance to
; it from its own address.

(defn distance-to [label names address]
  (- (value-of label names) address))

; For example,   beq a0,a1,L1   The distance is always even, so bit 0 is left
; out. The manual explains the order of the others, which makes the processor
; simpler.
(defn branch [codes operands names address]
  (let [distance (check-size (distance-to (third operands) names address) 13)]
    (list (short-word (bit-or (bit-shift-left (bits-of distance 12 1) 11)
                              (bit-shift-left (bits-of distance 5 6) 5)
                              (register-number (second operands)))
                      (register-number (first operands))
                      (second codes)
                      (bit-or (bit-shift-left (bits-of distance 1 4) 1)
                              (bits-of distance 11 1))
                      (first codes)))))

; For example,   jal ra,L1
(defn jump [codes operands names address]
  (let [distance (check-size (distance-to (second operands) names address) 21)]
    (list (long-word (bit-or (bit-shift-left (bits-of distance 20 1) 19)
                             (bit-shift-left (bits-of distance 1 10) 9)
                             (bit-shift-left (bits-of distance 11 1) 8)
                             (bits-of distance 12 8))
                     (register-number (first operands))
                     (first codes)))))

; For example,   la a0,L1
(defn load-address [codes operands names address]
  (let [target   (register-number (first operands))
        distance (distance-to (second operands) names address)]
    (list (long-word (upper-20-bits distance) target add-to-address-kind)
          (add-number target target (lower-12-bits distance)))))

; For example,   call L1   This leaves the return address in ra, which is
; register 1.
(defn call [codes operands names address]
  (let [distance (distance-to (first operands) names address)]
    (list (long-word (upper-20-bits distance) 1 add-to-address-kind)
          (short-word (lower-12-bits distance) 1 0 1 jump-to-register-kind))))

; For example,   .word 5
(defn data [codes operands names address]
  (list (number-to-word (value-of (first operands) names))))

(defn nothing [codes operands names address]
  '())

; For example,   .balign 8   Every address is a multiple of 4, so this needs one
; instruction at most. The GNU assembler fills the gap with   addi zero,zero,0
(defn align [codes operands names address]
  (if (= (rem address (first operands)) 0)
    '()
    (list (short-word 0 0 0 0 calculate-kind))))

; Instructions
;
; Each entry has a name, a format, and the code numbers that the format needs.
; The first is the kind of instruction, and the second is the operation. Some
; formats also need the top 7 bits, which are given here as part of a field of
; 12 bits: 32 is the lowest of them, and 1024 is the next to highest. The
; instructions that the compiler uses most come first, to save time.

(def instructions
  (list
    (list 'addi with-number 19 0)
    (list 'lw with-place 3 2)
    (list 'sw store 35 2)
    (list 'li load-number)
    (list 'andi with-number 19 7)
    (list 'jalr with-place 103 0)
    (list 'lbu with-place 3 4)
    (list 'sb store 35 0)
    (list 'slli with-shift 19 1 0)
    (list 'srai with-shift 19 5 1024)
    (list 'add three-registers 51 0 0)
    (list 'sub three-registers 51 0 1024)
    (list 'sll three-registers 51 1 0)
    (list 'sra three-registers 51 5 1024)
    (list 'or three-registers 51 6 0)
    (list 'and three-registers 51 7 0)
    (list 'mul three-registers 51 0 32)
    (list 'div three-registers 51 4 32)
    (list 'rem three-registers 51 6 32)
    (list 'fence fixed 15 255)
    (list 'ebreak fixed 115 1)
    (list '.balign align)
    ; The GNU assembler needs this, but here the data simply follows the code.
    (list '.data nothing)))

; These refer to labels, so they have to wait until every label has an address.
; Every one of them takes up 4 bytes, except for la and call, which take up 8.
(def label-instructions
  (list
    (list 'call call)
    (list 'la load-address)
    (list 'jal jump 111)
    (list 'beq branch 99 0)
    (list 'bne branch 99 1)
    (list 'blt branch 99 4)
    (list 'bge branch 99 5)
    (list 'bltu branch 99 6)
    (list 'bgeu branch 99 7)
    (list '.word data)))

(def long-instructions '(call la))

; Some instructions are only another way to write one of those above. Each
; function here takes the operands, and returns what to use instead.
(def other-forms
  (list
    (list 'mv (fn [one two three] (list 'addi one two 0)))
    (list 'ret (fn [one two three] '(jalr zero 0 ra)))
    (list 'j (fn [one two three] (list 'jal 'zero one)))
    (list 'beqz (fn [one two three] (list 'beq one 'zero two)))
    (list 'bnez (fn [one two three] (list 'bne one 'zero two)))
    (list 'bgez (fn [one two three] (list 'bge one 'zero two)))
    (list 'bleu (fn [one two three] (list 'bgeu two one three)))
    (list 'neg (fn [one two three] (list 'sub one 'zero two)))
    (list 'jr (fn [one two three] (list 'jalr 'zero 0 one)))))

(defn use-real-form [instruction]
  (let [entry (find-entry (first instruction) other-forms)]
    (if entry
      ((second entry) (second instruction) (third instruction) (fourth instruction))
      instruction)))

; Return the list of words for an instruction, given its entry in the table.
(defn encode [entry operands names address]
  ((second entry) (rest (rest entry)) operands names address))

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

(defn write-characters [characters]
  (if (empty? characters)
    nil
    (do
      (write-character (first characters))
      (write-characters (rest characters)))))

(defn write-symbol [symbol]
  (write-characters (symbol-to-characters symbol)))

; The two passes
;
; The first pass turns each line into a list of items. An item is either a word
; of machine code, or an instruction that refers to a label, with its entry from
; the table in place of its name. Items take up much less memory than text.

(defn word? [item]
  (integer? (first item)))

; The number of bytes that an item will take up.
(defn size-of [item]
  (cond
    (word? item) 4
    (member? (first (first item)) long-instructions) 8
    true 4))

(defn total-size [items total]
  (if (empty? items)
    total
    (total-size (rest items) (+ total (size-of (first items))))))

(defn items-in [instruction names address]
  (let [entry (find-entry (first instruction) instructions)]
    (if entry
      (encode entry (rest instruction) names address)
      (let [label-entry (find-entry (first instruction) label-instructions)]
        (if label-entry
          (list (cons label-entry (rest instruction)))
          (fail 'unknown-instruction))))))

(defn write-items [items address names]
  (if (empty? items)
    nil
    (let [item (first items)]
      (write-words (if (word? item)
                     (list item)
                     (encode (first item) (rest item) names address)))
      (write-items (rest items) (+ address (size-of item)) names))))

; This gives a value to a name.
(def define-name '.equ)

; This shares a name with programs that are assembled later.
(def share-name '.global)

; Write a line for each shared name, such as   .equ stop,0x20000004   These
; lines can go in front of a later program, which can then use the names.
(defn write-shared-names [shared names]
  (if (empty? shared)
    nil
    (let [word (number-to-word (find-value (first shared) names))]
      (write-symbol define-name)
      (write-character space)
      (write-symbol (first shared))
      (write-character comma)
      (write-character zero)
      (write-character letter-x)
      (write-half (first word))
      (write-half (second word))
      (write-character new-line)
      (write-shared-names (rest shared) names))))

(defn write-program [start items names shared]
  (write-items items start names)
  (write-shared-names shared names))

; The lists are built in reverse, because it is quicker to add to the front.
; Turning the names round also puts the runtime's names first, which makes the
; most common names the quickest to find.
(defn assemble-from [start address items names shared]
  (let [line        (read-next-line)
        instruction (join-sums (split-line line))]
    (cond
      (= line nil)
      (write-program start
                     (turn-round items)
                     (turn-round names)
                     (turn-round shared))

      (empty? instruction)
      (assemble-from start address items names shared)

      ; What follows a label on the same line can only be a comment.
      (= (second instruction) label-mark)
      (assemble-from start
                     address
                     items
                     (cons (list (first instruction) address) names)
                     shared)

      (= (first instruction) define-name)
      (assemble-from start
                     address
                     items
                     (cons (list (second instruction)
                                 (value-of (third instruction) names))
                           names)
                     shared)

      (= (first instruction) share-name)
      (assemble-from start
                     address
                     items
                     names
                     (cons (second instruction) shared))

      true
      (let [new-items (items-in (use-real-form instruction) names address)]
        (assemble-from start
                       (total-size new-items address)
                       (turn-onto items new-items)
                       names
                       shared)))))

; The first line of the input is the address where the program will go.
(let [start (first (split-line (read-next-line)))]
  (assemble-from start start '() '() '()))
