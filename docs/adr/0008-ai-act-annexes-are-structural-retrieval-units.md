# AI Act annexes are structural retrieval units

Manual inspection of the English and French AI Act PDFs confirmed that the regulation contains 113 numbered articles followed by 13 named annexes. The annexes contain substantive and independently citable material, such as lists, technical information, and criteria. Treating them as page ranges would produce unstable locators, while excluding them would make part of the bounded Corpus unavailable to retrieval.

We retain one Retrieval Unit per legal article, identified as `ai-act#art-1` through `ai-act#art-113`. We additionally treat each annex as a structural Retrieval Unit, identified as `ai-act#annex-i` through `ai-act#annex-xiii`. English and French variants share the same language-independent locator. This refines ADR-0004 without introducing fixed-size chunking.

Consequences: the future corpus loader must recognize article and annex headings, normalize French `Article premier` to `art-1`, and distinguish real headings from textual references. The Seed Evaluation Set may cite an annex directly when its required evidence is located there.