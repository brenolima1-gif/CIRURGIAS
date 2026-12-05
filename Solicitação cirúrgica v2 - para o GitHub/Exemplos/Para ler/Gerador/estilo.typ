#set text(font: "Helvetica Neue", size: 10.5pt, lang: "pt")
#set page(paper: "a4", margin: (x: 2.2cm, y: 2cm), numbering: "1")
#set par(justify: true, leading: 0.65em)
#show heading.where(level: 1): it => block(below: 1em)[#text(size: 18pt, fill: rgb("#1f3b57"), weight: "bold", it.body)]
#show heading.where(level: 2): it => block(above: 1.6em, below: 0.8em, width: 100%, fill: rgb("#1f3b57"), inset: 7pt, radius: 3pt)[#text(fill: white, size: 12pt, weight: "bold", it.body)]
#show heading.where(level: 3): it => block(above: 1.2em, below: 0.6em)[#text(size: 12pt, fill: rgb("#1f3b57"), weight: "bold", it.body)]
#show heading.where(level: 4): it => block(above: 1em, below: 0.4em)[#text(size: 10.5pt, weight: "bold", upper(it.body))]
#show regex("\[A CONFIRMAR[^\]]*\]"): it => highlight(fill: rgb("#fff176"), it)
#show regex("⚠ a conferir"): it => highlight(fill: rgb("#ffe0b2"), it)
#set table(stroke: 0.5pt + rgb("#9aa5b1"), inset: 5pt)
#show table: set text(size: 9pt)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false)
#show table: set align(left)
#set table(align: left)
