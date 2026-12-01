# Official course learning outcomes

One file per course, `csNNN.tex` (or `engr103.tex`, `ai…`), holding that course's outcomes from the EECS course
outcomes list (the ABET Course Data Collection Tool, eecs.engineering.oregonstate.edu/education/abet, ONID login),
one `\item` per outcome, with optional ABET student-outcome tags:

```latex
\item Model a data set with an ER diagram and derive a relational schema from it.\abet{1, 2}
```

A syllabus pulls them in with `\courseoutcomes{cs340}` in place of `\begin{outcomes} ... \end{outcomes}`; an
optional intro line goes in brackets: `\courseoutcomes[After this course you can:]{cs340}`. The HTML version
(`tohtml.py`) reads the same file. Keep the wording verbatim from the official list.
