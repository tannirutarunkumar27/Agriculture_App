# Cite the confirmed core, verify the rest

Roughly **41 references clear a stated confirmation bar** for the expanded related-work section, and all of them are in the BibTeX block in section 2. Another 25 or so are useful but have a missing author list, DOI, volume or page range; they are listed as flagged and kept out of the block. The closest prior work found is a **2026 perturbation audit of the same Kaggle dataset** and a **2026 cross-regional out-of-distribution study with agronomic-correspondence checks**. Neither is shown, in what could be read, to inject independent agronomic knowledge or to use shuffled controls. The safe novelty wording is therefore "to our knowledge", never "first". The best venue fit is **Transactions on Machine Learning Research (TMLR)**, which has rolling submissions, welcomes reproducibility and robustness studies, and has no deadline to miss. The backup is **Artificial Intelligence in Agriculture (KeAi)**, with Smart Agricultural Technology as a third option. Every 2026 conference deadline in the notes has already passed (today is 2026-12-01). **All of this rests on search-result snippets.** Publisher pages, DOIs and PDFs could not be fetched, so no entry was checked against a landing page or Crossref. Every entry must be checked against the publisher record before submission. Elsevier's policy also makes authors responsible for verifying AI-assisted references ([Elsevier](https://www.elsevier.com/en-gb/about/policies-and-standards/the-use-of-generative-ai-and-ai-assisted-technologies-in-writing-for-elsevier)).

## Nine themes yield a citable core, but the Kaggle audit literature is thin

**Confirmation bar used here.** An entry is "confirmed" if the returned snippets or indexer records showed the full author list (at least surnames), title, venue, year, volume with pages or article number or proceedings series, and a DOI or stable URL. Anything seen only in model memory is marked "recalled" and is not treated as confirmed. Initials of co-authors were sometimes recalled rather than seen. That is a small residual risk for the BibTeX, noted in section 2. The notes contain **no literature on Manipur or on the AgriField-Manipur simulation**, so that dataset's provenance and any regional agronomy references cannot be sourced from this material.

### Crop-recommendation ML and the Kaggle dataset

The dataset is Ingle's Crop Recommendation Dataset on Kaggle: **2,200 rows, 22 crops, 100 per crop, seven features (N, P, K, temperature, humidity, pH, rainfall)** ([Kaggle](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset); [GitHub project description](https://github.com/Viraj5138/Smart-Agriculture-Crop-Recommendation)). The Kaggle description was relayed only through search summaries, not read directly. It says the data were built by augmenting rainfall, climate and fertiliser datasets for India. The "version 1, December 2020, Apache 2.0" details come from GitHub READMEs, not Kaggle, so cite the year as approximate. The notes disagree on where the data came from. One paper credits the "Food and Agriculture Council of India", a GitHub project credits ICAR, and a Mendeley entry says generic Indian sources ([Mendeley](https://data.mendeley.com/datasets/vynxnppr7j); [GitHub](https://github.com/aakashr02/Crop-Recommendation)). That conflict is itself citable support for the claim that the lineage is undocumented.

