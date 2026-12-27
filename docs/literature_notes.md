# 感官词语图鉴研究笔记

版本 0.1，2026 年 12 月 23 日。

## 研究基础

感官是否有固定的难易等级，此前已有讨论 [1]。Majid 等用同一套实物刺激测试了 20 种语言（含 3 种手语，分属 15 个语系），313 人给出 44,091 条描述，以辛普森多样性指数衡量说话人之间的一致度 [2]。结果否定了普适的等级：总体上颜色和味觉最容易说清，气味最难，但各语言的排序并不相同。波斯语和老挝语说话人对五种味觉溶液的命名完全一致，澳大利亚乌姆皮拉语（Umpila）的气味一致度反而高于颜色。全部回答中抽象词占 71%，来源词占 27%，评价词占 3%，抽象词用得越多，一致度越高 [2]。

气味方面，马来半岛的嘉海人（Jahai）命名气味和命名颜色一样容易，英语者做不到 [3]。嘉海语有十多个日常使用的抽象气味词 [4]，邻近的马尼克语（Maniq）也有成套的气味词 [5]。感知本身却相当一致：九个非西方文化共 225 人给气味愉悦度排序，文化只解释 6% 的方差，分子本身解释 41% [6]。可见差别主要在词。

质地方面，日语整理出 445 个质地词（早期收集见 [7]），约七成是拟声拟态词 [8]，归并后仍有 271 组，黏和弹两类尤其多 [9]。同一团队在北京、山西、上海、广东收集到 317 个汉语候选词，定为 144 个，归入硬软、紧密、黏稠、弹力、脆、油腻六个基本概念 [10]。英、法、日、汉四语比较发现，每种语言里专家和消费者用的词都不一样 [11]。国际标准把质地属性分为力学、几何和其他三类 [12][9]，经典分类见 [13]。

味觉方面，日语味觉词有专著 [14]，老挝语和克里语（Kri）有语义趋同的个案研究 [15]，英日味觉语言的比较涉及鲜味的可编码性 [16]。行业词表已相当成熟，如啤酒 [17]、葡萄酒香气 [18] 和咖啡，咖啡词表列出 110 个属性并配实物参照 [19][20]。综述和专著见 [21][22]。

## 暴露假说

“没接触过某种风味，所以没有这个词”，文献只支持一半。

支持的一面：词随食物流动。80 种南岛语中，饮食类词汇约 23% 是借词，感官知觉类仅约 2.7% [23]。借来的多是食物名，不是新的抽象形容词。鲜味一词也是先由日本学者提出，再进入别国词汇 [24]。

不充分的一面：同住马来半岛雨林、语言相近的两个族群，狩猎采集的一方命名气味如命名颜色般容易，种植的一方却很难 [25]，而两种语言都有大量气味词 [26]。实验中受试者对常见气味说对的不到一半 [27][28]。葡萄酒专家只在描述葡萄酒时更一致，咖啡专家描述咖啡并不比外行一致 [29]。跨 20 种语言看，生态环境与一致度关系很弱，生计方式和文化实践才有预测力 [2]。

因此暴露只是前提之一。文化显著度、生计方式、语言训练和词汇化策略（用抽象词还是来源名词）[30] 同样决定有没有词。世界颜色调查用 330 个色片问了 110 种无文字语言 [31][32]，Majid 用色片、味觉溶液和气味卡 [2]，都以实物刺激为底，不以某种语言的词为底。

## 对数据集设计的启示

