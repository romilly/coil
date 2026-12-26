; Reads from standard input. Each line is a JSON list of a program and its input.
; Prints the output of each one as a JSON string, using COIL's names for
; errors and functions.

; COIL's own primitives, which Clojure does not have.
(ns coil)

(defn read-character []
  (let [code (.read *in*)]
    (if (= code -1) nil code)))

(defn write-character [code]
  (.write *out* (int code)))

(defn symbol-to-characters [a-symbol]
  (if (symbol? a-symbol)
    (map int (name a-symbol))
    (throw (IllegalArgumentException. "Not a symbol"))))

(defn characters-to-symbol [codes]
  (symbol (apply str (map char codes))))

(def label-count (atom 0))

(defn new-label []
  (symbol (str "L" (swap! label-count inc))))

(ns user)

(refer 'coil :only '[label-count])

(defn text-of [value]
  (cond
    (fn? value) "<function>"
    ; Force lazy lists here, so that any mistake in them is caught below.
    (seq? value) (pr-str (doall value))
    true (pr-str value)))

(defn run-program [[source input-text]]
  (let [written (java.io.StringWriter.)]
    ; A new namespace stops one program from seeing the names of another.
    (binding [*ns*  (create-ns (gensym "program"))
              *in*  (java.io.StringReader. input-text)
              *out* written]
      (refer-clojure)
      (refer 'coil)
      (reset! label-count 0)
      (try
        (let [last-value (text-of (load-string source))]
          (if (= "" (str written)) last-value (str written)))
        (catch Throwable _ (str written "error"))))))

(doseq [line (line-seq (java.io.BufferedReader. *in*))]
  (prn (run-program (read-string line))))
