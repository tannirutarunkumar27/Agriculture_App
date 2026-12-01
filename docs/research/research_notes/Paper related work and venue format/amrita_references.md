# Amrita Vishwa Vidyapeetham crop-recommendation and agricultural-AI references (2019-2026)

Method note: all hosts other than the search tool were blocked in this session (WebFetch failed with DNS errors for www.amrita.edu, link.springer.com and doi.org). Every entry below therefore rests on search-result snippets and summaries of publisher/indexer/Amrita-listing pages, NOT on a fetched page. Status labels: CONFIRMED-SNIPPET = a publisher, indexer or Amrita publication listing page was returned by search with the bibliographic fields shown; PARTIAL = title/authors/venue seen but some fields missing; NOT FOUND = no matching record returned. None of the full texts were read, so dataset claims are from abstracts only. Fields not seen are marked "not confirmed" and must be looked up before the BibTeX is finalised. No author contact details are included.

## Which of the nine named works can be identified with certainty?

### Takeaway
Six of the nine named works were located with a matching title and authors, and four of those carry a DOI seen in a search result. Chettri et al. and Shah et al. (as a review/other work) could not be identified with confidence. Gupta et al. is only a probable match (an Amrita Bengaluru paper, but the citing authors' "Gupta et al." may be a different paper). Seshanth Vishal 2025 and Sundaresan 2023 are identified, with the caveat on pages/volume noted below.

### Cited Findings

**1. Sundaresan et al. 2023 — FOUND (CONFIRMED-SNIPPET, DOI seen)**
- Authors: S. Sundaresan, S. Daniel Johnson, V. Mani Bharathy, P. Mohan Pavan Kumar, M. Surendar. Title: "Machine learning and IoT-based smart farming for enhancing the crop yield". Venue: Journal of Physics: Conference Series, vol. 2466, no. 1, article 012028, IOP Publishing, 2023. DOI 10.1088/1742-6596/2466/1/012028 — [IOPscience meta page](https://iopscience.iop.org/article/10.1088/1742-6596/2466/1/012028/meta); [Amrita listing](https://www.amrita.edu/publication/machine-learning-and-iot-based-smart-farming-for-enhancing-the-crop-yield/) (Coimbatore campus, School of Artificial Intelligence per search summary).
- Content: framework combining ML crop recommendation (N, P, K, pH, weather; crops apple, rice, maize, grape, banana, orange, cotton, coffee), crop/soil-nutrient-based fertiliser recommendation and automatic irrigation from soil moisture plus weather forecast; results are reported from simulation. Dataset: the crop list (apple, grape, banana, orange, coffee, etc.) is consistent with the Kaggle "Crop Recommendation" dataset, but the abstract snippet does not name the dataset, so "uses Kaggle Crop Recommendation" is NOT confirmed. — [Amrita listing](https://www.amrita.edu/publication/machine-learning-and-iot-based-smart-farming-for-enhancing-the-crop-yield/); [ProQuest record via Loughborough](https://vufind.lboro.ac.uk/PrimoRecord/cdi_proquest_journals_2800214156)
- This is the match to the citing paper's "IoT-based smart farming framework for crop, irrigation and fertiliser recommendation". Amrita-authored.

**2. Vidya Sree et al. 2023 (FarmEasy) — FOUND (CONFIRMED-SNIPPET, DOI seen)**
- Authors: Vidya Sree K, Sandeep Kumar Reddy G, Dileep Varma R, Mihira P, Remya S. (initial forms as shown in the snippet). Title: "A One-Stop Service Provider for Farmers Using Machine Learning". Venue: in Sentiment Analysis and Deep Learning (Springer, Singapore), 2023, pp. 805-823. DOI 10.1007/978-981-19-5443-6_61. Series name/volume number and editors NOT confirmed in snippets. — [Springer chapter page](https://link.springer.com/chapter/10.1007/978-981-19-5443-6_61); [Amrita listing](https://www.amrita.edu/publication/a-one-stop-service-provider-for-farmers-using-machine-learning/)
- Content: system named FarmEasy with crop recommendation (soil nutrients + local weather), fertiliser recommendation (soil nutrients + crop), image-based disease prediction and a farmer chatbot. Dataset not stated in snippets; Kaggle Crop Recommendation use NOT confirmed. Amrita School of Computing per search summary. The "FarmEasy" GitHub repo (mominarzan/FarmEasy) was not confirmed to be the same system — do not cite it.

**3. Chettri et al. (review of deep learning in precision agriculture) — NOT FOUND**
- Two searches returned only unrelated reviews (e.g. Springer AI Review s10462-024-11100-x on plant disease detection; Springer s44279-025-00220-9; arXiv 2006.11391). No result listed an author "Chettri". Cannot identify with confidence; do not cite until the citing authors supply the full title/venue. — [closest generic result, Springer](https://link.springer.com/article/10.1007/s10462-024-11100-x) (NOT claimed to be Chettri).

**4. Boopathy et al. (IoT crop recommendation, soil classification, disease detection) — FOUND (PARTIAL)**
- Title: "IoT-Based Automated Irrigation with Machine Learning for Crop Recommendation, Soil Classification, and Disease Detection". Lead author C. P. Boopathy (full author list NOT seen). Venue: Springer Communications in Computer and Information Science (CCIS), 2026; DOI 10.1007/978-3-032-16038-6_2 (as given in search summary; volume and pages NOT confirmed; the proceedings/conference name was not returned). — [Amrita listing](https://www.amrita.edu/publication/iot-based-automated-irrigation-with-machine-learning-for-crop-recommendation-soil-classification-and-disease-detection/)
- Content: ESP32 + Firebase system; Random Forest crop recommender reported at 98.48% accuracy, MobileNetV2 image-based soil classification, CNN for okra leaf disease. Dataset for the crop module not named in the snippet; Kaggle use NOT confirmed. Amrita-listed.

**5. Seshanth Vishal et al. 2025 — FOUND (PARTIAL)**
- Authors: Seshanth Vishal, Prabina Subedi, Sri Ramya Divakarla, Avula Harini, Lalitha S. Title: "Population Nutrition-Driven Crop Recommendations: Addressing Regional Micronutrient Deficiencies for Improved Public Health". Venue: IEEE conference paper (conference name, pages, DOI NOT returned). Year 2025 is taken from the citing authors' reference; the snippet did not state the year. — [Amrita listing](https://www.amrita.edu/publication/population-nutrition-driven-crop-recommendations-addressing-regional-micronutrient-deficiencies-for-improved-public-health/)
- Content: builds a hybrid dataset combining the (Kaggle-style) "crop recommendation dataset" with a USDA nutritional-values dataset, tests six ML models (decision tree, SVM, logistic regression, XGBoost, random forest among them) and recommends crops that address regional micronutrient deficiencies. The snippet says "the crop recommendation dataset" — this is very likely the Kaggle dataset but the snippet does not say "Kaggle", so flag as "probable".

**6. Saketh et al. (joint crop recommendation + precision fertigation) — FOUND (CONFIRMED-SNIPPET, caveat on author order)**
- Title: "AI Assist for Crop Recommendation and Precise Fertigation". Venue: Lecture Notes in Networks and Systems, Springer Nature Singapore, 2025; DOI 10.1007/978-981-96-1744-9_30. Author list in full NOT confirmed: the Amrita page lists Desini Saketh among the authors, but the search summary said a listing attributed first authorship to "Lekshmi" — author order is unresolved, so the "Saketh et al." attribution in the citing paper may be wrong or may follow a different indexer. Volume and pages NOT confirmed. — [Amrita listing](https://www.amrita.edu/publication/ai-assist-for-crop-recommendation-and-precise-fertigation/)
- Content: web app taking soil NPK, humidity, temperature, rainfall and pH to recommend a crop, then computing deficit NPK and fertigation stages/duration. Dataset not stated; Kaggle use NOT confirmed (input features match the Kaggle schema).

**7. Shah et al. (comparison of ML algorithms for crop recommendation) — FOUND (PARTIAL, moderate confidence)**
- Authors: Kriti Priya Shah, Subodh Narayan Sah, Kadam Prajwal Dharmaraj, K Dinesh Kumar. Title: "A Comprehensive Analysis of Machine Learning Algorithms for Suitable Crop Prediction in Agriculture". Venue: IEEE conference paper, 2024 International Conference (full name, pages, DOI NOT returned). — [Amrita listing](https://www.amrita.edu/publication/a-comprehensive-analysis-of-machine-learning-algorithms-for-suitable-crop-prediction-in-agriculture/)
- Content: compares supervised classifiers (KNN, SVM, LASSO among others) for crop prediction; winner and dataset NOT seen. Caveat: the citing authors' wording ("comparison of ML algorithms for crop recommendation") also fits several non-Amrita papers (e.g. CHRIST University and Atlantis Press items surfaced), so identification of "Shah et al." is plausible but not certain.

**8. Sravanthi and Moparthi (crop recommendation + disease prediction, IoT precision agriculture) — FOUND (CONFIRMED-SNIPPET)**
- Authors as returned: Gunaganti Sravanthi, Nageswara Rao Moparthi. Title: "An efficient IoT based crop disease prediction and crop recommendation for precision agriculture". Venue: Cluster Computing (Springer), 2024; DOI link returned: 10.1007/s10586-023-04246-w (volume/issue/pages NOT confirmed). Listed on the Amrita publication page, but the authors' campus/affiliation was not seen — Amrita authorship should be verified; do not assume. — [Amrita listing](https://www.amrita.edu/publication/an-efficient-iot-based-crop-disease-prediction-and-crop-recommendation-for-precision-agriculture); [DOI](https://doi.org/10.1007/s10586-023-04246-w)
- Content: proposes Multi-level Kronecker Guided Pelican CNN (MKGPCNN); abstract reports 99% accuracy on "the crop recommendation dataset" and 98% on the "new plant diseases dataset" (the latter is the Kaggle New Plant Diseases dataset; the former is very likely Kaggle Crop Recommendation but the snippet does not say "Kaggle"). The search tool's own caveat: author order is reversed vs. the citing authors' phrasing "Sravanthi and Moparthi" (it matches — Sravanthi first).

**9. Gupta et al. (crop-yield prediction) — PROBABLE, NOT CERTAIN**
- Candidate Amrita match: Priyanshu Gupta, Sujit Jha, Challa Tharani. "Crop Yield Prediction Based on Various Environmental Factors Using Machine Learning". 2024 4th International Conference on Sustainable Expert Systems (ICSES), IEEE; DOI 10.1109/icses63445.2024.10763249 (pages not seen). Amrita Bengaluru campus, Electrical and Electronics. Compares Random Forest, XGBoost, KNN (reported accuracy 92.12%-97.56%) on weather + historical yield data; not the Kaggle Crop Recommendation dataset. — [Amrita listing](https://www.amrita.edu/publication/crop-yield-prediction-based-on-various-environmental-factors-using-machine-learning/)
- Other Gupta crop-yield papers surfaced (non-Amrita): Rajat Gupta et al., "Significance of Machine Learning in Crop Yield Prediction" ([UMN portal](https://experts.umn.edu/en/publications/significance-of-machine-learning-in-crop-yield-prediction/)); Ishaan Gupta et al. arXiv 2312.02254 ([arXiv](https://arxiv.org/pdf/2312.02254)). The citing authors' "Gupta et al." could be any of these; ask them for the year/title.

### Inferences
- The citing paper's four "who is Amrita" works that are firmly Amrita-listed are Sundaresan (Coimbatore), Vidya Sree (School of Computing), Boopathy and Saketh; Seshanth Vishal, Shah and Gupta are Amrita-listed through the Amrita publications pages as well. Sravanthi/Moparthi is the one where Amrita affiliation is unverified.
- Years in the citing paper (e.g. Seshanth Vishal 2025) are likely correct but should be checked against the IEEE record before BibTeX is finalised.

### Gaps
- Chettri et al.: not found in any search; needs full title or year.
- DOIs, pages and conference names for Seshanth Vishal and Shah (IEEE) not returned.
- Series/volume for Vidya Sree, Saketh and Boopathy chapters not returned.
- Author order for Saketh paper unresolved.
- Whether any paper literally uses the Kaggle "Crop Recommendation" dataset: only Sravanthi & Moparthi and Seshanth Vishal say "the crop recommendation dataset"; none of the snippets explicitly says "Kaggle".

## Other Amrita-authored crop-recommendation / agricultural-AI papers (2019-2026)

### Takeaway
Searches surfaced a handful of further Amrita-listed papers on crop recommendation, yield prediction and smart farming, but none of them is an Amrita paper on explainability, uncertainty or knowledge-guided crop recommendation; the only explainable crop-recommendation papers surfaced (AgroXAI, arXiv 2412.16196; an arXiv 2603.25070 ensemble paper) are not shown to be Amrita-authored. Coverage is thin because only one search pass was possible without page fetches.

### Cited Findings
- **Suchithra M. S. and Maya L. Pai (2022)**, "Label ranking-based recommendation system to rank crops for agroecological units", Concurrency and Computation: Practice and Experience, vol. 34, issue 5, article e6695, DOI 10.1002/cpe.6695. Bagging-based KNN label ranker over soil-nutrient data (DBSCAN-compressed); Copeland and voting-rule selection beat Borda. Soil-nutrient data, not the Kaggle dataset. Amrita-listed; companion PhD thesis "Machine learning based recommendation System to rank agricultural crops for agroecological Units" at Shodhganga (handle 10603/360624). — [Amrita listing](https://www.amrita.edu/publication/label-rankingbased-recommendation-system-to-rank-crops-for-agroecological-units/); [Shodhganga](https://shodhganga.inflibnet.ac.in:8443/jspui/handle/10603/360624)
- **M. K. Akash, A. K. Sayooj, G. Ramesh, L. Sabu, N. Suresh, K. N. Sreehari (2022)**, "Machine Learning based Autonomous Farming System", 2022 6th International Conference on Trends in Electronics and Informatics (ICOEI), Tirunelveli, pp. 1466-1471, DOI 10.1109/ICOEI53556.2022.9776672. Arduino sensor system (pH, temperature, soil moisture) with ML crop prediction and web app. Amrita Amritapuri (ECE). Dataset not stated. — [Amrita listing](https://www.amrita.edu/publication/machine-learning-based-autonomous-farming-system/); IEEE URL given in the listing: https://ieeexplore.ieee.org/document/9776672
- **Lekshmi and Rekha (2022)**, AI-based IoT framework for soil analysis and fertilisation recommendation for smart coconut farming, IEEE; linear-regression fertiliser model reported at 93.5% accuracy; full author names, venue, DOI not confirmed. — [Amrita listing](https://www.amrita.edu/publication/ai-based-iot-framework-for-soil-analysis-and-fertilization-recommendation-for-smart-coconut-farming)
- **Raji Pushpalatha and Thendiyath Roshni et al. (2024)**, Environmental Modeling & Assessment, review of AI-based crop yield forecasting (title, volume and DOI not confirmed in snippets). — [Amrita listing via search](https://www.amrita.edu/?p=651574)
- Amrita listings also surfaced (title only, not verified in detail): "Predicting yield of the crop using machine learning algorithm" ([Amrita](https://www.amrita.edu/publication/predicting-yield-of-the-crop-using-machine-learning-algorithm/)); "Prediction of crop and yield in agriculture using machine learning technique" ([Amrita](https://amrita.edu/publication/prediction-of-crop-and-yield-in-agriculture-using-machine-learning-technique)); "An Internet of Things based efficient solution for smart farming" ([Amrita](https://amrita.edu/publication/an-internet-of-things-based-efficient-solution-for-smart-farming)). Authors, venues and years were not retrieved; do not cite without verification.
- Non-Amrita explainable crop-recommendation papers noticed (not to be attributed to Amrita): AgroXAI ([arXiv 2412.16196](https://arxiv.org/pdf/2412.16196)); an explainable ensemble crop classification paper ([arXiv 2603.25070](https://arxiv.org/pdf/2603.25070)).

### Inferences
- A related-work sentence like "Amrita-affiliated groups have mostly built end-to-end recommendation systems (IoT + web app + ML classifier) evaluated by accuracy on a random split of the Kaggle-style dataset" is consistent with the snippets, but is an inference: only abstracts were seen, and accuracy-only evaluation is not directly stated for most.

### Gaps
- No Amrita paper on explainability, uncertainty quantification, conformal prediction or knowledge-integrated crop recommendation was found.
- Search did not reach Scopus, Google Scholar, DBLP or IEEE Xplore pages; fetch tools were blocked (www.amrita.edu, link.springer.com, doi.org all failed DNS). Allowing these hosts and re-running would let the missing DOIs/pages be filled in.
- Plant-disease-detection papers from Amrita (2019-2026) were not specifically searched beyond the disease modules in the entries above.

## Draft BibTeX (VERIFY before use; fields marked TODO were not confirmed)

```bibtex
@article{sundaresan2023ml,
  author  = {Sundaresan, S. and Johnson, S. Daniel and Bharathy, V. Mani and Kumar, P. Mohan Pavan and Surendar, M.},
  title   = {Machine learning and {IoT}-based smart farming for enhancing the crop yield},
  journal = {Journal of Physics: Conference Series},
  year    = {2023},
  volume  = {2466},
  number  = {1},
  pages   = {012028},
  doi     = {10.1088/1742-6596/2466/1/012028}
}
@incollection{vidyasree2023farmeasy,
  author    = {Vidya Sree, K. and Reddy, G. Sandeep Kumar and Varma, R. Dileep and Mihira, P. and Remya, S.},
  title     = {A One-Stop Service Provider for Farmers Using Machine Learning},
  booktitle = {Sentiment Analysis and Deep Learning},
  publisher = {Springer},
  address   = {Singapore},
  year      = {2023},
  pages     = {805--823},
  doi       = {10.1007/978-981-19-5443-6_61},
  note      = {TODO: series/volume/editors; author initials as in search snippet}
}
@inproceedings{boopathy2026iot,
  author    = {Boopathy, C. P. and others},
  title     = {{IoT}-Based Automated Irrigation with Machine Learning for Crop Recommendation, Soil Classification, and Disease Detection},
  booktitle = {Communications in Computer and Information Science},
  publisher = {Springer},
  year      = {2026},
  doi       = {10.1007/978-3-032-16038-6_2},
  note      = {TODO: full author list, volume, pages, conference name}
}
@inproceedings{vishal2025population,
  author    = {Vishal, Seshanth and Subedi, Prabina and Divakarla, Sri Ramya and Harini, Avula and Lalitha, S.},
  title     = {Population Nutrition-Driven Crop Recommendations: Addressing Regional Micronutrient Deficiencies for Improved Public Health},
  booktitle = {TODO IEEE conference name},
  publisher = {IEEE},
  year      = {2025},
  note      = {TODO: year, DOI, pages}
}
@incollection{saketh2025ai,
  author    = {TODO full author list (Saketh, D. listed among authors)},
  title     = {{AI} Assist for Crop Recommendation and Precise Fertigation},
  booktitle = {Lecture Notes in Networks and Systems},
  publisher = {Springer Nature Singapore},
  year      = {2025},
  doi       = {10.1007/978-981-96-1744-9_30},
  note      = {TODO: volume, pages, author order}
}
@inproceedings{shah2024comprehensive,
  author    = {Shah, Kriti Priya and Sah, Subodh Narayan and Dharmaraj, Kadam Prajwal and Kumar, K. Dinesh},
  title     = {A Comprehensive Analysis of Machine Learning Algorithms for Suitable Crop Prediction in Agriculture},
  booktitle = {TODO 2024 IEEE conference name},
  publisher = {IEEE},
  year      = {2024},
  note      = {TODO: DOI, pages}
}
@article{sravanthi2024efficient,
  author  = {Sravanthi, Gunaganti and Moparthi, Nageswara Rao},
  title   = {An efficient {IoT} based crop disease prediction and crop recommendation for precision agriculture},
  journal = {Cluster Computing},
  publisher = {Springer},
  year    = {2024},
  doi     = {10.1007/s10586-023-04246-w},
  note    = {TODO: volume, issue, pages}
}
@inproceedings{gupta2024crop,
  author    = {Gupta, Priyanshu and Jha, Sujit and Tharani, Challa},
  title     = {Crop Yield Prediction Based on Various Environmental Factors Using Machine Learning},
  booktitle = {2024 4th International Conference on Sustainable Expert Systems (ICSES)},
  publisher = {IEEE},
  year      = {2024},
  doi       = {10.1109/icses63445.2024.10763249},
  note      = {TODO: pages; confirm this is the "Gupta et al." the citing paper means}
}
@article{suchithra2022label,
  author  = {Suchithra, M. S. and Pai, Maya L.},
  title   = {Label ranking-based recommendation system to rank crops for agroecological units},
  journal = {Concurrency and Computation: Practice and Experience},
  year    = {2022},
  volume  = {34},
  number  = {5},
  pages   = {e6695},
  doi     = {10.1002/cpe.6695}
}
@inproceedings{akash2022autonomous,
  author    = {Akash, M. K. and Sayooj, A. K. and Ramesh, G. and Sabu, L. and Suresh, N. and Sreehari, K. N.},
  title     = {Machine Learning based Autonomous Farming System},
  booktitle = {2022 6th International Conference on Trends in Electronics and Informatics (ICOEI)},
  address   = {Tirunelveli, India},
  publisher = {IEEE},
  year      = {2022},
  pages     = {1466--1471},
  doi       = {10.1109/ICOEI53556.2022.9776672}
}
```
