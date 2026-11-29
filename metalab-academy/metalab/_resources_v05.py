"""v0.5 additions: SPECIFIC titles (books, articles, courses) instead of generic search links, each with the identifier that lets a machine confirm the bibliographic record.
Still CANDIDATES: a DOI confirmed in Crossref shows the record exists with that title/publisher/year (tools/verify_resource_dois.py), NOT that a page was examined,
that it is free, or that it fits your need. verified_on stays None. Costs/availability are not asserted. Verify on your Mac with tools/verify_resources.py + verify_batch.py."""

def _R(title, org, type_, topic, level, discipline, url, access, why, modules, audience="Researchers", doi=None):
    return dict(title=title, org=org, type=type_, topic=topic, level=level, discipline=discipline, url=url, access=access, why=why, modules=modules, audience=audience, doi=doi)

D = "https://doi.org/"
NEW_RESOURCES = [
 # ---- textbooks and handbooks with DOIs (bibliographic record checkable in Crossref)
 _R("The Handbook of Research Synthesis and Meta-Analysis (3rd ed.)", "Russell Sage Foundation (eds Cooper, Hedges, Valentine)", "Paid textbook", "Comprehensive methods handbook across disciplines", "Intermediate", "All", D + "10.7758/9781610448864", "Book; library or purchase (verify)", "Chapter-level reference for effect sizes, heterogeneity, publication bias, dependence.", [27, 32, 34, 35, 38, 50], doi="10.7758/9781610448864"),
 _R("Meta-Analysis with R (Schwarzer, Carpenter, Rücker)", "Springer", "Paid textbook", "Meta-analysis in R with the meta package", "Intermediate", "All", D + "10.1007/978-3-319-21416-0", "Book; library or purchase (verify)", "Worked R code by the authors of the meta/netmeta packages used to benchmark MetaLab.", [69, 70, 32, 34], doi="10.1007/978-3-319-21416-0"),
 _R("Systematic Reviews in the Social Sciences: A Practical Guide (Petticrew & Roberts)", "Blackwell/Wiley", "Paid textbook", "Reviews outside clinical medicine", "Intermediate", "Social science, education, policy", D + "10.1002/9780470754887", "Book; library or purchase (verify)", "Practical guide for question framing, searching and synthesis beyond effectiveness trials.", [3, 53, 65], doi="10.1002/9780470754887"),
 _R("Systematic Reviews in Health Care: Meta-analysis in Context (Egger, Smith, Altman eds)", "BMJ Books/Wiley", "Paid textbook", "Classic methods book; bias and heterogeneity", "Intermediate", "Health", D + "10.1002/9780470693926", "Book; library or purchase (verify)", "Foundational chapters on publication bias and heterogeneity.", [21, 35, 50], doi="10.1002/9780470693926"),
 _R("Statistical Methods for Meta-Analysis (Hedges & Olkin, 1985)", "Academic Press/Elsevier", "Paid textbook", "Classical statistical theory of effect sizes", "Advanced", "All", D + "10.1016/C2009-0-03396-0", "Book; library (verify)", "Original derivations of Hedges' g and its variance (Modules 27, 64).", [27, 31, 64], doi="10.1016/C2009-0-03396-0"),
 _R("Advances in Meta-Analysis (Pigott)", "Springer", "Paid textbook", "Missing data, dependence, power in meta-analysis", "Advanced", "Social science, psychology", D + "10.1007/978-1-4614-2278-5", "Book; library or purchase (verify)", "Advanced topics: missing data, dependent effect sizes, power.", [38, 39, 40], doi="10.1007/978-1-4614-2278-5"),
 _R("Methods of Meta-Analysis: Correcting Error and Bias in Research Findings (Schmidt & Hunter)", "SAGE", "Paid textbook", "Psychometric meta-analysis", "Advanced", "Psychology, organisational science", D + "10.4135/9781483398105", "Book; library or purchase (verify)", "Alternative tradition (artifact corrections) for psychology syntheses.", [64], doi="10.4135/9781483398105"),
 # ---- reference-quality articles that teach
 _R("Conducting meta-analyses in R with the metafor package (Viechtbauer 2010)", "Journal of Statistical Software", "Statistical tutorial / worked examples", "How to use metafor; worked examples", "Intermediate", "All", D + "10.18637/jss.v036.i03", "Open-access journal (verify)", "The standard citation and tutorial for metafor, the main benchmark for MetaLab.", [70, 34, 36, 37], doi="10.18637/jss.v036.i03"),
 _R("How to perform a meta-analysis with R: a practical tutorial (Balduzzi, Rücker, Schwarzer 2019)", "Evidence-Based Mental Health", "Statistical tutorial / worked examples", "Short practical tutorial with the meta package", "Beginner", "Health", D + "10.1136/ebmental-2019-300117", "Journal article (verify access)", "Short, code-first introduction suitable before the longer books.", [69, 70], doi="10.1136/ebmental-2019-300117"),
 _R("Meta-analysis and the science of research synthesis (Gurevitch et al. 2018)", "Nature", "Scientific journal", "Overview of meta-analysis across sciences, with its pitfalls", "Beginner", "All", D + "10.1038/nature25753", "Journal article (verify access)", "Readable overview of why and how syntheses are done and misused, with biology examples.", [3, 63, 74], doi="10.1038/nature25753"),
 _R("Systematic review or scoping review? Guidance for authors (Munn et al. 2018)", "BMC Medical Research Methodology", "Guidance", "Choosing between systematic and scoping reviews", "Beginner", "Health", D + "10.1186/s12874-018-0611-x", "Open-access journal (verify)", "Short decision guidance for Modules 3 and 55.", [3, 55], doi="10.1186/s12874-018-0611-x"),
 _R("The FAIR Guiding Principles for scientific data management and stewardship (Wilkinson et al. 2016)", "Scientific Data", "Guidance", "FAIR data principles", "Beginner", "All", D + "10.1038/sdata.2016.18", "Open-access journal (verify)", "Primary source for the FAIR principles used in Modules 72 and 82.", [72, 82], doi="10.1038/sdata.2016.18"),
 # ---- specific learning materials without a DOI (candidates; verify on your Mac)
 _R("MIT OpenCourseWare 18.05: Introduction to Probability and Statistics", "MIT OpenCourseWare", "Online course", "University-level probability and statistics with notes and problem sets", "Intermediate", "All", "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/", "Free (verify)", "Rigorous foundations for Modules 24-26 if you want more than the basics.", [24, 25, 26]),
 _R("Seeing Theory: a visual introduction to probability and statistics", "Brown University", "Statistical tutorial / worked examples", "Interactive visualisations of probability, estimation and regression", "Beginner", "All", "https://seeing-theory.brown.edu/", "Free (verify)", "Interactive pictures of sampling distributions and confidence intervals (Modules 25-26).", [25, 26]),
 _R("StatQuest with Josh Starmer", "StatQuest", "Online course", "Short explainers of statistics concepts", "Beginner", "All", "https://statquest.org/", "Free videos; some paid materials (verify)", "Plain-language explanations of SD/SE, p-values, regression and likelihood.", [24, 25, 26]),
 _R("Statistical Rethinking (McElreath): book and lectures", "Richard McElreath", "Online course", "Bayesian data analysis course with free lecture videos", "Advanced", "All", "https://xcelab.net/rm/", "Lectures free; book paid (verify)", "Background for Module 41 (Bayesian meta-analysis) beyond the lesson.", [41]),
 _R("An Introduction to R (official CRAN manual)", "R Core Team", "Software documentation", "Official beginner manual for the R language", "Beginner", "All", "https://cran.r-project.org/doc/manuals/r-release/R-intro.html", "Free (verify)", "Authoritative first reference for Module 69.", [69]),
 _R("The Python Tutorial (official documentation)", "Python Software Foundation", "Software documentation", "Official beginner tutorial for Python", "Beginner", "All", "https://docs.python.org/3/tutorial/", "Free (verify)", "Authoritative first reference for Module 71.", [71]),
 _R("GRADE Handbook", "GRADE Working Group", "Certainty framework", "How to rate certainty of evidence", "Intermediate", "Health", "https://gdt.gradepro.org/app/handbook/handbook.html", "Free online (verify)", "Official GRADE guidance for Module 52 (clinical; see the lesson on limits outside clinical work).", [52]),
 _R("Software Carpentry lessons", "The Carpentries", "Online course", "Shell, Git, Python and R for researchers", "Beginner", "All", "https://software-carpentry.org/lessons/", "Free (verify)", "Practical research-computing foundations for Modules 69-72.", [69, 71, 72]),
]

