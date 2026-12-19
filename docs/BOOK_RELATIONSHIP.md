# Relationship Between the Software and the Book

## 1. The book records, verified live

The storybook has one Zenodo concept DOI and (at the time of writing) two published versions. Both were retrieved from the Zenodo API (version 1.0 on 2026-11-24, version 1.1 on 2026-12-19).

| Field | Version 1.1 (latest, default citation) | Version 1.0 (retained) |
|---|---|---|
| Record | `https://zenodo.org/api/records/23896372` | `https://zenodo.org/api/records/23550876` |
| DOI | **10.5281/zenodo.23896372** | 10.5281/zenodo.23550876 |
| Concept DOI (all versions) | **10.5281/zenodo.23550875**, which resolves to version 1.1 | same |
| Publication date stated on the record | **2026-11-02** | 2026-10-22 |
| Record created on Zenodo | **2026-12-15** | before 2026-11-24 |
| File | one PDF, "Drosie, the fruit fly v3.pdf" (about 154 MB) | one PDF (about 26 MB) |
| Title / type / language | Drosie, the Fruit Fly / Book / English | same |
| Creator | Arzoo, Shahira, Texas Tech University, ORCID 0009-0009-8947-7828 | same |
| Contributor | Cavalcanti, Letícia (type "Other") | same |
| Licence / access | **CC BY-NC-ND 4.0** / open | same |
| Related identifier on the record | `https://drosiesworld.com/` *isSupplementedBy* | same |

**How the site uses them (PR #19):** general download and read links use the concept DOI, so they always open the latest edition. Formal citations use the version-specific DOI and metadata of version 1.1, and version 1.0 stays listed for readers who used it. All of this is generated from `tools/citation/metadata.json`.

**Publication date versus deposit date (manual verification).** Version 1.1's record states a publication date of 2026-11-02 but was created on Zenodo on 2026-12-15. Citations and metadata in this repository use the **publication date recorded on Zenodo**, as approved by the author. The difference is recorded as a manual-verification item in `tools/citation/metadata.json` and `tools/citation/VERIFICATION_CHECKLIST.md`; the author should confirm that 2026-11-02 is intended, and correct the Zenodo record if not.

The creator's ORCID is now used in `CITATION.cff` and `.zenodo.json` (supplied by the author and present on the Zenodo record).

## 2. Is the software "supplementary material"?

The book is a children's story. The software is an independent interactive platform with its own simulations, tests, teacher resources and release history. The two share a character, a brand and an author. The software:
- includes an online **reader for the book** and uses the book's illustrations (full edition) and lesson plans that follow its chapters, **but**
- contains substantial content that does not depend on the book (a genetics engine, a conference simulator, a safety academy, and so on).

So the software is best described as **a distinct scholarly output that references and builds on the book**, not as the book's appendix. The book record's own `isSupplementedBy` link to the website is a statement the author made about the book; it does not oblige the software record to use the reciprocal.

## 3. Relation options (DataCite / Zenodo vocabulary)

| Relation (software record to the book DOI) | Meaning | Fit |
|---|---|---|
| **references** (recommended) | The software cites or draws on the book as a source | Accurate and neutral: the reader displays the book, lessons follow it, but neither depends on the other for existence |
| isSupplementTo | The software is supplementary to the book | Overstates dependency; contradicts "distinct output" |
| isDerivedFrom | The software was derived from the book | Not accurate for most components |
| isCompiledBy / compiles | A compiled work | Not applicable |
| isDocumentedBy | The book documents the software | Not accurate |
| isRelatedTo (if offered by the current Zenodo form) | Generic relatedness | Safe fallback if `references` is not wanted; weaker information |
| requires | The software requires the book | Inaccurate: it runs without it (placeholder edition) |

**Recommendation:** on the software record, use **`references`** with resource type *Publication: Book* pointing to the latest verified version, `10.5281/zenodo.23896372` (version 1.1). This is what `.zenodo.json` contains. (The concept DOI `10.5281/zenodo.23550875` is the better choice for *links* because it never goes stale; the related identifier uses the version DOI so that it matches the site's default citation, and a validator in `tests/citation/` checks that.) The choice is the author's; the vocabulary offered in the Zenodo form should be checked at upload time, as it can change.

**Reciprocal link (optional, later):** once the software DOI exists, the book record could add **`isReferencedBy`** (or keep its existing `isSupplementedBy` website link). Editing the book's related identifiers does not require a new version of the PDF, but it changes a published record, so it needs the author's decision.

## 4. Citation practice

- Cite the **book** (version 1.1, DOI above, as on the citation hub; version 1.0 for readers who used that edition) for the story and illustrations; cite the **platform** (and its software DOI once issued) for the software. The citation hub (`/cite/`) presents them separately.
- The illustrations in the full-edition archive are by Letícia Cavalcanti and remain subject to the terms in `ASSET_LICENSES.md`; the book's own licence on Zenodo is CC BY-NC-ND 4.0.
