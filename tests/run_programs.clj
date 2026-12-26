; Reads programs from standard input, one JSON string on each line.
; Prints the output of each one in the same form, using COIL's names for
; errors and functions.

; COIL's own primitives, which Clojure does not have.
(ns coil)

(defn write-character [code]
  (.write *out* (int code)))

(ns user)

(defn text-of [value]
  (cond
    (fn? value) "<function>"
    ; Force lazy lists here, so that any mistake in them is caught below.
    (seq? value) (pr-str (doall value))
    true (pr-str value)))

(defn run-program [source]
  (let [written (java.io.StringWriter.)]
    ; A new namespace stops one program from seeing the names of another.
    (binding [*ns*  (create-ns (gensym "program"))
              *out* written]
      (refer-clojure)
      (refer 'coil)
      (try
        (let [last-value (text-of (load-string source))]
          (if (= "" (str written)) last-value (str written)))
        (catch Throwable _ (str written "error"))))))

(doseq [line (line-seq (java.io.BufferedReader. *in*))]
  (prn (run-program (read-string line))))