1. 底层改为刺激层。以世界上的实物刺激和来源（蔗糖、花椒、鱼露、榴莲）为基准，词卡映射到刺激，现有 65 轴锚点降为参考索引 [2][31]。
2. 记录表达方式。每种语言对每个刺激怎样表达：专门的抽象词、复合词、来源名词、借词、只能意译、没有 [30]。
3. 空缺也是数据。没有词时同样留一条记录，并与该地区的暴露程度并列，假说才能检验 [25][23]。
4. 拟声拟态词单列。日语质地词七成属于此类 [8]，有研究用 56 种食物的照片提取出 15 个拟声词质地维度 [33]。应记录构词形态，不套形容词框架 [34]。
5. 专家词和大众词分层。两者在每种语言里都不同 [11]，专业训练的优势只限本行 [29]。词卡应标明来自标准、行业词表还是消费者自由列举。
6. 地区成为常规字段。已有研究比较三个西语国家消费者的质地词 [35]，日语和汉语词表也是多地采集 [8][10]。
7. 防英语中心和锚点中心。从 54 个英语术语出发译成 22 种语言 [36]，只能得到英语已有的区分。“snack”“texture”这类词在一些语言里没有对等概念 [37]。对策：释义先写本语再写英语，等值度相对刺激来判，允许各语言提出新锚点，并统计各语言无锚点词卡的比例。
8. 映射关系沿用 SKOS 的五种 [38]，另记一致度的来源，区分实验测得和词典推断。感官通道常模可作旁证 [39][40][41]。

## 可用的开放资源与许可

| 资源 | 提供内容 | 许可 | 能否并入开放数据集 |
|---|---|---|---|
| Wiktionary，经 Kaikki 提取 [42][43][44] | 数百种语言的词条、释义、词源、读音 | CC BY-SA 4.0 与 GFDL 双许可 | 可，须署名并以相同方式共享 |
| Open Multilingual Wordnet [45]，Open English Wordnet [46] | 28 个 wordnet，与普林斯顿 WordNet 对齐 | 各库不同：CC BY、CC BY-SA、MIT、WordNet 许可等 | 可，逐库核对 |
| Concepticon [47]，CLICS [48]，IDS [49]，Lexibank [50]，NorthEuraLex [51] | 概念表、共词化网络、多语对照词表 | CC BY 4.0 | 可 |
| WOLD 借词库 [52] | 各语言词汇的借词标注 | CC BY 3.0 DE | 可 |
| ConceptNet [53] | 多语常识关系图 | CC BY-SA 4.0 | 可，须以相同方式共享 |
| BabelNet [54] | 多语语义网络 | BabelNet 非商业许可 | 否，仅供查阅 |
| CC-CEDICT [55]，CC-Canto [56] | 汉英、粤英词典 | CC BY-SA 4.0，CC BY-SA 3.0 | 可 |
| 粵典 [57] | 粤语词典 | 非商业开放资料授权 1.0 | 否，仅供查阅 |
| JMdict [58] | 日英词典 | CC BY-SA 4.0 | 可 |
| 韩国语基础词典 [59] | 韩语词典，多语释义 | CC BY-SA，允许商用，页面未写版本号 | 可 |
| ISO 5492、GB/T 10221 等标准 [60][61] | 感官分析术语定义 | 受版权保护 | 否，仅作核对和引用 |
| 咖啡感官词表 [19] | 110 个属性和实物参照 | 免费下载，版权归 WCR | 否，仅引用 |

多数词典带相同方式共享条款。直接并入其内容，整库须以 CC BY-SA 4.0 发布。只作核对、释义自写（现行规范的做法），可选 CC BY 4.0。

## 语言选择建议

建议 29 种语言，分属 12 个语系，清单和顺序见 languages_proposed.json。依据有四条。第一，饮食文化的分量和使用人口，覆盖亚洲、欧洲和非洲，美洲由西班牙语、葡萄牙语和英语的地区变体承担。第二，文献基础，优先已有感官词研究的语言：日语和汉语的质地词 [8][10]，韩语与汉英日词表的对照 [62]，越南语与法语的质地描述对比 [63]，印地语的质地词表 [64]，波斯语和老挝语的味觉词 [2]。第三，三种在感官语言研究中有名的小语言：嘉海语 [3]、乌姆皮拉语和加纳的西乌语（Siwu），后两种都在 20 语样本内 [2]。第四，开放资源：前 26 种在 Kaikki 都有词典提取，三种小语言没有，只能依论文手工建卡。

相对草案的改动：去掉波兰语、希腊语、希伯来语；马来语并入印尼语作地区变体；新增老挝语、西乌语、乌姆皮拉语；宏语言代码改为个体语言代码（arb、pes、swh）。英语排第二，用来检验锚点偏差。

## 风险与空白

读取深度有限。只有 [2] 和 [23] 的数字来自全文（经工具摘要），其余多为摘要或题录，引用具体数字前应对照原文。