NEW_COMMUNITIES = [
 dict(name="R-Ladies", url="https://rladies.org/", focus="Worldwide R community with local chapters (inclusive of women and gender minorities)", kind="community"),
 dict(name="FORRT: Framework for Open and Reproducible Research Training", url="https://forrt.org/", focus="Open-science teaching resources and community", kind="community"),
]

NEW_OPPS = [
 dict(kind="Professional society", name="American Aging Association", url="https://www.americanaging.org/", note="Society for the biology of ageing; membership, meetings and awards not verified."),
 dict(kind="Professional society", name="Genetics Society of America", url="https://genetics-gsa.org/", note="Society that organises Drosophila and other model-organism conferences; dates and costs not verified."),
 dict(kind="Professional society", name="Gerontological Society of America", url="https://www.geron.org/", note="Interdisciplinary ageing research society; membership and meeting details not verified."),
 dict(kind="Initiative", name="Global Evidence Synthesis Initiative (GESI)", url="https://gesiinitiative.com/", note="Network supporting evidence-synthesis capacity worldwide; scope and offers not verified."),
]

# DOIs for EXISTING entries (url -> doi), checked in Crossref by tools/verify_resource_dois.py
DOIS = {"https://training.cochrane.org/handbook": "10.1002/9781119536604", "https://bookdown.org/MathiasHarrer/Doing_Meta_Analysis_in_R/": "10.1201/9781003107347",
        "https://jbi-global-wiki.refined.site/space/MANUAL": "10.46658/JBIMES-24-01"}
# generic publisher home pages replaced by the DOI of the specific book
URL_FIXES = {"https://www.wiley.com/": ("https://doi.org/10.1002/9780470743386", "10.1002/9780470743386"), "https://press.princeton.edu/": ("https://doi.org/10.1515/9781400846184", "10.1515/9781400846184")}
