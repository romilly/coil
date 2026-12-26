; The COIL printer. The runtime runs this program after one that has not written
; anything itself. The value of this program is a function, which the runtime
; then calls with the value to print.

; Character codes
(def space 32)
(def open-round 40)
(def close-round 41)
(def minus 45)
(def zero 48)

; The characters of the words for values that are not symbols.
(def nil-text '(110 105 108))
(def true-text '(116 114 117 101))
(def false-text '(102 97 108 115 101))

(defn write-characters [characters]
  (if (empty? characters)
    nil
    (do
      (write-character (first characters))
      (write-characters (rest characters)))))

(defn write-symbol [symbol]
  (write-characters (symbol-to-characters symbol)))

; The number must not be positive. The smallest integer has no positive
; counterpart, so it is simpler to work with negative numbers.
(defn write-digits [number]
  (if (< number -9)
    (write-digits (quot number 10))
    nil)
  (write-character (- zero (rem number 10))))

(defn write-integer [number]
  (if (< number 0)
    (do
      (write-character minus)
      (write-digits number))
    (write-digits (- number))))

(declare write-value)

(defn write-other-items [items]
  (if (empty? items)
    nil
    (do
      (write-character space)
      (write-value (first items))
      (write-other-items (rest items)))))

(defn write-items [items]
  (if (empty? items)
    nil
    (do
      (write-value (first items))
      (write-other-items (rest items)))))

(defn write-list [items]
  (write-character open-round)
  (write-items items)
  (write-character close-round))

(defn write-value [value]
  (cond
    (integer? value) (write-integer value)
    (symbol? value) (write-symbol value)
    (seq? value) (write-list value)
    (= value nil) (write-characters nil-text)
    (= value true) (write-characters true-text)
    (= value false) (write-characters false-text)
    true (write-symbol '<function>)))

write-value