未能核实、因此没有引用的线索：英语者说不出咖啡气味的实验，辣椒词在旧大陆传播的定量研究，Dravnieks 气味图谱和 ASTM DS66，清酒和茶的风味轮论文，ISO 5492 的各国译本（NF、DIN、JIS Z 8144、KS），Myers 1904 的味觉词调查，DREAM 挑战的描述词数目。四语比较 [11] 的各语言词数未读到全文。

暴露程度没有现成数据源，需自定指标，例如来源作物或食品在当地的种植、贸易和食用历史。古生物语言学用原始语里的辣椒词追溯这种作物的历史 [65]，说明词与暴露的关系可以量化。

三种小语言没有开放词汇数据，建卡前需取得原作者的数据或许可。辣、麻、凉等化学体感词，本次没有检索到专门的跨语言文献。

## 参考文献

每条末尾标注本次调研的读取深度。

[1] Levinson, S. C., & Majid, A. (2014). Differential ineffability and the senses. Mind & Language, 29(4), 407-427. https://doi.org/10.1111/mila.12057 〔仅核对题录〕

[2] Majid, A., Roberts, S. G., Cilissen, L., et al. (2018). Differential coding of perception in the world's languages. Proceedings of the National Academy of Sciences, 115(45), 11369-11376. https://doi.org/10.1073/pnas.1720419115 〔已读全文（经工具摘要）〕

[3] Majid, A., & Burenhult, N. (2014). Odors are expressible in language, as long as you speak the right language. Cognition, 130(2), 266-270. https://doi.org/10.1016/j.cognition.2013.11.004 〔已读摘要〕

[4] Burenhult, N., & Majid, A. (2011). Olfaction in Aslian ideology and language. The Senses and Society, 6(1), 19-29. https://doi.org/10.2752/174589311X12893982233597 〔已读摘要〕

[5] Wnuk, E., & Majid, A. (2014). Revisiting the limits of language: the odor lexicon of Maniq. Cognition, 131(1), 125-138. https://doi.org/10.1016/j.cognition.2013.12.008 〔仅核对题录〕

[6] Arshamian, A., Gerkin, R. C., Kruspe, N., et al. (2022). The perception of odor pleasantness is shared across cultures. Current Biology, 32(9), 2061-2066.e3. https://doi.org/10.1016/j.cub.2022.02.062 〔已读摘要〕

[7] Yoshikawa, S., Nishimaru, S., Tashiro, T., & Yoshida, M. (1970). Collection and classification of words for description of food texture, I: collection of words. Journal of Texture Studies, 1(4), 437-442. https://doi.org/10.1111/j.1745-4603.1970.tb00742.x 〔仅核对题录〕

[8] Hayakawa, F., Ioku, K., Akuzawa, S., et al. (2005). Collection of Japanese texture terms (Studies on Japanese texture terms part 1). Nippon Shokuhin Kagaku Kogaku Kaishi, 52(8), 337-346. https://doi.org/10.3136/nskkk.52.337 〔已读摘要〕

[9] Hayakawa, F., Kazami, Y., Nishinari, K., et al. (2013). Classification of Japanese texture terms. Journal of Texture Studies, 44(2), 140-159. https://doi.org/10.1111/jtxs.12006 〔已读摘要〕

[10] Hayakawa, Chen, Wang, et al. (2004). Collection and classification of Chinese texture terms (Studies on Chinese texture terms part 1). Nippon Shokuhin Kagaku Kogaku Kaishi. https://doi.org/10.3136/nskkk.51.131 〔已读摘要〕

[11] Nishinari, K., Hayakawa, F., Xia, C.-F., et al. (2008). Comparative study of texture terms: English, French, Japanese and Chinese. Journal of Texture Studies, 39(5), 530-568. https://doi.org/10.1111/j.1745-4603.2008.00157.x 〔已读摘要〕

[12] ISO 11036:2020. Sensory analysis, methodology, texture profile. International Organization for Standardization. https://www.iso.org/standard/76668.html 〔未读原文〕

[13] Szczesniak, A. S. (1963). Classification of textural characteristics. Journal of Food Science, 28(4), 385-389. https://doi.org/10.1111/j.1365-2621.1963.tb00215.x 〔仅核对题录〕

