; Reads programs from standard input, one JSON string on each line.
; Prints the result of each one in the same form, using COIL's names for
; errors and functions.

(defn text-of [value]
  (cond
    (fn? value) "<function>"
    ; Force lazy lists here, so that any mistake in them is caught below.
    (seq? value) (pr-str (doall value))
    true (pr-str value)))

(defn run-program [source]
  ; A new namespace stops one program from seeing the names of another.
  (binding [*ns* (create-ns (gensym "program"))]
    (refer-clojure)
    (try
      (text-of (load-string source))
      (catch Throwable _ "error"))))

(doseq [line (line-seq (java.io.BufferedReader. *in*))]
  (prn (run-program (read-string line))))