Confirmed benchmark-using papers:
- Prity et al. (Human-Centric Intelligent Systems 4(4), 497-510, 2024) compare nine classifiers on Kaggle-sourced data ([DOAJ](https://doaj.org/article/b6b9ea356cf04fa8965cdd2519de1ae6)).
- Shams et al. (Neural Computing and Applications 36(11), 5695-5714, 2024) apply LIME to a decision-tree recommender ([Springer](https://link.springer.com/article/10.1007/s00521-023-09391-2)).
- Akkem et al. (Neural Computing and Applications 36(32), 20011-20025, 2024) is a Streamlit-based XAI recommender. It was confirmed only through a secondary search mention, and its URL was constructed from the DOI ([Springer](https://link.springer.com/article/10.1007/s00521-024-10208-z)).
- Bouni et al. (Journal of Electrical and Computer Engineering, 2024) combine a random forest with SHAP and LIME. The article number is unconfirmed ([DOAJ](https://doaj.org/article/d43cd7590d154f85bae18d5817854ef9)).
- Turgut et al. is AgroXAI (IEEE BigData 2024; arXiv 2412.16196), with SHAP, LIME, ELI5 and counterfactuals. Its pages are unconfirmed ([arXiv](https://arxiv.org/abs/2412.16196v1)).

Reported accuracies on this dataset run **about 97-99.96%**. Individual figures cannot be matched to individual papers from the snippets, except Alam et al.'s 99.54% for an ensemble with entropy uncertainty ([UTS record](https://opus.lib.uts.edu.au/handle/10453/195230)). The 99.96% random-forest and 94.71% SVM result sits in a Journal of the Nigerian Society of Physical Sciences snippet with no identified title or authors ([JNSPS](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325)). Do not cite that figure. No peer-reviewed source found calls the benchmark "saturated" or "synthetic". If the paper uses those words, they are its own claim, to be shown empirically, with the Kaggle wording "augmenting" as the documented basis.

### Amrita Vishwa Vidyapeetham-authored work

Five Amrita-listed items are confirmed well enough to cite:
- Sundaresan et al. (Journal of Physics: Conference Series 2466, 012028, 2023; DOI 10.1088/1742-6596/2466/1/012028) is an IoT and ML smart-farming framework with crop, irrigation and fertiliser recommendation ([IOPscience](https://iopscience.iop.org/article/10.1088/1742-6596/2466/1/012028/meta); [Amrita](https://www.amrita.edu/publication/machine-learning-and-iot-based-smart-farming-for-enhancing-the-crop-yield/)).
- Vidya Sree et al. (FarmEasy, Sentiment Analysis and Deep Learning, Springer 2023, pp. 805-823; DOI 10.1007/978-981-19-5443-6_61). Series and editors are unconfirmed ([Springer](https://link.springer.com/chapter/10.1007/978-981-19-5443-6_61)).
- Suchithra and Pai (Concurrency and Computation: Practice and Experience 34(5), e6695, 2022; DOI 10.1002/cpe.6695), a label-ranking crop recommender over soil-nutrient data, not the Kaggle set ([Amrita](https://www.amrita.edu/publication/label-rankingbased-recommendation-system-to-rank-crops-for-agroecological-units/)).
- Akash et al. (ICOEI 2022, pp. 1466-1471; DOI 10.1109/ICOEI53556.2022.9776672), an Arduino and ML farming system ([Amrita](https://www.amrita.edu/publication/machine-learning-based-autonomous-farming-system/)).
- Gupta, Jha and Tharani (ICSES 2024; DOI 10.1109/icses63445.2024.10763249), a yield-prediction paper that is not on the Kaggle dataset ([Amrita](https://www.amrita.edu/publication/crop-yield-prediction-based-on-various-environmental-factors-using-machine-learning/)).

Gupta's record is accurate, but the notes cannot tell whether it is the "Gupta et al." the draft means. Two non-Amrita Gupta yield papers also surfaced ([UMN](https://experts.umn.edu/en/publications/significance-of-machine-learning-in-crop-yield-prediction/); [arXiv 2312.02254](https://arxiv.org/pdf/2312.02254)).

Sravanthi and Moparthi (Cluster Computing, DOI 10.1007/s10586-023-04246-w) reports 99% on "the crop recommendation dataset" ([DOI](https://doi.org/10.1007/s10586-023-04246-w)). It is in the block, but with two caveats. The Amrita affiliation of the authors was not seen, and the listing says 2024 while the DOI carries a 2023 prefix.

Five Amrita-listed items stay out of the block:
- Boopathy et al. (CCIS 2026) has no full author list, volume or pages.
- Seshanth Vishal et al. (2025, IEEE) has no conference name, DOI or confirmed year.
- Saketh et al. (LNNS 2025) has an unresolved author order.
- Shah et al. (2024, IEEE) has no conference name or DOI.
- Chettri et al. could not be found at all.

Of all these, **only Sravanthi, and Vishal's "the crop recommendation dataset" wording, even gesture at the Kaggle set, and none says "Kaggle"**. Do not write "Amrita groups used the Kaggle dataset" without opening each paper. The sentence "Amrita groups mostly build end-to-end IoT, web and ML systems evaluated by accuracy on a random split" is consistent with the abstracts but is an inference. **No Amrita paper on explainability, uncertainty, conformal prediction or knowledge-guided recommendation was found.**

### Benchmark and evaluation methodology, statistics, and tabular benchmarks

For statistical comparison, the confirmed set is:
- Dietterich 1998 (Neural Computation 10(7):1895-1923), which finds McNemar and 5x2cv acceptable and the resampled paired t-test inflated ([mlanthology](https://mlanthology.org/neco/1998/dietterich1998neco-approximate/)).
- Nadeau and Bengio 2003 (Machine Learning 52:239-281), the corrected resampled t-test ([mlanthology](https://mlanthology.org/mlj/2003/nadeau2003mlj-inference)).
- Demsar 2006 (JMLR 7:1-30) ([JMLR](https://www.jmlr.org/papers/v7/demsar06a.html)).
- Bouckaert and Frank 2004 (LNCS 3056, pp. 3-12), on replicability ([Springer](https://link.springer.com/chapter/10.1007%252F978-3-540-24775-3_3)).
- McNemar 1947 ([Springer](https://link.springer.com/doi/10.1007/BF02295996)).
- Fagerland et al. 2013 (BMC Med Res Methodol 13:91), which recommends mid-p over the exact conditional McNemar test ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3716987/)).

The formula for the Nadeau-Bengio correction is recalled, not seen in snippets, so check it before writing it out.

For benchmark audits and leakage, the confirmed set is:
- Northcutt et al. 2021, NeurIPS D&B, with a 3.3% average label-error lower bound across ten test sets ([arXiv](https://arxiv.org/abs/2103.14749)). Use the proceedings title "Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks".
- Geirhos et al. 2020 on shortcut learning, Nature Machine Intelligence 2:665-673 ([Springer](https://link.springer.com/article/10.1038/s42256-020-00257-z)).
- Recht et al. 2019, ICML, PMLR 97:5389-5400 ([PMLR](https://proceedings.mlr.press/v97/recht19a.html)).
- Kapoor and Narayanan 2023, Patterns 4(9):100804, which finds leakage in at least 294 papers across 17 fields ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856)).
- Dehghani et al. 2021, "The Benchmark Lottery" (arXiv only; no venue found) ([arXiv](https://arxiv.org/abs/2107.07002v1)).
- Koch, Denton, Hanna and Foster 2021, NeurIPS D&B ([NeurIPS](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/3b8a614226a953a8cd9526fca6fe9ba5-Abstract-round2.html)).
- Sculley et al. 2018, ICLR workshop ([researchr](https://researchr.org/publication/SculleySWR18)).

For domain-adjacent evaluation critique, the confirmed items are:
- Stock et al. 2023, Nature Ecology & Evolution 7:1743-1745 ([DOI](https://doi.org/10.1038/s41559-023-02162-1)).
- Zhu et al. 2023, Environmental Science & Technology 57(46):17671-17689, based on 148 papers ([PubMed](https://www.pubmed.gov/37384597/)).
- Meyer and Pebesma 2021, Methods in Ecology and Evolution 12(9):1620-1633 ([arXiv](https://arxiv.org/abs/2005.07939)).
- Wadoux et al. 2021, Ecological Modelling 457:109692, the counter-position that spatial cross-validation is not always right ([WUR](https://research.wur.nl/en/publications/spatial-cross-validation-is-not-the-right-way-to-evaluate-map-acc/)). Its DOI is unconfirmed.

**No canonical "benchmark saturation" paper was found**, so cite the lottery and dataset-reuse literature for that idea and do not invent a saturation citation.

For tabular benchmarks, Grinsztajn et al. (NeurIPS 2022 D&B; arXiv 2207.08815; NeurIPS title says "typical tabular data") ([NeurIPS](https://papers.nips.cc/paper_files/paper/2022/file/0378c7692da36807bdec87ab043cdadc-Paper-Datasets_and_Benchmarks.pdf)) and Shwartz-Ziv and Armon (Information Fusion 81, 2022; DOI 10.1016/j.inffus.2021.11.011) ([arXiv](https://arxiv.org/abs/2106.03253)) are confirmed. Borisov et al. (IEEE TNNLS 35(6):7499-7519, online December 2022, print 2024) is confirmed ([Tübingen](https://publikationen.uni-tuebingen.de/xmlui/handle/10900/161284?show=full)). McElfresh et al. (NeurIPS 2023 D&B, arXiv 2305.02997, 176 datasets) has a confirmed title and lead author only, so it is flagged ([arXiv](https://arxiv.org/abs/2305.02997)).

### Knowledge-informed ML, class-prior shift, knowledge sources, and explainability and uncertainty

**Knowledge-informed ML.** Karpatne et al. (TKDE 29(10):2318-2331, 2017; DOI 10.1109/TKDE.2017.2720168) ([UMN](https://experts.umn.edu/en/publications/theory-guided-data-science-a-new-paradigm-for-scientific-discover/)) and von Rueden et al. (TKDE 35(1):614-633; DOI 10.1109/TKDE.2021.3079836) ([Fraunhofer](https://publica.fraunhofer.de/handle/publica/267826)) are real and well identified. Their full author lists were not seen, so they are flagged rather than blocked. The related-work text on **shuffled-knowledge controls has no canonical citation**. The nearest items are Adebayo et al. 2018 on randomisation sanity checks ([NeurIPS](https://papers.nips.cc/paper/8160-sanity-checks-for-saliency-maps), co-author list recalled) and a very recent arXiv preprint, 2610.36806, on placebo priors for LLM-derived knowledge in out-of-distribution tabular prediction ([arXiv](https://arxiv.org/pdf/2610.36806)). That preprint's authors, date and review status are unknown, and it was never opened. Present the shuffled control as borrowed from randomisation-test logic and offered as a contribution, not as an established protocol.

**Class-prior shift.** All five references are confirmed:
- Saerens et al. 2002 (Neural Computation 14(1):21-41) ([mlanthology](https://mlanthology.org/neco/2002/saerens2002neco-adjusting)).
- Elkan 2001 (IJCAI), whose page range is disputed between 973-977 and 973-978, so it is included without pages ([IJCAI](https://ijcai.org/proceedings/2001/133)).
- Menon et al. 2021 (ICLR, arXiv 2007.07314) ([arXiv](https://arxiv.org/abs/2007.07314)).
- Lipton et al. 2018 (PMLR 80:3122-3130) ([PMLR](https://proceedings.mlr.press/v80/lipton18a.html)).
- He and Garcia 2009 (TKDE 21(9):1263-1284; the DOI carries 2008) ([bibbase](https://bibbase.org/network/publication/he-garcia-learningfromimbalanceddata)).

The link from Elkan's cost-sensitive theorem to prior correction is the note's own recalled reasoning, so phrase it as "equivalent to moving the decision threshold" only after checking the PDF. Genest and Zidek 1986 (Statistical Science 1(1):114-135) covers probability pooling ([Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-1/issue-1/Combining-Probability-Distributions-A-Critique-and-an-Annotated-Bibliography/10.1214/ss/1177013825.full)). The other pooling references (Stone 1961, Clemen and Winkler 1999, Hinton 2002) are recalled only and should not be cited until looked up.

**Crop-suitability and knowledge sources.** Moller et al. (Agronomy 11(4):703, 2021) compared machine-learning suitability maps for 41 crops with ECOCROP and found little agreement. They concluded that ML mainly captures socioeconomic suitability ([MDPI](https://mdpi.com/2073-4395/11/4/703)). This is the strongest existing citation for the claim that ML labels and agronomic envelopes can disagree. GAEZ v4 (FAO and IIASA, 2021; DOI 10.4060/cb4744en; 51 crops; superseded by GAEZ v5 in 2025) is relevant ([IIASA PURE](https://pure.iiasa.ac.at/17175); [FAO](https://www.fao.org/gaez/gaezv4/en)). Its exact title and full author list are unconfirmed, so it is flagged. **ECOCROP's own primary citation is not in the notes at all.** Wang et al. on knowledge-guided ML for corn yield (arXiv 2503.16328) is relevant but is about yield, not recommendation ([arXiv](https://arxiv.org/abs/2503.16328v3)). The ontology papers (BEEI 2025 ([BEEI](https://www.beei.org/index.php/EEI/article/view/9446)) and C3PO ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10613657/))) lack authors in the notes.

**Explainability and uncertainty.** The confirmed XAI papers are listed under crop-recommendation ML above. Uncertainty papers are partial: Alam et al. (Results in Engineering 26, 2025; no article number or DOI) and a 2026 Monte-Carlo-Dropout and NGBoost paper with unknown authors ([Atlantis Press](https://www.atlantis-press.com/proceedings/computatia-26/126025672)). The conformal prediction items found are **agricultural vision (crop and weed, cauliflower), not tabular crop recommendation** ([Melki et al.](https://arxiv.org/abs/2308.15094v1); [Farag et al.](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Farag_Inductive_Conformal_Prediction_for_Harvest-Readiness_Classification_of_Cauliflower_Plants_A_ICCVW_2023_paper.pdf)). Cite them only as peripheral, and look up the foundational conformal references separately, since none are in the notes.

**Surveys.** Three candidate surveys exist: the 2026 African Scientific Reports systematic review ([ASR](https://asr.nsps.org.ng/index.php/asr/article/view/590)), the 2025 Sustainability 17(5):2281 PRISMA review ([MDPI](https://www.mdpi.com/2071-1050/17/5/2281/htm)), and CEUR Vol-3992 ([CEUR](https://ceur-ws.org/Vol-3992/p09.pdf)). None has a title, author list or DOI confirmed in the notes, so none is in the block. Pair whichever survives with Zhu et al. and Stock et al. for methodological authority.

## BibTeX for the 41 entries that clear the bar

Fields not seen in any returned result were omitted rather than guessed. This includes Shwartz-Ziv's pages, Elkan's pages and Nadeau-Bengio's issue number. Initials for some co-authors (for example Fagerland's colleagues, Lipton's middle initials, Chen and Guestrin) come from the note headings and memory, not from page reads. Run every entry through the publisher record.

```bibtex
% ---------- Crop-recommendation ML and Kaggle dataset ----------
@misc{ingle2020crop,
  author = {Ingle, A.},
  title  = {Crop Recommendation Dataset},
  year   = {2020},  % approximate: taken from GitHub READMEs, not from Kaggle itself
  howpublished = {Kaggle},
  url    = {https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset}
}
@article{prity2024enhancing,
  author  = {Prity, F. S. and Hasan, M. M. and Saif, S. H. and Hossain, M. M. and Bhuiyan, S. H. and Islam, M. A. and Lavlu, M. T. H.},
  title   = {Enhancing Agricultural Productivity: A Machine Learning Approach to Crop Recommendations},
  journal = {Human-Centric Intelligent Systems},
  year    = {2024}, volume = {4}, number = {4}, pages = {497--510},
  doi     = {10.1007/s44230-024-00081-3}
}
@article{shams2024enhancing,
  author  = {Shams, M. Y. and Gamel, S. A. and Talaat, F. M.},
  title   = {Enhancing crop recommendation systems with explainable artificial intelligence: a study on agricultural decision-making},
  journal = {Neural Computing and Applications},
  year    = {2024}, volume = {36}, number = {11}, pages = {5695--5714},
  doi     = {10.1007/s00521-023-09391-2}
}
@article{akkem2024streamlit,
  author  = {Akkem, Y. and Biswas, S. K. and Varanasi, A.},
  title   = {Streamlit-based enhancing crop recommendation systems with advanced explainable artificial intelligence for smart farming},
  journal = {Neural Computing and Applications},
  year    = {2024}, volume = {36}, number = {32}, pages = {20011--20025},
  doi     = {10.1007/s00521-024-10208-z}
}
@article{bouni2024interpretable,
  author  = {Bouni, M. and Hssina, B. and Douzi, K. and Douzi, S.},
  title   = {Interpretable Machine Learning Techniques for an Advanced Crop Recommendation Model},
  journal = {Journal of Electrical and Computer Engineering},
  year    = {2024},
  doi     = {10.1155/2024/7405217}
}
@inproceedings{turgut2024agroxai,
  author    = {Turgut, O. and Kok, I. and Ozdemir, S.},
  title     = {{AgroXAI}: Explainable {AI}-Driven Crop Recommendation System for Agriculture 4.0},
  booktitle = {Proceedings of the 2024 IEEE International Conference on Big Data (BigData)},
  year      = {2024},
  doi       = {10.1109/BIGDATA62323.2024.10825771},
  eprint    = {2412.16196}, archivePrefix = {arXiv}
}

% ---------- Amrita Vishwa Vidyapeetham-listed work ----------
@article{sundaresan2023ml,
  author  = {Sundaresan, S. and Johnson, S. Daniel and Bharathy, V. Mani and Kumar, P. Mohan Pavan and Surendar, M.},
  title   = {Machine learning and {IoT}-based smart farming for enhancing the crop yield},
  journal = {Journal of Physics: Conference Series},
  year    = {2023}, volume = {2466}, number = {1}, pages = {012028},
  doi     = {10.1088/1742-6596/2466/1/012028}
}
@incollection{vidyasree2023farmeasy,
  author    = {Vidya Sree, K. and Reddy, G. Sandeep Kumar and Varma, R. Dileep and Mihira, P. and Remya, S.},
  title     = {A One-Stop Service Provider for Farmers Using Machine Learning},
  booktitle = {Sentiment Analysis and Deep Learning},
  publisher = {Springer}, address = {Singapore},
  year      = {2023}, pages = {805--823},
  doi       = {10.1007/978-981-19-5443-6_61}
}
@article{suchithra2022label,
  author  = {Suchithra, M. S. and Pai, Maya L.},
  title   = {Label ranking-based recommendation system to rank crops for agroecological units},
  journal = {Concurrency and Computation: Practice and Experience},
  year    = {2022}, volume = {34}, number = {5}, pages = {e6695},
  doi     = {10.1002/cpe.6695}
}
@inproceedings{akash2022autonomous,
  author    = {Akash, M. K. and Sayooj, A. K. and Ramesh, G. and Sabu, L. and Suresh, N. and Sreehari, K. N.},
  title     = {Machine Learning based Autonomous Farming System},
  booktitle = {2022 6th International Conference on Trends in Electronics and Informatics (ICOEI)},
  address   = {Tirunelveli, India}, year = {2022}, pages = {1466--1471},
  doi       = {10.1109/ICOEI53556.2022.9776672}
}
@inproceedings{gupta2024crop,  % confirm this is the "Gupta et al." the draft means
  author    = {Gupta, Priyanshu and Jha, Sujit and Tharani, Challa},
  title     = {Crop Yield Prediction Based on Various Environmental Factors Using Machine Learning},
  booktitle = {2024 4th International Conference on Sustainable Expert Systems (ICSES)},
  year      = {2024},
  doi       = {10.1109/icses63445.2024.10763249}
}
@article{sravanthi2024efficient,  % Amrita affiliation unverified; listing year 2024, DOI prefix 2023
  author  = {Sravanthi, Gunaganti and Moparthi, Nageswara Rao},
  title   = {An efficient {IoT} based crop disease prediction and crop recommendation for precision agriculture},
  journal = {Cluster Computing},
  year    = {2024},
  doi     = {10.1007/s10586-023-04246-w}
}

% ---------- Statistical comparison of classifiers ----------
@article{dietterich1998approximate,
  author  = {Dietterich, T. G.},
  title   = {Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms},
  journal = {Neural Computation},
  year    = {1998}, volume = {10}, number = {7}, pages = {1895--1923},
  doi     = {10.1162/089976698300017197}
}
@article{nadeau2003inference,
  author  = {Nadeau, C. and Bengio, Y.},
  title   = {Inference for the Generalization Error},
  journal = {Machine Learning},
  year    = {2003}, volume = {52}, pages = {239--281},
  doi     = {10.1023/A:1024068626366}
}
@article{demsar2006statistical,
  author  = {Dem{\v s}ar, Janez},
  title   = {Statistical Comparisons of Classifiers over Multiple Data Sets},
  journal = {Journal of Machine Learning Research},
  year    = {2006}, volume = {7}, pages = {1--30},
  url     = {https://www.jmlr.org/papers/v7/demsar06a.html}
}
@inproceedings{bouckaert2004evaluating,
  author    = {Bouckaert, R. R. and Frank, E.},
  title     = {Evaluating the Replicability of Significance Tests for Comparing Learning Algorithms},
  booktitle = {Advances in Knowledge Discovery and Data Mining (PAKDD 2004)},
  series    = {Lecture Notes in Computer Science}, volume = {3056},
  year      = {2004}, pages = {3--12},
  doi       = {10.1007/978-3-540-24775-3_3}
}
@article{mcnemar1947note,
  author  = {McNemar, Q.},
  title   = {Note on the sampling error of the difference between correlated proportions or percentages},
  journal = {Psychometrika},
  year    = {1947}, volume = {12}, number = {2}, pages = {153--157},
  doi     = {10.1007/BF02295996}
}
@article{fagerland2013mcnemar,
  author  = {Fagerland, M. W. and Lydersen, S. and Laake, P.},
  title   = {The {McNemar} test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional},
  journal = {BMC Medical Research Methodology},
  year    = {2013}, volume = {13}, pages = {91},
  doi     = {10.1186/1471-2288-13-91}
}

% ---------- Benchmark and dataset audits, leakage ----------
@inproceedings{northcutt2021pervasive,
  author    = {Northcutt, C. G. and Athalye, A. and Mueller, J.},
  title     = {Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks},
  booktitle = {NeurIPS 2021 Track on Datasets and Benchmarks},
  year      = {2021}, eprint = {2103.14749}, archivePrefix = {arXiv}
}
@article{geirhos2020shortcut,
  author  = {Geirhos, R. and Jacobsen, J.-H. and Michaelis, C. and Zemel, R. and Brendel, W. and Bethge, M. and Wichmann, F. A.},
  title   = {Shortcut learning in deep neural networks},
  journal = {Nature Machine Intelligence},
  year    = {2020}, volume = {2}, number = {11}, pages = {665--673},
  doi     = {10.1038/s42256-020-00257-z}
}
@inproceedings{recht2019imagenet,
  author    = {Recht, B. and Roelofs, R. and Schmidt, L. and Shankar, V.},
  title     = {Do {ImageNet} Classifiers Generalize to {ImageNet}?},
  booktitle = {Proceedings of the 36th International Conference on Machine Learning},
  series    = {PMLR}, volume = {97}, year = {2019}, pages = {5389--5400}
}
@article{kapoor2023leakage,
  author  = {Kapoor, Sayash and Narayanan, Arvind},
  title   = {Leakage and the reproducibility crisis in machine-learning-based science},
  journal = {Patterns},
  year    = {2023}, volume = {4}, number = {9}, pages = {100804},
  doi     = {10.1016/j.patter.2023.100804}
}
@misc{dehghani2021benchmark,  % preprint; no venue found
  author = {Dehghani, M. and Tay, Y. and Gritsenko, A. A. and Zhao, Z. and Houlsby, N. and Diaz, F. and Metzler, D. and Vinyals, O.},
  title  = {The Benchmark Lottery},
  year   = {2021}, eprint = {2107.07002}, archivePrefix = {arXiv}
}
@inproceedings{koch2021reduced,
  author    = {Koch, B. and Denton, E. and Hanna, A. and Foster, J. G.},
  title     = {Reduced, Reused and Recycled: The Life of a Dataset in Machine Learning Research},
  booktitle = {NeurIPS 2021 Track on Datasets and Benchmarks},
  year      = {2021}, eprint = {2112.01716}, archivePrefix = {arXiv}
}
@inproceedings{sculley2018winners,
  author    = {Sculley, D. and Snoek, J. and Wiltschko, A. and Rahimi, A.},
  title     = {Winner's Curse? On Pace, Progress, and Empirical Rigor},
  booktitle = {ICLR 2018 Workshop Track},
  year      = {2018}
}

% ---------- Tabular benchmarks ----------
@inproceedings{grinsztajn2022why,
  author    = {Grinsztajn, L. and Oyallon, E. and Varoquaux, G.},
  title     = {Why do tree-based models still outperform deep learning on typical tabular data?},
  booktitle = {NeurIPS 2022 Track on Datasets and Benchmarks},
  year      = {2022}, eprint = {2207.08815}, archivePrefix = {arXiv}
}
@article{shwartzziv2022tabular,  % pages omitted: not confirmed
  author  = {Shwartz-Ziv, R. and Armon, A.},
  title   = {Tabular data: Deep learning is not all you need},
  journal = {Information Fusion},
  year    = {2022}, volume = {81},
  doi     = {10.1016/j.inffus.2021.11.011}
}
@article{borisov2024deep,  % online Dec 2022, print vol. 35(6) 2024
  author  = {Borisov, V. and Leemann, T. and Se{\ss}ler, K. and Haug, J. and Pawelczyk, M. and Kasneci, G.},
  title   = {Deep Neural Networks and Tabular Data: A Survey},
  journal = {IEEE Transactions on Neural Networks and Learning Systems},
  year    = {2024}, volume = {35}, number = {6}, pages = {7499--7519},
  doi     = {10.1109/TNNLS.2022.3229161}
}

% ---------- Class-prior shift, imbalance, pooling ----------
@article{saerens2002adjusting,
  author  = {Saerens, M. and Latinne, P. and Decaestecker, C.},
  title   = {Adjusting the Outputs of a Classifier to New a Priori Probabilities: A Simple Procedure},
  journal = {Neural Computation},
  year    = {2002}, volume = {14}, number = {1}, pages = {21--41},
  doi     = {10.1162/089976602753284446}
}
@inproceedings{elkan2001foundations,  % pages omitted: 973--977 vs 973--978 conflict
  author    = {Elkan, C.},
  title     = {The Foundations of Cost-Sensitive Learning},
  booktitle = {Proceedings of the 17th International Joint Conference on Artificial Intelligence (IJCAI)},
  address   = {Seattle}, year = {2001},
  url       = {https://ijcai.org/proceedings/2001/133}
}
@inproceedings{menon2021longtail,
  author    = {Menon, A. K. and Jayasumana, S. and Rawat, A. S. and Jain, H. and Veit, A. and Kumar, S.},
  title     = {Long-tail learning via logit adjustment},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2021}, eprint = {2007.07314}, archivePrefix = {arXiv}
}
@inproceedings{lipton2018detecting,
  author    = {Lipton, Z. C. and Wang, Y.-X. and Smola, A.},
  title     = {Detecting and Correcting for Label Shift with Black Box Predictors},
  booktitle = {Proceedings of the 35th International Conference on Machine Learning},
  series    = {PMLR}, volume = {80}, year = {2018}, pages = {3122--3130}
}
@article{he2009learning,
  author  = {He, H. and Garcia, E. A.},
  title   = {Learning from Imbalanced Data},
  journal = {IEEE Transactions on Knowledge and Data Engineering},
  year    = {2009}, volume = {21}, number = {9}, pages = {1263--1284},
  doi     = {10.1109/TKDE.2008.239}
}
@article{genest1986combining,
  author  = {Genest, C. and Zidek, J. V.},
  title   = {Combining Probability Distributions: A Critique and an Annotated Bibliography},
  journal = {Statistical Science},
  year    = {1986}, volume = {1}, number = {1}, pages = {114--135},
  doi     = {10.1214/ss/1177013825}
}

% ---------- Standard models ----------
@inproceedings{chen2016xgboost,
  author    = {Chen, T. and Guestrin, C.},
  title     = {{XGBoost}: A Scalable Tree Boosting System},
  booktitle = {Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining},
  year      = {2016}, pages = {785--794},
  doi       = {10.1145/2939672.2939785}
}
@article{breiman2001random,
  author  = {Breiman, L.},
  title   = {Random Forests},
  journal = {Machine Learning},
  year    = {2001}, volume = {45}, pages = {5--32},
  doi     = {10.1023/A:1010933404324}
}

% ---------- Evaluation practice in environmental/ecological ML; knowledge sources ----------
@article{stock2023leakage,
  author  = {Stock, A. and Gregr, E. J. and Chan, K. M. A.},
  title   = {Data leakage jeopardizes ecological applications of machine learning},
  journal = {Nature Ecology \& Evolution},
  year    = {2023}, volume = {7}, pages = {1743--1745},
  doi     = {10.1038/s41559-023-02162-1}
}
@article{zhu2023pitfalls,
  author  = {Zhu, J.-J. and Yang, M. and Ren, Z. J.},
  title   = {Machine Learning in Environmental Research: Common Pitfalls and Best Practices},
  journal = {Environmental Science \& Technology},
  year    = {2023}, volume = {57}, number = {46}, pages = {17671--17689},
  doi     = {10.1021/acs.est.3c00026}
}
@article{meyer2021predicting,
  author  = {Meyer, H. and Pebesma, E.},
  title   = {Predicting into unknown space? Estimating the area of applicability of spatial prediction models},
  journal = {Methods in Ecology and Evolution},
  year    = {2021}, volume = {12}, number = {9}, pages = {1620--1633},
  doi     = {10.1111/2041-210X.13650}
}
@article{wadoux2021spatial,  % DOI not confirmed
  author  = {Wadoux, A. M. J.-C. and Heuvelink, G. B. M. and de Bruin, S. and Brus, D. J.},
  title   = {Spatial cross-validation is not the right way to evaluate map accuracy},
  journal = {Ecological Modelling},
  year    = {2021}, volume = {457}, pages = {109692}
}
@article{moller2021machine,  % DOI inferred only, so omitted
  author  = {M{\o}ller, A. B. and Mulder, V. L. and Heuvelink, G. B. M. and Jacobsen, N. M. and Greve, M. H.},
  title   = {Can We Use Machine Learning for Agricultural Land Suitability Assessment?},
  journal = {Agronomy},
  year    = {2021}, volume = {11}, number = {4}, pages = {703},
  url     = {https://mdpi.com/2073-4395/11/4/703}
}
```

**Flagged and kept out of the block.** Each needs the stated fix before use.

| Reference | Why it is out | Source |
|---|---|---|
| Shastri et al., Scientific Reports 15, 25498 (2025), XAI crop recommendation | Author list from a single Polish repository record; accuracy unconfirmed | [BaDAP](https://badap.agh.edu.pl/publikacja/161994) |
| Alam, Esichaikul, Lameesa, Results in Engineering 26 (2025) | No article number or DOI | [UTS](https://opus.lib.uts.edu.au/handle/10453/195230) |
| Fischer et al., GAEZ v4 documentation (FAO and IIASA, 2021; DOI 10.4060/cb4744en) | Exact title and full author list unconfirmed | [IIASA](https://pure.iiasa.ac.at/17175) |
| Karpatne et al. 2017; von Rueden et al. | Full author lists recalled, not seen | [UMN](https://experts.umn.edu/en/publications/theory-guided-data-science-a-new-paradigm-for-scientific-discover/); [Fraunhofer](https://publica.fraunhofer.de/handle/publica/267826) |
| McElfresh et al., NeurIPS 2023 D&B | Only lead author and arXiv ID seen | [arXiv](https://arxiv.org/abs/2305.02997) |
| Pedregosa et al. 2011 (scikit-learn, JMLR 12:2825-2830) | Full author list recalled; copy from the JMLR BibTeX | [JMLR](https://jmlr.org/papers/v12/pedregosa11a.html) |
| Adebayo et al. 2018 (NeurIPS 31) | Co-authors and pages recalled | [NeurIPS](https://papers.nips.cc/paper/8160-sanity-checks-for-saliency-maps) |
| Melki et al.; Farag et al.; Melki and Bombrun | Author lists, subtitles or initials truncated; agricultural vision, not tabular | [arXiv](https://arxiv.org/abs/2308.15094v1) |
| Boopathy et al.; Vishal et al.; Saketh et al.; Shah et al. (Amrita) | Missing authors, venue, DOI or unresolved author order | [Amrita Boopathy](https://www.amrita.edu/publication/iot-based-automated-irrigation-with-machine-learning-for-crop-recommendation-soil-classification-and-disease-detection/) |
| Chettri et al. | Not found in any search | n/a |
| Three crop-recommendation surveys (ASR 2026; Sustainability 17(5):2281; CEUR Vol-3992) | No titles or authors | see above |
| "Analyzing and assessing explainable AI models for smart agriculture environments", Multimedia Tools and Applications 83:37225-37246 | Only the corresponding author seen | [Springer](https://link.springer.com/article/10.1007/s11042-023-17978-z) |

## Closest prior audits leave a narrow, defensible gap

**What exists nearest to the paper.** The closest audit-type item is a 2026 ResearchGate preprint, "Machine-learning crop classification under idealized temperature and rainfall perturbations", with authors and venue unknown. By its snippet it audits the same 2,200-record, 22-crop, seven-input dataset. It compares eight classifiers in a leakage-controlled pipeline and applies +1.5 to +4 °C and ±10/20% rainfall perturbations. It also notes that the documentation says only that the data were built by augmenting rainfall, climate and fertiliser datasets ([ResearchGate](https://www.researchgate.net/publication/417968879_MACHINE-LEARNING_CROP_CLASSIFICATION_UNDER_IDEALIZED_TEMPERATURE_AND_RAINFALL_PERTURBATIONS)). The second neighbour is arXiv 2603.25070, which the notes describe as a 33-crop, 33,000-sample cross-regional deployment study. It reports a feature-level out-of-distribution percentage and checks the models against external reference material. It finds seasonal-constraint violations ([arXiv](https://arxiv.org/pdf/2603.25070.pdf)). Both should be read in full before positioning. The second is the nearest to "measuring how often labels violate crop-requirement envelopes". Other neighbours are Moller et al. on ML versus ECOCROP disagreement ([MDPI](https://mdpi.com/2073-4395/11/4/703)); the ontology-plus-decision-tree paper that claims accuracy gains with no visible shuffled control ([BEEI](https://www.beei.org/index.php/EEI/article/view/9446)); the knowledge-guided corn-yield work ([arXiv](https://arxiv.org/abs/2503.16328v3)); and the unverified placebo-prior preprint 2610.36806 ([arXiv](https://arxiv.org/pdf/2610.36806)), which is the closest methodological match for the shuffled control.

**What the searches did not find.** Targeted searches returned no crop-recommendation paper that used FAO or EcoCrop requirement tables as an ML feature or prior. They also returned none that tested injected knowledge against shuffled controls, or that quantified label violation of requirement envelopes ([MDPI](https://mdpi.com/2073-4395/11/4/703)). That is a handful of web searches, not a Scholar or Semantic Scholar sweep, so absence is weak evidence.

| Claim | Safe wording | Evidence status |
|---|---|---|
| Injecting independent agronomic knowledge into crop recommendation, with shuffled-knowledge controls | "To our knowledge, prior crop-recommendation work has not tested injected agronomic knowledge against shuffled controls" | Safe; based on negative searches and the nearest neighbours above |
| Label-envelope violation rates | "To our knowledge, label-level violation rates of crop-requirement envelopes have not been reported for this benchmark" | Safe only after reading arXiv 2603.25070, whose agronomic-correspondence checks may overlap |
| Class-prior correction combined with knowledge injection | "We pair the knowledge prior with a class-prior correction" | Method claim; cite Saerens, Lipton, Menon |
| The shuffled control as a protocol | "Adapted from randomisation sanity checks" | Safe; not an established knowledge-prior protocol |
| Kaggle dataset ceiling effect | "Reported accuracies cluster at about 97-99.96%" | Safe as a range; per-paper attribution is unconfirmed |
| Benchmark "saturated" or "synthetic" | Present as the paper's own empirical finding; the documentation says only "augmenting" | Do not attribute to the literature |
| "First audit" or "no prior audits" | Unsafe | A 2026 audit preprint exists |

The word "first" is unsafe for any of these. The ResearchGate audit preprint exists, was not fully read, and overlaps on dataset, leakage control and provenance critique. Do not describe it as "unreviewed" or "lower quality". Its authors and review status are simply unknown.

## TMLR first, Artificial Intelligence in Agriculture second

**Venue ranking.** The notes rank TMLR first. It has rolling submissions with no deadline and a target decision of about nine weeks (not guaranteed) ([TMLR FAQ](https://jmlr.org/tmlr/faq.html)). Review is double-blind through OpenReview. Reproducibility and robustness studies are in scope, and a separate Reproducibility Certification exists ([TMLR policies](https://www.jmlr.org/tmlr/editorial-policies.html)). The "correctness over novelty" characterisation is unsourced background. The honest tension is that TMLR wants an ML contribution that generalises beyond crop recommendation. The notes themselves condition the recommendation on the authors framing a general evaluation protocol: a shuffled-knowledge control plus a prior correction, reproducible from run records. If the authors cannot or will not make that framing, flip the order and submit to **Artificial Intelligence in Agriculture** first. The backup is Artificial Intelligence in Agriculture (KeAi), with an open-access fee of **USD 1,100 plus VAT**, original-research and short-communication article types, and a 2021 CiteScore of 9.4 that is stale ([KeAi](https://www.keaipublishing.com/en/journals/artificial-intelligence-in-agriculture/open-access/)). Smart Agricultural Technology (Elsevier, USD 1,800) is the third choice ([DOAJ](https://doaj.org/toc/2772-3755)). Do not make Computers and Electronics in Agriculture the primary target. Its scope text treats ML prototyping on previously published datasets as preliminary and demands novelty ([Elsevier](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699)). That is exactly the risk for a benchmark audit. Scientific Reports is possible but its main-text limit conflicts across captures (one says 4,500 words) ([Nature](https://www.nature.com/srep/publish/guidelines)).

**Conference options.** The NeurIPS Evaluations and Datasets track (renamed from Datasets and Benchmarks for 2026) explicitly welcomes negative results and auditing of prior evaluations ([NeurIPS call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets); [NeurIPS blog](https://blog.neurips.cc/2026/03/23/introducing-the-evaluations-datasets-track-at-neurips-2026/)). Its 2026 deadlines (abstract 4 May, full paper 6 May) have passed, and the 2027 cycle is unconfirmed. The 2026 climate-change-AI workshop deadline (29 August) has also passed ([Climate Change AI](https://www.climatechange.ai/events/neurips2026)). AAAI-27 AISI, ACM COMPASS 2026, KDD and ECML-PKDD dates are either passed or unconfirmed. The practical path is therefore a rolling journal.

**Template and format.** TMLR requires its own LaTeX style file and template, but the file name was not returned ([TMLR policies](https://www.jmlr.org/tmlr/editorial-policies.html)). The main text can exceed 12 pages without a guaranteed review timeline, and the appendix after the references does not count ([TMLR FAQ](https://jmlr.org/tmlr/faq.html)). Elsevier journals use `elsarticle`, which ships numeric (`-num`), author-year (`-harv`) and numbered-with-names variants, and the journal's own guide governs the reference style ([CASRAI](https://casrai.org/guides/elsevier-latex-template); [CTAN](https://ctan.org/tex-archive/macros/latex2e/contrib/elsarticle/?lang=en)). Springer Nature journals, including Scientific Reports, use `sn-jnl.cls` with options such as `sn-mathphys-ay` ([Overleaf](https://www.overleaf.com/latex/templates/springer-nature-latex-template/myxmhdsbzkyd)). NeurIPS accepts only the official style file, and its main-content limit is 9 pages, which excludes references, checklist and appendices ([NeurIPS handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)). The E&D page limit itself was not found. KeAi's template policy was not retrieved. The efficient route is to write a neutral natbib and BibTeX manuscript and re-skin it for the target. Moving between `elsarticle-num` and `elsarticle-harv` only changes the `.bst` file and the cite commands.

**Section structure and captions.** No source gave a norm for agricultural-AI papers, so this is an unsourced recommendation. For TMLR, use Introduction with an explicit negative-result statement and three or four contribution bullets, Related Work, Audit Protocol and Datasets, Knowledge-Prior Construction, Evaluation, Results, Discussion and Limitations, Reproducibility, and Declarations. For the agricultural journals, add Highlights (Elsevier takes them as a separate file), keywords, and a prose "main contributions" paragraph with inline (i)-(iii). Put captions above tables and below figures. Each caption should give a bold one-sentence title, a one-line setup (dataset, split, metric, seeds, interval type), the take-away sentence, and defined abbreviations. Every number should regenerate from the committed run records. Precision Agriculture's template asks for an impact statement and 4-6 keywords ([Springer](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/11119_PRAG%20Template_2024.pdf)).

**Declarations.** Prepare once and reuse: data availability, code availability (repository plus commit and run-record identifiers), ethics (public tabular data, no human or animal subjects), competing interests, funding, CRediT contributions, acknowledgements, and a generative-AI declaration. Elsevier requires the AI statement just above the references. Its template sentence is "During the preparation of this work, the author(s) used [TOOL/SERVICE] to [REASON]..." and the second sentence is from background and needs checking. Basic grammar tools are exempt, AI cannot be an author, authors must verify AI-generated references, and AI used in the research process itself belongs in Methods ([Elsevier](https://www.elsevier.com/en-gb/about/policies-and-standards/the-use-of-generative-ai-and-ai-assisted-technologies-in-writing-for-elsevier); [Elsevier journal policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)). The heading wording varies between journals. Springer Nature requires LLM use to be documented in Methods, exempts pure copy-editing, and asks for an "AI Use Declaration" in newer guidance. It does not permit AI-generated images, and a data availability statement is mandatory ([Springer](https://www.springer.com/de/editorial-policies/artificial-intelligence--ai-/25428500); [Springer Nature data policy](https://www.springernature.com/gp/authors/research-data-policy)). NeurIPS requires a paper checklist outside the page limit and has an LLM-use policy whose text was not retrieved. **TMLR's generative-AI policy and mandatory statements were not returned**, nor were those of AI in Agriculture, CEA or Smart Agricultural Technology. The Elsevier text is a template, not a verified rule for those journals. The agent-assisted nature of the analysis and of this literature search should be disclosed wherever the venue's wording applies, and every cited reference should be checked against the publisher record.

**Metrics and deadlines caveats.** No official impact factor or quartile was confirmed for any venue. Third-party figures for CEA conflict (CiteScore 11.8; impact factor 8.061, 8.9 and 10.3 across aggregators) ([Researcher.Life](https://researcher.life/amp/journal/computers-and-electronics-in-agriculture/6996); [Exaly](https://exaly.com/journal/15087/computers-and-electronics-in-agriculture/2-year-impact); [BioxBio](https://www.bioxbio.com/journal/COMPUT-ELECTRON-AGR)). The CEA APC of USD 3,760 is dated 2021 and stale ([Cirad](https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3342)). Precision Agriculture's optional EUR 2,990 OA fee conflicts with Peeref listing it as not open access ([Cirad](https://ou-publier.cirad.fr/index.php/en/api/notice-revue/docx?nids=3566)). TMLR's fee, style-file name and reference style, and the NeurIPS 2027 dates, are all unconfirmed.

## Contradictions and unverified claims to resolve before writing

The notes disagree with each other or with themselves in several places, and one rests on a single unverified line.

1. **arXiv 2603.25070 is described two incompatible ways.** The crop-recommendation note calls it a 33-crop, 33,000-sample cross-regional out-of-distribution study with a random forest, MLP and TabNet ([arXiv](https://arxiv.org/pdf/2603.25070.pdf)). The Amrita note calls the same ID "an explainable ensemble crop classification paper" and lists it with AgroXAI. One of the two characterisations is wrong. Open the PDF before citing it or positioning against it.
2. **The Amrita note's headline count is inconsistent with its body.** It says Chettri and Shah could not be identified with confidence and that four DOIs were seen. The body lists Shah as found (partial, moderate confidence) and shows six DOIs (Sundaresan, Vidya Sree, Boopathy, Saketh, Sravanthi, Gupta). Treat the body entries as authoritative, and Shah as plausible only.
3. **The crop-recommendation note's counts are off.** It says "about 26 candidate references" but numbers 36. Its "best-confirmed" list includes Wadoux (no DOI), Moller (DOI inferred) and Akkem (URL constructed from the DOI). I treated those as confirmed only with their missing fields omitted.
4. **Saketh et al. author order is unresolved.** One summary attributes first authorship to "Lekshmi" while the Amrita page lists Desini Saketh among the authors.
5. **Sravanthi and Moparthi: year and affiliation.** The listing says 2024 and the DOI prefix is 2023. The authors' Amrita affiliation was never seen, though the Amrita note's inference treats the paper as Amrita-listed.
6. **The methodology note's "all correctly identified" headline is stronger than its detail.** It says core fields were confirmed for nearly all of 31 references. Many author lists, the Nadeau-Bengio correction formula, and several page ranges are marked recalled. Elkan's page range (973-977 against 973-978) and Genest-Zidek's (114-135 against 114-148 in one reference list) are unresolved from a primary PDF. I followed Project Euclid for Genest-Zidek. Borisov and von Rueden have online-versus-print year ambiguity (2022 against 2024, and 2021 against 2023).
7. **NeurIPS blinding.** The call text says double-blind by default, while one fragment mentions a single-blind option on the submission form.
8. **Venue metrics and fees conflict across third-party aggregators** (see the caveats above), and the KeAi-versus-Elsevier hosting of Artificial Intelligence in Agriculture is unconfirmed.
9. **The same Amrita-listing pages were the only evidence for "Amrita-authored".** A listing on amrita.edu does not prove every co-author is Amrita-affiliated, as the Sravanthi case shows.

**Claims resting on unverified or recalled material, and not to be repeated as fact:**
- The Kaggle description's wording and version details, which came through search summaries and GitHub READMEs.
- The 99.96% and 94.71% cross-validation figures, which have no identified paper.
- The Elkan prior-correction equivalence, which is recalled reasoning.
- The TMLR "correctness over novelty" characterisation, the section-structure and caption norms, and the AI-statement second sentence, which are all background.
- The Hacker News and blog descriptions of shuffled controls, which are not scholarly sources.

## Conclusion

The literature material supports a cautious paper. The knowledge-injection negative result and shuffled controls sit in a gap that searches could not close but also did not contradict, while the audit framing is already partly occupied by a 2026 perturbation preprint and a cross-regional out-of-distribution study. Positioning should therefore rest on the specific combination (two datasets including a simulated one, injected independent knowledge, shuffled controls, class-prior correction, run-record reproducibility) and not on "first audit". The most valuable next step is to open the two nearest neighbours (the ResearchGate perturbation preprint and arXiv 2603.25070) and resolve their contradictory description, because the novelty paragraph depends on them.

The notes also show a structural limit on the related-work section. The Kaggle and Amrita literature is almost entirely accuracy-on-random-split engineering, so the methodology, tabular-benchmark and class-prior references carry the scholarly weight. The 41-entry block is a safe skeleton. The flagged items and the missing foundational citations (EcoCrop's own source, conformal prediction, Manipur agronomy, a single reliable crop-recommendation survey) need a verification pass with publisher and DOI hosts allowed before the bibliography is final.