[14] Backhouse, A. E. (1994). The lexical field of taste: a semantic study of Japanese taste terms. Cambridge University Press. https://doi.org/10.1017/CBO9780511554322 〔仅核对题录〕

[15] Enfield, N. J. (2011). Taste in two tongues: a Southeast Asian study of semantic convergence. The Senses and Society, 6(1), 30-37. https://doi.org/10.2752/174589311X12893982233632 〔仅核对题录〕

[16] O'Mahony, M., & Ishii, R. (1986). A comparison of English and Japanese taste languages: taste descriptive methodology, codability and the umami taste. British Journal of Psychology, 77(2), 161-174. https://doi.org/10.1111/j.2044-8295.1986.tb01991.x 〔仅核对题录〕

[17] Meilgaard, M. C., Dalgliesh, C. E., & Clapperton, J. F. (1979). Beer flavour terminology. Journal of the Institute of Brewing, 85(1), 38-42. https://doi.org/10.1002/j.2050-0416.1979.tb06826.x 〔仅核对题录〕

[18] Noble, A. C., Arnold, R. A., Buechsenstein, J., et al. (1987). Modification of a standardized system of wine aroma terminology. American Journal of Enology and Viticulture, 38(2), 143-146. https://doi.org/10.5344/ajev.1987.38.2.143 〔仅核对题录〕

[19] World Coffee Research (2017). Sensory lexicon, version 2.0. Developed with the Sensory Analysis Center, Kansas State University. https://worldcoffeeresearch.org/resources/sensory-lexicon 〔已读其网页〕

[20] Chambers, E., Sanchez, K., Phan, U. X. T., et al. (2016). Development of a "living" lexicon for descriptive sensory analysis of brewed coffee. Journal of Sensory Studies, 31(6), 465-480. https://doi.org/10.1111/joss.12237 〔仅核对题录〕

[21] Lawless, L. J. R., & Civille, G. V. (2013). Developing lexicons: a review. Journal of Sensory Studies, 28(4), 270-281. https://doi.org/10.1111/joss.12050 〔仅核对题录〕

[22] Winter, B. (2019). Sensory linguistics: language, perception, and metaphor. John Benjamins (Converging Evidence in Language and Communication Research 20). https://doi.org/10.1075/celcr.20 〔仅核对题录〕

[23] Haspelmath, M. (2008). Loanword typology: steps toward a systematic cross-linguistic study of lexical borrowability. In Aspects of language contact, from p. 43. Mouton de Gruyter. https://doi.org/10.1515/9783110206043.43 〔已读全文（经工具摘要）〕

[24] Ikeda, K. (2002). New seasonings (English translation of the 1909 paper). Chemical Senses, 27(9), 847-849. https://doi.org/10.1093/chemse/27.9.847 〔仅核对题录〕

[25] Majid, A., & Kruspe, N. (2018). Hunter-gatherer olfaction is special. Current Biology, 28(3), 409-413.e2. https://doi.org/10.1016/j.cub.2017.12.014 〔已读摘要〕

[26] Kruspe & Majid (2022). The linguistics of odour in Semaq Beri and Semelai, two Austroasiatic languages of the Malay Peninsula. Studies in Language. https://doi.org/10.1075/sl.22004.kru 〔已读摘要〕

[27] Cameron, Anderson, & Møller (2016). The accuracy, consistency, and speed of odor and picture naming. Chemosensory Perception. https://doi.org/10.1007/s12078-016-9204-4 〔已读摘要〕

[28] Olofsson, J. K., & Gottfried, J. A. (2015). The muted sense: neurocognitive limitations of olfactory language. Trends in Cognitive Sciences, 19(6), 314-321. https://doi.org/10.1016/j.tics.2015.04.007 〔已读摘要〕

[29] Croijmans, I., & Majid, A. (2016). Not all flavor expertise is equal: the language of wine and coffee experts. PLOS ONE, 11(6), e0155845. https://doi.org/10.1371/journal.pone.0155845 〔已读摘要〕

[30] Majid, A., Burenhult, N., Stensmyr, M., de Valk, J., & Hansson, B. S. (2018). Olfactory language and abstraction across cultures. Philosophical Transactions of the Royal Society B, 373(1752), 20170139. https://doi.org/10.1098/rstb.2017.0139 〔已读摘要〕

[31] Cook, R., Kay, P., & Regier, T. The World Color Survey data archives. University of California, Berkeley. https://linguistics.berkeley.edu/wcs/data.html 〔已读其网页〕

[32] Kay, P., & Regier, T. (2003). Resolving the question of color naming universals. Proceedings of the National Academy of Sciences, 100(15), 9085-9089. https://doi.org/10.1073/pnas.1532837100 〔已读摘要〕

[33] Hanada (2019). Food-texture dimensions expressed by Japanese onomatopoeic words. Journal of Texture Studies. https://doi.org/10.1111/jtxs.12499 〔已读摘要〕

[34] Dingemanse, M. (2012). Advances in the cross-linguistic study of ideophones. Language and Linguistics Compass, 6(10), 654-672. https://doi.org/10.1002/lnc3.361 〔仅核对题录〕

[35] Antmann, G., Ares, G., Varela, P., et al. (2011). Consumers' texture vocabulary: results from a free listing study in three Spanish-speaking countries. Food Quality and Preference, 22(1), 165-172. https://doi.org/10.1016/j.foodqual.2010.09.007 〔仅核对题录〕

[36] Drake, B. (1989). Sensory textural/rheological properties: a polyglot list. Journal of Texture Studies, 20(1), 1-27. https://doi.org/10.1111/j.1745-4603.1989.tb00417.x 〔已读摘要〕

[37] Kumar & Chambers (2019). Understanding the terminology for snack foods and their texture by consumers in four languages: a qualitative study. Foods, 8(10), 484. https://doi.org/10.3390/foods8100484 〔已读摘要〕

[38] Miles, A., & Bechhofer, S. (Eds.) (2009). SKOS simple knowledge organization system reference. W3C Recommendation. https://www.w3.org/TR/skos-reference/ 〔已读其网页〕

[39] Lynott, D., Connell, L., Brysbaert, M., Brand, J., & Carney, J. (2020). The Lancaster sensorimotor norms: multidimensional measures of perceptual and action strength for 40,000 English words. Behavior Research Methods, 52(3), 1271-1291. https://doi.org/10.3758/s13428-019-01316-z 〔仅核对题录〕

[40] Chen, I.-H., Zhao, Q., Long, Y., Lu, Q., & Huang, C.-R. (2019). Mandarin Chinese modality exclusivity norms. PLOS ONE, 14(2), e0211336. https://doi.org/10.1371/journal.pone.0211336 〔仅核对题录〕

[41] Speed, L. J., & Majid, A. (2017). Dutch modality exclusivity norms: simulating perceptual modality in space. Behavior Research Methods, 49(6), 2204-2218. https://doi.org/10.3758/s13428-017-0852-3 〔仅核对题录〕

[42] Wiktionary contributors. Wiktionary, the free dictionary. Wikimedia Foundation. https://en.wiktionary.org/wiki/Wiktionary:Copyrights 〔已读其网页〕

[43] Ylonen, T. Kaikki.org: machine-readable dictionaries extracted from Wiktionary with Wiktextract. https://kaikki.org/dictionary/ 〔已读其网页〕

[44] Ylonen, T. (2022). Wiktextract: Wiktionary as machine-readable structured data. Proceedings of LREC 2022. https://aclanthology.org/2022.lrec-1.140/ 〔仅核对题录〕

[45] Bond, F., & Foster, R. (2013). Linking and extending an open multilingual wordnet. Proceedings of ACL 2013. Data: Open Multilingual Wordnet, https://omwn.org/omw1.html https://aclanthology.org/P13-1133/ 〔已读其网页〕

[46] Open English Wordnet Community. Open English Wordnet. https://en-word.net/ 〔已读其网页〕

[47] CLLD Concepticon, a resource for the linking of concept lists. Max Planck Institute for Evolutionary Anthropology. https://concepticon.clld.org/ 〔已读其网页〕

[48] Rzymski, C., Tresoldi, T., Greenhill, S. J., et al. (2020). The database of cross-linguistic colexifications, reproducible analysis of cross-linguistic polysemies. Scientific Data, 7, 13. Data: https://clics.clld.org/ https://doi.org/10.1038/s41597-019-0341-x 〔已读其网页〕

[49] Key, M. R., & Comrie, B. (Eds.). The intercontinental dictionary series. Max Planck Institute for Evolutionary Anthropology. https://ids.clld.org/ 〔已读其网页〕

[50] List, J.-M., Forkel, R., Greenhill, S. J., et al. (2022). Lexibank, a public repository of standardized wordlists with computed phonological and lexical features. Scientific Data, 9, 316. Data: https://lexibank.clld.org/ https://doi.org/10.1038/s41597-022-01432-0 〔已读其网页〕

[51] Dellert, J., Daneyko, T., Münch, A., et al. (2020). NorthEuraLex: a wide-coverage lexical database of Northern Eurasia. Language Resources and Evaluation, 54(1), 273-301. Data: https://github.com/lexibank/northeuralex https://doi.org/10.1007/s10579-019-09480-6 〔已读其网页〕

[52] Haspelmath, M., & Tadmor, U. (Eds.) (2009). Loanwords in the world's languages: a comparative handbook. De Gruyter Mouton. Data: World Loanword Database (WOLD), https://wold.clld.org/ https://doi.org/10.1515/9783110218442 〔已读其网页〕

[53] Speer, R., Chin, J., & Havasi, C. (2017). ConceptNet 5.5: an open multilingual graph of general knowledge. Proceedings of the AAAI Conference on Artificial Intelligence, 31(1). https://doi.org/10.1609/aaai.v31i1.11164 〔已读其网页〕

[54] Navigli, R., & Ponzetto, S. P. (2012). BabelNet: the automatic construction, evaluation and application of a wide-coverage multilingual semantic network. Artificial Intelligence, 193, 217-250. Licence: https://babelnet.org/full-license https://doi.org/10.1016/j.artint.2012.07.001 〔已读其网页〕

[55] CC-CEDICT, community Chinese-English dictionary, distributed by MDBG. https://www.mdbg.net/chinese/dictionary?page=cc-cedict 〔已读其网页〕

[56] CC-Canto, Cantonese-English dictionary. Pleco Software. https://cantonese.org/ 〔已读其网页〕

[57] 粵典 words.hk, Cantonese dictionary. 香港辭書有限公司. https://words.hk/base/hoifong/ 〔已读其网页〕

[58] Electronic Dictionary Research and Development Group. JMdict, Japanese-multilingual dictionary. https://www.edrdg.org/edrdg/licence.html 〔已读其网页〕

[59] National Institute of Korean Language. Korean basic dictionary (한국어기초사전, KRDict). https://krdict.korean.go.kr/eng/kboardPolicy/copyRightTermsInfo 〔已读其网页〕

[60] ISO 5492:2008. Sensory analysis, vocabulary. International Organization for Standardization. https://www.iso.org/standard/38051.html 〔未读原文〕

[61] GB/T 10221-2021 感官分析 术语. 国家市场监督管理总局, 国家标准化管理委员会. https://openstd.samr.gov.cn/bzgk/gb/ 〔未读原文〕

[62] Kim & Lee (2016). Korean consumer evaluation of various foods using four different texture lexicons. Journal of Sensory Studies. https://doi.org/10.1111/joss.12215 〔已读摘要〕

[63] Blancher, Chollet, Kesteloot, et al. (2007). French and Vietnamese: how do they describe texture characteristics of the same food? A case study with jellies. Food Quality and Preference. https://doi.org/10.1016/j.foodqual.2006.07.006 〔仅核对题录〕

[64] Kumar & Chambers (2019). Lexicon for multiparameter texture assessment of snack and snack-like foods in English, Spanish, Chinese, and Hindi. Journal of Sensory Studies. https://doi.org/10.1111/joss.12500 〔已读摘要〕

[65] Brown, C. H., Clement, C. R., Epps, P., Luedeling, E., & Wichmann, S. (2013). The paleobiolinguistics of domesticated chili pepper (Capsicum spp.). Ethnobiology Letters, 4, 1-11. https://doi.org/10.14237/ebl.4.2013.2 〔仅核对题录〕
