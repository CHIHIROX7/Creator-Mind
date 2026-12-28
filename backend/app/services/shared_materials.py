"Read-only site knowledge cards a"

"nd curated open-resource entry p"
"oints."

CATEGORIES = ["音乐", "美术", "人文历史", "科技"]

# fmt: off
CATALOG = [
    (
        "music-rhythm",
        "音乐",
        "节拍、节奏与速度入门",
        "https://en.wikibooks.org/wiki/Music_Theory",
        "https://en.wikibooks.org/wiki/Copyright",
        "外部维基教科书文字通常为 CC BY-SA 4.0，须保留署名及相同许可；具体页面及媒体另查标注。",
        (
            '节拍是对时间的规则组织，节奏是声音与停顿在时间中的具体安'
            '排，速度描述节拍进行的快慢。这三个概念相关但'
            '不相同：相同速度下可以出现不同节奏，同一种节奏也可以用不'
            '同速度演奏。分析音乐时可以先描述拍点与重音，'
            '再说明声音持续和停顿的分布。教学可以采用拍手、数拍或比较'
            '口语重音等基本练习。本文只介绍基础概念，不包'
            '含歌曲旋律、录音或乐谱。写作可围绕‘为什么节奏让人感到运'
            '动’展开，并区分主观听感与可以观察的时间结构'
            "。"
        ),
    ),
    (
        "music-timbre",
        "音乐",
        "音色与乐器分类观察卡",
        "https://www.si.edu/openaccess",
        "https://www.si.edu/openaccess/faq",
        "史密森学会仅明确标为 CC0 的条目可依该许可使用；录音、商标及其他第三方权利不当然开放。",
        (
            '音色使人们能够区分不同声源，即使它们的音高和响度相近。声'
            '源的振动方式、共鸣结构以及声音随时间的变化都'
            '会影响音色。观察乐器可以从发声材料与激发方式入手，例如弦'
            '的振动、空气柱振动或膜的振动。乐器分类是理解'
            '音乐文化的一种工具，不能代替对具体演奏传统的了解。介绍馆'
            '藏乐器时，应同时记录名称、地区、年代和收藏机'
            "构；不知道的内容应注明未详，不根据外观推断。此卡提供文字研究方向，不收录任何音乐录音。"
        ),
    ),
    (
        "art-looking",
        "美术",
        "如何观察一幅绘画",
        "https://www.metmuseum.org/art/collection",
        "https://www.metmuseum.org/hubs/open-access",
        "The Met 标记为 Open Access 的公共领域作品图像及开放数据采用 CC0；并非馆内全部内容均开放。",
        (
            '观察绘画可以分为描述、分析与解释三个阶段。描述先记录画面'
            '中可见的人物、物体、颜色和空间；分析关注构图'
            '、明暗、线条、比例及视觉重心；解释再结合作者、年代、用途'
            '与历史背景提出理解。避免把个人感受直接写成作'
            '者意图，也不要仅凭画风判断真伪。整理素材时应保留作品名称'
            '、作者、创作时间、媒介、馆藏编号及来源链接。'
            '对公共领域图像也建议保留来源信息，便于读者核查。这套方法'
            '适合创作展览导读、审美入门文章或作品比较图解'
            "。"
        ),
    ),
    (
        "art-open",
        "美术",
        "博物馆开放图像使用清单",
        "https://www.si.edu/openaccess",
        "https://www.si.edu/openaccess/faq",
        "仅对明确标记 CC0 的数字资产适用开放政策；人格权、商标权和第三方内容仍需单独判断。",
        (
            '选用博物馆图像时，先定位具体藏品页，再查看该数字资产的权'
            '利标记，而不是只看网站是否免费开放。下载前记'
            '录名称、作者、机构、藏品编号、图像地址和许可地址。CC0'
            ' 表示权利人尽可能放弃相关版权限制，但不自动'
            '解决画面涉及的商标、隐私或第三方权利。编辑图像时可记录裁'
            '剪、色彩调整或标注，便于说明哪些处理属于后期'
            "加工。发布前检查图像是否仍准确传达原作信息。此卡可用来生成团队素材使用流程图。"
        ),
    ),
    (
        "history-source",
        "人文历史",
        "历史材料的一手与二手来源",
        "https://www.europeana.eu/en",
        ("https://www.europeana.eu/en/rights/usage-guidelines-for-metadata"),
        "Europeana 描述性元数据为 CC0；藏品图像、文本和影音的许可须逐项查看。",
        (
            '一手材料通常指研究对象所处时期或事件过程中形成的记录，如'
            '书信、日记、档案与器物；二手研究则对这些记录'
            '进行整理和解释。两者的区分与具体研究问题有关，并不是简单'
            '的质量排名。阅读材料时应记录形成时间、作者身'
            '份、面向的受众以及保存与传播过程。同一事件的不同记录可能'
            '反映不同位置和目的。写作时应区分材料直接记载'
            '的内容、研究者的解释和自己的推断。建立时间线时，必须把日'
            '期与具体事件对应，无法确定的时间应注明范围或'
            "不详。"
        ),
    ),
    (
        "history-metadata",
        "人文历史",
        "数字馆藏与历史时间线整理",
        "https://www.europeana.eu/en/collections",
        ("https://www.europeana.eu/en/rights/usage-guidelines-for-metadata"),
        "元数据 CC0 不等于关联数字对象也采用 CC0；复用原件前查看条目权利声明。",
        (
            '数字馆藏把分散在机构中的对象与描述信息联系起来。整理历史'
            '专题时，可以先确定主题与时间范围，再收集对象'
            '名称、创作者、形成时间、地点和持有机构。每个时间线节点应'
            '对应具体来源，不能因为两件事先后发生就直接认'
            '定因果。遇到不同纪年、约略年代或版本差异时，应保留原始记'
            '载并说明转换方法。共享元数据有助于发现材料，'
            "但研究结论仍需要回到对象和上下文。素材笔记应同时保存来源链接和访问日期。"
        ),
    ),
    (
        "tech-python",
        "科技",
        "Python 数据处理的基本流程",
        "https://docs.python.org/zh-cn/3/tutorial/",
        "https://docs.python.org/3/license.html",
        ("Python 文档依 PSF 许可；文档中的示例代码另有 PSF 与 "
         "0BSD 双重许可说明，复用时查看具体条款。"),
        (
            '一个常见的数据处理流程包括明确问题、读取数据、检查质量、'
            '转换结构、计算结果和解释输出。先检查缺失值、'
            '重复记录、字段类型与计量单位，再选择处理方法。程序运行成'
            '功并不意味着结论正确：还需要确认输入是否完整'
            '、假设是否合理、统计口径是否一致。记录处理步骤有助于复现'
            '结果，也方便团队成员定位错误。Python '
            '提供多种文本和数据结构操作工具，但具体项目应根据规模选择'
            '依赖。此卡适用于流程图、技术说明与数据素养入'
            "门写作。"
        ),
    ),
    (
        "tech-evidence",
        "科技",
        "检索增强生成与证据引用入门",
        "https://docs.python.org/zh-cn/3/library/json.html",
        "https://docs.python.org/3/license.html",
        "外部 Python 文档适用其许可；本卡为本站独立编写的基础知识说明，不是该文档翻译。",
        (
            '检索增强生成先查找相关材料，再把问题与材料交给语言模型组'
            '织回答。检索结果不是事实保证：来源可能过时、'
            '片段可能缺少上下文，模型也可能误解材料。一个可追溯的系统'
            '应保留资料标题、链接或文档标识、证据片段、引'
            '用编号和检索时间。结构化输出可以帮助程序检查字段和类型，'
            '但格式正确不能证明语义正确。判断事实应区分明'
            "确支持、明确矛盾与证据不足；没有找到依据时不应直接认定内容错误。"
        ),
    ),
]

# Short, independently written reading guides. External links are discovery
# portals; each linked item has its own rights statement and is not mirrored.
TOPICS = {
    "音乐": [
        "旋律动机与主题发展", "和弦进行与调性感", "音阶与调式的听辨", "拍号与重音组织",
        "切分节奏与律动", "复调与主调织体", "配器中的音域分工", "人声类型与合唱编制",
        "电影配乐如何塑造情绪", "民间音乐的口传与变体", "音乐记谱与演奏实践", "录音技术改变聆听方式",
        "即兴演奏与规则", "音乐中的重复与对比", "电子音乐的声音设计", "音乐档案与元数据",
    ],
    "美术": [
        "构图中的视觉重心", "色彩关系与情绪表达", "线条、形状与空间", "材料如何影响作品语言",
        "肖像画中的身份表达", "风景画与观看方式", "版画的复制与传播", "雕塑中的体量和空间",
        "摄影取景与叙事", "艺术作品的保存与修复", "展览标签如何组织理解", "图像来源与版权记录",
        "抽象艺术的观察方法", "公共艺术与城市空间", "视觉符号的文化语境", "设计草图到成品的迭代",
    ],
    "人文历史": [
        "口述史的提问与记录", "历史地图如何提供线索", "档案目录与检索策略", "纪念物与集体记忆",
        "日常器物中的生活史", "迁徙路线与人口变化", "城市街区的历史层次", "报刊材料与时代语境",
        "时间线中的因果与先后", "历史照片的来源核查", "博物馆藏品的上下文", "不同史料之间的相互印证",
        "历史叙事中的视角选择", "地方志与社区记忆", "古代交通与区域交流", "数字人文的资料整理",
    ],
    "科技": [
        "算法步骤与复杂度直觉", "数据结构如何组织信息", "软件测试与边界情况", "版本控制与协作记录",
        "网络协议与分层思想", "数据库表与关系建模", "传感器数据的误差来源", "机器学习的训练与评估",
        "人工智能输出的证据边界", "信息安全中的威胁建模", "开源软件许可与依赖", "人机交互中的反馈设计",
        "代码可读性与维护成本", "可视化选择如何影响判断", "云服务与数据流向", "无障碍技术与包容设计",
    ],
    "生物": [
        "细胞结构与功能分工", "DNA信息与蛋白质合成", "遗传与环境的共同作用", "自然选择与种群变化",
        "生态系统中的能量流动", "食物网与物质循环", "微生物与人类生活", "免疫系统的识别与响应",
        "神经元与信号传递", "植物的光合作用", "动物行为的观察方法", "生物多样性与栖息地",
        "病毒与宿主关系", "实验对照与变量控制", "显微观察与尺度", "生物数据的伦理使用",
    ],
    "物理": [
        "速度、加速度与运动描述", "力与运动状态变化", "能量转化与守恒", "波长、频率与波动",
        "光的反射和折射", "电路中的电压与电流", "磁场与电磁感应", "热传递的三种方式",
        "压力与流体现象", "简谐振动与共振", "测量误差与有效数字", "模型假设与适用范围",
        "碰撞中的动量变化", "透镜成像与观察", "声波与空间传播", "从实验数据到物理规律",
    ],
    "化学": [
        "原子结构与元素周期性", "化学键与物质性质", "化学反应中的质量关系", "溶液浓度与配制",
        "酸碱反应与指示剂", "氧化还原与电子转移", "反应速率的影响因素", "化学平衡的动态观点",
        "热化学与能量变化", "有机分子的结构表示", "聚合物与日常材料", "实验室安全与标签",
        "分离混合物的方法", "化学测量与不确定度", "绿色化学的设计原则", "从现象提出可检验解释",
    ],
    "数学": [
        "比例关系与尺度变化", "函数图像表达的关系", "方程求解与等价变形", "几何证明的逻辑链",
        "概率模型与随机性", "统计平均数的适用范围", "抽样偏差与数据解释", "数列中的规律与递推",
        "微积分中的变化率", "矩阵表示与线性变换", "图论中的节点与路径", "优化问题与约束条件",
        "误差传播与有效精度", "数学建模的假设选择", "反例如何检验命题", "图表阅读与坐标尺度",
    ],
    "地理": [
        "地图投影与空间失真", "地形如何影响水系", "气候图中的季节信息", "城市热岛与地表覆盖",
        "海岸线变化与过程", "人口金字塔的结构", "交通网络与可达性", "遥感影像的颜色含义",
        "土地利用与区域变化", "灾害风险与暴露度", "河流流域与上下游联系", "纬度经度与位置表达",
        "农业分布与自然条件", "区域边界与统计口径", "地理数据的比例尺", "人地关系与地方感",
    ],
    "文学": [
        "叙述视角如何分配信息", "人物塑造与行动动机", "意象的重复与变化", "诗歌节奏与分行",
        "文本中的时间结构", "对话与潜台词", "文学改编与媒介转换", "文体选择与读者期待",
        "叙事空间与场景功能", "版本差异与校勘", "公共领域文本的阅读路径", "翻译中的语气取舍",
        "讽刺与反讽的识别", "民间故事的流传变体", "作者、文本与历史语境", "文学评论中的证据引用",
    ],
    "社会科学": [
        "问卷题目与测量偏差", "访谈提纲与追问方式", "相关关系不等于因果", "样本选择与代表性",
        "社会网络中的关系结构", "制度如何影响个体选择", "群体规范与行为变化", "人口统计口径的比较",
        "实验研究中的对照组", "观察研究与研究者位置", "公共政策的目标和权衡", "调查数据的隐私保护",
        "媒体框架与议题呈现", "社会分层与流动", "跨文化比较的边界", "定性编码与主题归纳",
    ],
    "环境": [
        "碳循环与温室气体", "能源结构与电力来源", "生命周期评价的边界", "城市废弃物的去向",
        "水资源压力与流域", "空气质量指标如何阅读", "生态修复与长期监测", "可再生能源的间歇性",
        "气候趋势与天气事件", "海洋塑料与采样方法", "森林覆盖与碳储存", "环境正义与风险分布",
        "食物系统中的损耗", "节能措施与反弹效应", "自然保护区的连通性", "环境数据的时间尺度",
    ],
    "建筑与设计": [
        "建筑平面与动线组织", "采光方向与空间体验", "结构体系与受力路径", "建筑材料的生命周期",
        "街道尺度与步行感受", "公共空间的可达性", "信息图表的阅读顺序", "网格系统与版面层级",
        "字体选择与信息识别", "色彩对比与可读性", "产品原型与用户反馈", "服务流程中的触点",
        "无障碍环境的细节", "传统建筑与气候适应", "城市更新与社区参与", "设计方案的取舍记录",
    ],
}

RESOURCE_GUIDES = {
    "音乐": ("https://en.wikibooks.org/wiki/Music_Theory", "https://en.wikibooks.org/wiki/Copyright", "Wikibooks 页面通常采用 CC BY-SA；请以具体页面和媒体的权利标记为准。"),
    "美术": ("https://www.metmuseum.org/art/collection", "https://www.metmuseum.org/hubs/open-access", "The Met 仅明确标为 Open Access 的对象适用 CC0；其他作品逐项查看。"),
    "人文历史": ("https://www.europeana.eu/en/collections", "https://www.europeana.eu/en/rights/usage-guidelines-for-metadata", "Europeana 元数据 CC0 不代表关联图像、文字和影音均开放。"),
    "科技": ("https://docs.python.org/zh-cn/3/tutorial/", "https://docs.python.org/3/license.html", "Python 文档与示例代码的许可范围不同，复用时按原页面说明核对。"),
    "生物": ("https://openstax.org/books/biology/pages/index", "https://creativecommons.org/licenses/by/4.0/", "OpenStax Biology 标注 CC BY 4.0；图表等内容仍应查看页面署名。"),
    "物理": ("https://openstax.org/books/college-physics-2e/pages/index", "https://help.openstax.org/s/article/Licensing-information-for-OpenStax-textbooks", "OpenStax 教材的具体许可可能因书目而异，请查看书籍前言和页面署名。"),
    "化学": ("https://openstax.org/books/chemistry-2e/pages/index", "https://help.openstax.org/s/article/Licensing-information-for-OpenStax-textbooks", "OpenStax 教材的具体许可可能因书目而异，请查看书籍前言和页面署名。"),
    "数学": ("https://openstax.org/subjects/math", "https://help.openstax.org/s/article/Licensing-information-for-OpenStax-textbooks", "OpenStax 多数教材采用 CC BY-NC-SA；引用或改编时遵守对应书籍条款。"),
    "地理": ("https://science.nasa.gov/earth/", "https://www.nasa.gov/nasa-brand-center/images-and-media/", "NASA 素材通常可用于教育和信息传播，第三方素材、人物和标识另有条件。"),
    "文学": ("https://www.gutenberg.org/ebooks/", "https://www.gutenberg.org/policy/terms_of_use", "Project Gutenberg 条目公版状态依司法辖区而异；核对具体电子书许可和本地法律。"),
    "社会科学": ("https://openstax.org/subjects/social-sciences", "https://help.openstax.org/s/article/Licensing-information-for-OpenStax-textbooks", "OpenStax 教材通常采用 CC BY-NC-SA；具体书籍及插图条款需逐页核对。"),
    "环境": ("https://science.nasa.gov/earth/", "https://www.nasa.gov/nasa-brand-center/images-and-media/", "NASA 页面注明第三方版权的素材不随 NASA 内容开放。"),
    "建筑与设计": ("https://www.si.edu/openaccess", "https://www.si.edu/openaccess/faq", "Smithsonian 仅明确标为 CC0 的数字资产适用开放政策；其他权利逐项查看。"),
}

STUDY_FRAMES = {
    "音乐": "从声音、时间组织和演奏情境三个角度观察，并用一段自己的话说明听到的现象。",
    "美术": "先描述可见形式，再结合媒介、用途和语境解释；把观察到的内容与个人判断分开。",
    "人文历史": "记录材料形成时间、作者或机构和保存背景，再区分原始记录、后续解释与自己的推断。",
    "科技": "明确问题、输入和限制条件，记录实现或验证过程，并说明结果不能支持哪些结论。",
    "生物": "从结构、功能、环境和证据来源切入，避免把单个例子直接推广到所有生物。",
    "物理": "先定义观察量和单位，再说明模型假设、变量关系以及测量的不确定性。",
    "化学": "从粒子或反应过程解释可观察现象，同时标明实验条件与安全要求。",
    "数学": "定义对象和条件，展示推理步骤，再用边界情况或反例检查结论。",
    "地理": "结合位置、尺度和时间变化阅读资料，注明地图或统计数据的口径。",
    "文学": "关注文本形式、叙述选择和历史语境，并用具体文本细节支撑解释。",
    "社会科学": "说明研究问题、样本与方法，注意相关性、因果解释和研究伦理的区别。",
    "环境": "同时标明空间范围、时间尺度和指标定义，讨论影响及其分布，不把单一指标当成全部结论。",
    "建筑与设计": "从使用者、空间或信息结构出发，比较方案取舍，并说明可观察的设计依据。",
}

TOPIC_LIMITS = {"音乐": 14, "环境": 14, "建筑与设计": 14}

for category, all_titles in TOPICS.items():
    source_url, license_url, terms = RESOURCE_GUIDES[category]
    for index, title in enumerate(all_titles[:TOPIC_LIMITS.get(category, 15)], start=1):
        key = f"guide-{list(TOPICS).index(category) + 1:02d}-{index:02d}"
        content = (
            f"本卡主题：{title}。{STUDY_FRAMES[category]}\n\n"
            f"探究建议：围绕“{title}”提出一个可以从资料或实例中回答的问题；记录关键概念、证据出处和仍不确定之处。"
            "本卡是原创学习导读，不代替专业教材或原始资料。"
        )
        CATALOG.append((key, category, title, source_url, license_url, terms, content))

# fmt: on

VERIFIED_LINKS = {'art-open': ('https://www.metmuseum.org/hubs/open-access', 'https://www.metmuseum.org/hubs/open-access', 'The Met 仅标记 Open Access 的对象适用 CC0；逐项核对藏品。'), 'guide-05-01': ('https://openstax.org/books/biology-2e/pages/4-1-studying-cells', 'https://creativecommons.org/licenses/by/4.0/', 'OpenStax Biology 2e 文字 CC BY 4.0；插图署名逐项查看。'), 'guide-12-01': ('https://en.wikipedia.org/wiki/Carbon_cycle', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'music-rhythm': ('https://en.wikipedia.org/wiki/Rhythm', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'music-timbre': ('https://en.wikipedia.org/wiki/Timbre', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'tech-evidence': ('https://en.wikipedia.org/wiki/Retrieval-augmented_generation', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-01': ('https://en.wikipedia.org/wiki/Motif_%28music%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-02': ('https://en.wikipedia.org/wiki/Chord_progression', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-04': ('https://en.wikipedia.org/wiki/Time_signature', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-05': ('https://en.wikipedia.org/wiki/Syncopation', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-06': ('https://en.wikipedia.org/wiki/Polyphony', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-07': ('https://en.wikipedia.org/wiki/Orchestration', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-09': ('https://en.wikipedia.org/wiki/Film_score', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-11': ('https://en.wikipedia.org/wiki/Musical_notation', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-01-12': ('https://en.wikipedia.org/wiki/Sound_recording_and_reproduction', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-02-01': ('https://en.wikipedia.org/wiki/Visual_hierarchy', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-02-10': ('https://en.wikipedia.org/wiki/Conservation_and_restoration_of_cultural_property', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-02-13': ('https://en.wikipedia.org/wiki/Abstract_art', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-02-14': ('https://en.wikipedia.org/wiki/Public_art', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-01': ('https://en.wikipedia.org/wiki/Oral_history', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-04': ('https://en.wikipedia.org/wiki/Collective_memory', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-09': ('https://en.wikipedia.org/wiki/Chronology', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-10': ('https://en.wikipedia.org/wiki/Source_criticism', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-12': ('https://en.wikipedia.org/wiki/Historical_method', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-03-14': ('https://en.wikipedia.org/wiki/Local_history', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-01': ('https://en.wikipedia.org/wiki/Algorithm', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-02': ('https://en.wikipedia.org/wiki/Data_structure', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-03': ('https://en.wikipedia.org/wiki/Software_testing', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-05': ('https://en.wikipedia.org/wiki/Protocol_stack', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-06': ('https://en.wikipedia.org/wiki/Database', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-08': ('https://en.wikipedia.org/wiki/Machine_learning', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-04-10': ('https://en.wikipedia.org/wiki/Threat_model', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-02': ('https://en.wikipedia.org/wiki/Protein_biosynthesis', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-04': ('https://en.wikipedia.org/wiki/Natural_selection', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-05': ('https://en.wikipedia.org/wiki/Energy_flow_%28ecology%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-08': ('https://en.wikipedia.org/wiki/Immune_system', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-09': ('https://en.wikipedia.org/wiki/Neuron', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-10': ('https://en.wikipedia.org/wiki/Photosynthesis', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-14': ('https://en.wikipedia.org/wiki/Scientific_control', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-05-15': ('https://en.wikipedia.org/wiki/Microscopy', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-01': ('https://en.wikipedia.org/wiki/Kinematics', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-02': ('https://en.wikipedia.org/wiki/Newton%27s_laws_of_motion', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-03': ('https://en.wikipedia.org/wiki/Conservation_of_energy', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-04': ('https://en.wikipedia.org/wiki/Wave', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-08': ('https://en.wikipedia.org/wiki/Heat_transfer', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-09': ('https://en.wikipedia.org/wiki/Fluid_dynamics', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-10': ('https://en.wikipedia.org/wiki/Harmonic_oscillator', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-11': ('https://en.wikipedia.org/wiki/Measurement_uncertainty', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-12': ('https://en.wikipedia.org/wiki/Model', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-06-15': ('https://en.wikipedia.org/wiki/Sound', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-02': ('https://en.wikipedia.org/wiki/Chemical_bond', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-03': ('https://en.wikipedia.org/wiki/Conservation_of_mass', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-04': ('https://en.wikipedia.org/wiki/Concentration', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-05': ('https://en.wikipedia.org/wiki/Acid%E2%80%93base_reaction', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-06': ('https://en.wikipedia.org/wiki/Redox', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-07': ('https://en.wikipedia.org/wiki/Reaction_rate', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-08': ('https://en.wikipedia.org/wiki/Chemical_equilibrium', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-09': ('https://en.wikipedia.org/wiki/Thermochemistry', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-10': ('https://en.wikipedia.org/wiki/Structural_formula', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-11': ('https://en.wikipedia.org/wiki/Polymer', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-12': ('https://en.wikipedia.org/wiki/Laboratory_safety', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-07-13': ('https://en.wikipedia.org/wiki/Separation_process', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-09': ('https://en.wikipedia.org/wiki/Derivative', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-10': ('https://en.wikipedia.org/wiki/Linear_map', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-11': ('https://en.wikipedia.org/wiki/Graph_theory', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-12': ('https://en.wikipedia.org/wiki/Constrained_optimization', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-13': ('https://en.wikipedia.org/wiki/Propagation_of_uncertainty', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-08-15': ('https://en.wikipedia.org/wiki/Counterexample', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-01': ('https://en.wikipedia.org/wiki/Map_projection', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-04': ('https://en.wikipedia.org/wiki/Urban_heat_island', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-05': ('https://en.wikipedia.org/wiki/Coastal_erosion', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-06': ('https://en.wikipedia.org/wiki/Population_pyramid', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-09': ('https://en.wikipedia.org/wiki/Land_use', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-11': ('https://en.wikipedia.org/wiki/Drainage_basin', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-12': ('https://en.wikipedia.org/wiki/Geographic_coordinate_system', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-13': ('https://en.wikipedia.org/wiki/Agricultural_geography', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-09-15': ('https://en.wikipedia.org/wiki/Scale_%28map%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-01': ('https://en.wikipedia.org/wiki/Narration', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-02': ('https://en.wikipedia.org/wiki/Characterization', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-03': ('https://en.wikipedia.org/wiki/Motif_%28narrative%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-06': ('https://en.wikipedia.org/wiki/Subtext', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-07': ('https://en.wikipedia.org/wiki/Adaptation_%28arts%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-10': ('https://en.wikipedia.org/wiki/Textual_criticism', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-10-15': ('https://en.wikipedia.org/wiki/Historical_criticism', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-01': ('https://en.wikipedia.org/wiki/Response_bias', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-03': ('https://en.wikipedia.org/wiki/Correlation_does_not_imply_causation', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-04': ('https://en.wikipedia.org/wiki/Sampling_%28statistics%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-05': ('https://en.wikipedia.org/wiki/Social_network_analysis', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-06': ('https://en.wikipedia.org/wiki/Institutional_economics', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-07': ('https://en.wikipedia.org/wiki/Social_norm', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-09': ('https://en.wikipedia.org/wiki/Treatment_and_control_groups', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-11-14': ('https://en.wikipedia.org/wiki/Social_stratification', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-03': ('https://en.wikipedia.org/wiki/Life-cycle_assessment', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-05': ('https://en.wikipedia.org/wiki/Water_scarcity', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-06': ('https://en.wikipedia.org/wiki/Air_quality_index', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-08': ('https://en.wikipedia.org/wiki/Variable_renewable_energy', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-09': ('https://en.wikipedia.org/wiki/Climate_change', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-10': ('https://en.wikipedia.org/wiki/Marine_plastic_pollution', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-12': ('https://en.wikipedia.org/wiki/Environmental_justice', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-13': ('https://en.wikipedia.org/wiki/Food_loss_and_waste', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-12-14': ('https://en.wikipedia.org/wiki/Rebound_effect_%28conservation%29', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-13-03': ('https://en.wikipedia.org/wiki/Structural_system', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-13-05': ('https://en.wikipedia.org/wiki/Walkability', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-13-09': ('https://en.wikipedia.org/wiki/Typeface', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。'), 'guide-13-13': ('https://en.wikipedia.org/wiki/Accessibility', 'https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '维基百科文字采用 CC BY-SA；复用时遵守署名及相同方式共享要求。')}

VERIFIED_SOURCE_TITLES = {'music-rhythm': 'Rhythm', 'music-timbre': 'Timbre', 'tech-evidence': 'Retrieval-augmented generation', 'guide-01-01': 'Motif (music)', 'guide-01-02': 'Chord progression', 'guide-01-04': 'Time signature', 'guide-01-05': 'Syncopation', 'guide-01-06': 'Polyphony', 'guide-01-07': 'Orchestration', 'guide-01-09': 'Film score', 'guide-01-11': 'Musical notation', 'guide-01-12': 'Sound recording and reproduction', 'guide-02-01': 'Visual hierarchy', 'guide-02-10': 'Conservation and restoration of cultural property', 'guide-02-13': 'Abstract art', 'guide-02-14': 'Public art', 'guide-03-01': 'Oral history', 'guide-03-04': 'Collective memory', 'guide-03-09': 'Chronology', 'guide-03-10': 'Source criticism', 'guide-03-12': 'Historical method', 'guide-03-14': 'Local history', 'guide-04-01': 'Algorithm', 'guide-04-02': 'Data structure', 'guide-04-03': 'Software testing', 'guide-04-05': 'Protocol stack', 'guide-04-06': 'Database', 'guide-04-08': 'Machine learning', 'guide-04-10': 'Threat model', 'guide-05-02': 'Protein biosynthesis', 'guide-05-04': 'Natural selection', 'guide-05-05': 'Energy flow (ecology)', 'guide-05-08': 'Immune system', 'guide-05-09': 'Neuron', 'guide-05-10': 'Photosynthesis', 'guide-05-14': 'Scientific control', 'guide-05-15': 'Microscopy', 'guide-06-01': 'Kinematics', 'guide-06-02': "Newton's laws of motion", 'guide-06-03': 'Conservation of energy', 'guide-06-04': 'Wave', 'guide-06-08': 'Heat transfer', 'guide-06-09': 'Fluid dynamics', 'guide-06-10': 'Harmonic oscillator', 'guide-06-11': 'Measurement uncertainty', 'guide-06-12': 'Model', 'guide-06-15': 'Sound', 'guide-07-02': 'Chemical bond', 'guide-07-03': 'Conservation of mass', 'guide-07-04': 'Concentration', 'guide-07-05': 'Acid–base reaction', 'guide-07-06': 'Redox', 'guide-07-07': 'Reaction rate', 'guide-07-08': 'Chemical equilibrium', 'guide-07-09': 'Thermochemistry', 'guide-07-10': 'Structural formula', 'guide-07-11': 'Polymer', 'guide-07-12': 'Laboratory safety', 'guide-07-13': 'Separation process', 'guide-08-09': 'Derivative', 'guide-08-10': 'Linear map', 'guide-08-11': 'Graph theory', 'guide-08-12': 'Constrained optimization', 'guide-08-13': 'Propagation of uncertainty', 'guide-08-15': 'Counterexample', 'guide-09-01': 'Map projection', 'guide-09-04': 'Urban heat island', 'guide-09-05': 'Coastal erosion', 'guide-09-06': 'Population pyramid', 'guide-09-09': 'Land use', 'guide-09-11': 'Drainage basin', 'guide-09-12': 'Geographic coordinate system', 'guide-09-13': 'Agricultural geography', 'guide-09-15': 'Scale (map)', 'guide-10-01': 'Narration', 'guide-10-02': 'Characterization', 'guide-10-03': 'Motif (narrative)', 'guide-10-06': 'Subtext', 'guide-10-07': 'Adaptation (arts)', 'guide-10-10': 'Textual criticism', 'guide-10-15': 'Historical criticism', 'guide-11-01': 'Response bias', 'guide-11-03': 'Correlation does not imply causation', 'guide-11-04': 'Sampling (statistics)', 'guide-11-05': 'Social network analysis', 'guide-11-06': 'Institutional economics', 'guide-11-07': 'Social norm', 'guide-11-09': 'Treatment and control groups', 'guide-11-14': 'Social stratification', 'guide-12-01': 'NASA: The Carbon Cycle', 'guide-12-03': 'Life-cycle assessment', 'guide-12-05': 'Water scarcity', 'guide-12-06': 'Air quality index', 'guide-12-08': 'Variable renewable energy', 'guide-12-09': 'Climate change', 'guide-12-10': 'Marine plastic pollution', 'guide-12-12': 'Environmental justice', 'guide-12-13': 'Food loss and waste', 'guide-12-14': 'Rebound effect (conservation)', 'guide-13-03': 'Structural system', 'guide-13-05': 'Walkability', 'guide-13-09': 'Typeface', 'guide-13-13': 'Accessibility', 'art-open': 'The Met Open Access', 'guide-05-01': 'OpenStax Biology 2e: Studying Cells'}

CONTENT_OVERRIDES = {'guide-01-01': '动机是短小可辨的旋律或节奏细胞，主题则由动机发展而来。发展手法包括重复、模进、倒影、扩大与缩小，使材料在保持统一的同时不断变化。写作或图解时可把主题写成若干动机及其变形的链条，观察作曲家如何用最少素材撑起整段。常见误区是只记旋律不记节奏；动机的辨识往往靠节奏型与音程轮廓共同锁定。', 'guide-01-02': '和弦进行是若干和弦按时间次序连接的方式，调性感来自音阶各音的功能倾向，例如主和弦的稳定感与属和弦的紧张感。分析时可画出低音走向与功能标记，比较不同进行造成的稳定、推进或悬置。用图解标注T、S、D功能很直观。常见误区是把每个和弦孤立看，忽略转位、声部连接与上下文；同一进行在弱拍上会更轻巧，在终止式中则更强调。', 'guide-01-03': '音阶是按一定音程次序排列的音列，调式是围绕某个中心音组织起来的音高体系。听辨时抓住中心音、特征音程以及上行下行中的半音位置，例如大调与小调的三度差别，或五声、多利亚等调式的特有色彩。可引导读者边唱边比对，用简化音阶图标注半音位置。常见误区是把调号等同于调性；同调号可能对应不同调式，临时变化音也常改变实际调性感。', 'guide-01-04': '拍号说明每小节的基本时值单位与数量，重音组织则决定强弱拍的位置与循环。分析时先找小节线，再标出强、次强、弱拍，观察旋律与伴奏如何配合这一循环。图解可用分层标尺，把拍子、重音和音符时值叠在一起。常见误区是把拍号当成速度标记，或只按音符数量数拍；实际重音还会受切分、连线与风格习惯影响，拍号并不等于听到的律动。', 'guide-01-05': '切分是把重音从常规强拍移到弱拍或拍间，并常以延音、休止或跨小节连线制造。律动则是这种错位与固定节拍叠加后产生的身体感。写作时可标出拍点，用箭头表示音符提前或延后，比较切分前后的重音转移。常见误区是把切分等同于节奏复杂；其实切分的关键是重音位置与预期拍点的关系。分析时若忽略原有拍号连续计拍，容易把错位听成随意加快或减慢。', 'guide-01-06': '复调是两条以上各自具有旋律意义的声部同时进行，主调织体则以一条主旋律配和声伴奏为主。区分时可看声部是否独立运动、是否有各自的旋律线。图解可用简化谱表或线条图，标出各声部进入、模仿与终止。常见误区是把所有多声部音乐都称为复调；合唱伴奏加主旋律可能仍是主调织体，而同一段音乐也可能在主调与复调之间转换，需按局部织体判断。', 'guide-01-07': '配器中的音域分工指各乐器在高、中、低音区承担不同任务，例如低音支撑、内声部填充与高音旋律突出。分析时可列出乐器音域、常驻音区与实际音区，并观察音色和厚度如何随音区变化。写作或图解可画横向音域条，标出重叠区与留空区。常见误区是只凭乐器名称判断音响；同一乐器换到不同音区，音色、穿透力与融合度都会改变，音域重叠也不必然造成浑浊。', 'guide-01-08': '人声类型按音域与音色通常分为女高、女低、男高、男低，以及更细的划分；合唱编制指这些声部如何分组、分部和排列。分析时可标记声部数量、音区交叉与和声分配，观察旋律由哪个声部承担。图解可用四声部矩阵表示各声部音域与进入位置。常见误区是把声部名称与性别或作品中的主旋律机械对应；独唱音域、合唱分部与具体音色需求常常超出简单标签。', 'guide-01-09': '电影配乐通过音区、和声、节奏密度、配器音色与主题动机的变化来强化画面情绪。分析时可把镜头、对白与音乐进入点对齐，标出主题再现、张力上升或释放的位置。图解可用时间轴并列画面事件与音乐参数变化。常见误区是把情绪归因于单一和弦或乐器；实际效果来自多种参数配合，而且音乐可能与画面一致，也可能故意反向以制造反讽或不安。', 'guide-01-10': '民间音乐的口传指音乐主要靠听唱、模仿与记忆传递，而非依赖乐谱；变体是同一曲调在不同演唱者、地区和场合中产生的变化。分析时可比较音高、节奏、歌词与结构差异，并注明记录来源与采集情境。图解可用并排谱例或音型表展示差异。常见误区是把某个变体当作唯一正确版本，或把记谱中的规则化写法直接等同于实际演唱；口传音乐常带有即兴、装饰与不稳定细节。', 'guide-01-11': '记谱是把音乐信息写成符号的体系，演奏实践则是演奏者对乐谱的诠释与习惯性处理。分析时可比较谱面标记与实际音响，关注速度、力度、装饰音、连断与即兴空间。写作或图解可把谱例和演奏记录并列，标出哪些信息由符号明确给出，哪些依赖传统。常见误区是把乐谱当作声音的完整复制；记谱常省略音色、微小时值与风格惯例，同一谱面在不同实践中会有明显差别。', 'guide-01-12': '录音技术改变了聆听方式：麦克风拾音、多轨录音、混音与后期处理会重新安排声场、动态和音色，也会影响作品结构与传播。分析时可比较现场与录音、不同录音版本，标出空间感、声部平衡和剪辑点。图解可用声场图或时间轴展示声像与层次。常见误区是把录音当作现场的无损再现；录音本身是制作选择，剪辑、压缩与混响都可能改变听觉上的连贯性和真实感。', 'guide-04-05': '网络协议是通信双方关于报文格式、时序和错误处理的约定，分层思想把复杂通信拆成若干相邻层，每层只依赖下层提供的服务并向上层提供接口。这样某层内部实现改变时，相邻层不必随之重写，协议演进和异构网络互联也更容易。它适合用来解释互联网为何能兼容不同设备和链路，也可画服务—接口图或比较两台主机间的对等层通信。常见误区是把分层当成物理隔离，或认为每层必须独立完成全部功能，实际上一层的实体可以复用下层能力。', 'guide-04-06': '关系建模把现实对象抽象为表、列和主键，并用外键表达表之间的引用关系。规范化通过拆解重复数据减少冗余和更新异常，但过度拆分会增加连接成本，因此设计时要在数据一致性与查询效率之间权衡。可用实体—关系图梳理业务对象，再用表结构图检查一对多、多对多关系。常见误区是把每张表都硬套进三范式，忽略业务查询路径，或把外键当成必须禁止的约束；在需要松耦合或分布式场景中，外键约束可能被有意弱化。', 'guide-04-07': '传感器误差通常来自敏感元件本身的非线性、温漂和零点漂移，也来自供电噪声、安装位置、采样时序以及模数转换分辨率。误差还可能在传输和标定环节被引入，因此测量值不等于真实物理量。分析时可把误差分成系统误差和随机误差，画出误差来源与信号链的对应关系，或用重复测量和校准曲线辅助判断。常见误区是把所有偏差都归因于传感器质量，忽视安装与环境因素，或只做一次校准就认为长期准确。', 'guide-04-08': '机器学习训练是用数据调整模型参数，使预测结果接近目标；评估则用模型未见过的数据衡量泛化能力。训练集、验证集和测试集承担不同职责，交叉验证可减少单次划分带来的偶然性。评估指标要与任务匹配，分类看准确率、精确率和召回率，回归看误差大小，同时警惕过拟合与数据泄漏。写作中可用流程图区分训练、调参和最终测试。常见误区是用训练集表现代替泛化评估，或在调参时反复查看测试集，导致测试结果被间接污染。', 'guide-04-09': '人工智能输出常表现为流畅文本或置信度分数，但它并不自动构成事实证据。模型可能生成看似合理却无来源的内容，也可能在训练数据覆盖不足时给出过度确定的回答。判断输出能否作为证据，要看是否给出可核验的来源、推理链条是否完整、结论是否与原始数据一致，以及是否声明不确定性。适合在写作中区分“模型建议”和“已证事实”，用提问清单检查引用与反例。常见误区是把语言流畅等同于可靠，或把模型输出的数字、引文直接当作原始资料使用。', 'guide-04-10': '威胁建模是在系统设计阶段识别资产、攻击面、潜在攻击者和可能后果，并据此安排防护措施的结构化方法。它关注数据流经过哪里、信任边界在哪里、哪些组件最容易被滥用，而不是只检查已知漏洞。常用做法是画数据流图，标出外部实体、进程、存储和跨边界通道，再逐个分析威胁。它适合用于方案评审和风险优先级讨论。常见误区是把威胁建模等同于漏洞扫描，或只列攻击手段却不说明资产价值和防护取舍，导致措施无法落地。', 'guide-04-11': '开源软件许可规定使用者可以怎样复制、修改和再分发代码，不同许可证在署名、专利授权、传染性范围和商业使用条件上差异明显。依赖管理还要关注间接依赖、版本冲突、维护活跃度和已知安全问题。写作中可画依赖树或许可证清单，说明引入某库会带来哪些义务。常见误区是认为开源等于无限制使用，或只检查直接依赖而忽略传递依赖；也不要把许可证名称当作法律结论，具体合规判断需要核对许可证原文和项目实际用法。', 'guide-04-12': '反馈设计关注系统如何让用户知道操作是否被接收、当前处于什么状态以及下一步能做什么。及时、具体、可理解的反馈能降低不确定感，错误提示还应说明原因和恢复路径。反馈形式包括状态变化、进度指示、确认信息和撤销机制，强度要与操作风险匹配。可用任务流程图标出每个用户动作后的系统回应，或对比不同提示文案。常见误区是只给“操作失败”而不说明原因，或反馈过多造成干扰；异步操作若长期无回应，用户很容易重复提交。', 'guide-04-13': '代码可读性取决于命名是否表达意图、结构是否清晰、控制流是否容易追踪，以及注释是否解释原因而非复述语句。可读性直接影响维护成本，因为维护者需要先理解代码才能安全修改。评估时可看函数职责是否单一、模块边界是否明确、重复逻辑是否集中，以及测试能否说明预期行为。写作中可用修改流程说明阅读成本如何转化为工时和缺陷风险。常见误区是把短代码等同于好代码，或靠大量注释掩盖混乱结构；过度抽象同样会提高理解门槛。', 'guide-04-14': '可视化选择会改变读者对数据的判断，因为坐标轴范围、图表类型、颜色编码和排序方式都会突出或隐藏差异。截断纵轴会放大波动，面积图容易让人按面积而非高度比较，过多的颜色分组则可能制造不存在的类别。做图前应先明确要回答的问题，再选择能准确表达比较关系的形式。可用于检查图表标题、图例和标注是否支持结论。常见误区是追求视觉冲击而牺牲比例真实，或把相关性图直接解释为因果关系。', 'guide-04-15': '云服务中的数据流向描述数据从用户终端进入云端、在存储与计算服务间流转、再返回或被删除的路径。它涉及数据在哪里生成、经过哪些区域和服务、由谁访问，以及备份和日志是否包含副本。梳理数据流向有助于评估延迟、合规和泄露风险。可画端到端数据流图，标出加密位置、访问控制和保留期限。常见误区是只关注主数据库而忽略日志、缓存和备份，或认为选择某区域部署就等于数据不会跨境流动。', 'guide-05-01': '细胞结构与其功能分工相适应：细胞膜控制物质进出并参与信号传递，细胞核储存遗传信息，核糖体合成蛋白质，线粒体提供能量，内质网和高尔基体参与加工与运输。不同细胞会按功能调整结构比例，例如分泌旺盛的细胞通常内质网和高尔基体更发达。可用细胞器对照表或分泌蛋白运输路径图来说明分工。常见误区是把细胞器看成互不联系的独立小器官，或认为所有细胞的结构比例相同；细胞器之间通过膜泡运输和代谢物交换协同工作。', 'guide-05-02': 'DNA中碱基序列决定蛋白质氨基酸序列，转录形成mRNA，核糖体再按密码子合成蛋白质。图中要标出细胞核、mRNA和核糖体，写作可讨论基因突变如何改变蛋白质。常见误区是认为基因只决定形状或把转录与翻译混为一谈；应说明环境影响蛋白功能，而不是基因直接“变成”蛋白质。', 'guide-05-03': '同一遗传基础在不同环境中可能表现不同，表型由基因与环境共同作用。图解可展示同一种植物在光照强弱下的差异，写作可比较身高与营养、学习成绩与学习方法等例子。常见误区是把复杂性状简单归为天生或环境单因素，忽略基因与环境的交互作用，也应避免把个例直接推广为普遍规律。', 'guide-05-04': '自然选择指个体间可遗传变异使某些性状在特定环境中更有利，生存繁殖机会增加，种群中相应基因频率随之变化。图解可画不同颜色个体在背景变化后的存活比例，写作可分析抗生素使用与细菌耐药性。常见误区是把变化说成个体主动适应，或把自然选择与人工选择、基因突变本身混为一谈。', 'guide-05-05': '生态系统中能量从太阳能经生产者固定，沿食物链逐级传递，每级都有呼吸消耗、未利用和散失，最终以热能形式离开，能量不能循环。图解可画宽度逐级缩小的能量金字塔，写作可讨论取食层次提升带来的损耗。常见误区是能量与物质混淆，或把能量金字塔倒置当作普遍规律；需区分生产力与生物量。', 'guide-05-06': '食物网表示多条食物链交织的取食关系，物质则在生产者、消费者和分解者之间循环。图解可画箭头表示捕食方向，另画碳从有机物经分解、呼吸回到环境的过程，写作可分析某物种减少的连锁影响。常见误区是把食物网箭头理解为能量循环，或忽略分解者作用，将物质循环与能量流动混为一谈。', 'guide-05-07': '微生物包括细菌、真菌等，在发酵、制药、污水处理和人体肠道中发挥作用，也可能引起食物腐败和疾病。图解可对比有益与有害微生物的使用场景，写作可讨论发酵食品、抗生素和卫生习惯。常见误区是把所有微生物视为病原体，或把病毒当作微生物；还需说明消毒与抗生素针对对象不同。', 'guide-05-08': '免疫系统依靠皮肤、黏膜等屏障，以及吞噬细胞、抗体和T细胞等识别并清除病原体，还形成免疫记忆。图解可画病原体入侵、识别和响应的流程，写作可讨论疫苗、过敏或器官移植排斥。常见误区是把抗体说成能进入所有细胞，或把过敏当作免疫缺陷；应区分先天免疫与后天免疫。', 'guide-05-09': '神经元由细胞体、树突和轴突组成，接收刺激后产生电信号，沿轴突传导，并在突触处通过化学物质影响下一个细胞。图解可画反射弧与突触放大，写作可联系反应速度、药物作用和神经损伤。常见误区是把神经冲动说成电流沿电线连续流动，或把突触传递看成两细胞直接接触。', 'guide-05-10': '光合作用中，叶绿体利用光能，将二氧化碳和水合成有机物并释放氧气，光反应产生ATP和NADPH，暗反应固定二氧化碳。图解可标类囊体与基质，写作可讨论光照、二氧化碳浓度对产量的影响。常见误区是认为植物白天只光合不呼吸，或把光反应与暗反应简单分成昼夜；暗反应不直接需要光但依赖其产物。', 'guide-05-11': '动物行为观察需先明确行为类别，再在自然或控制条件下记录对象、时间、频次和情境，避免干扰并多次重复，必要时用扫描取样或焦点取样。图解可画观察记录表，写作可比较取食、求偶和育幼行为。常见误区是把一次观察当规律，或把拟人化解释当科学结论；应区分观察与推断。', 'guide-05-12': '生物多样性包括物种、遗传和生态系统多样性，栖息地提供食物、空间和繁殖条件，栖息地破碎化会缩小种群、阻碍迁移。图解可画同一物种在不同斑块间的隔离，写作可讨论湿地保护与城市绿地。常见误区是只把多样性理解为物种数量，忽略遗传差异和生态系统类型，也忽略保护栖息地比单独保护动物更根本。', 'guide-05-13': '病毒无细胞结构，需依赖宿主细胞的物质和机制复制，可感染人、动物、植物或细菌，宿主范围受识别受体影响。图解可画吸附、进入、复制和释放，写作可讨论病毒传播、疫苗和抗病毒药物。常见误区是把病毒当作能独立繁殖的微生物，或把抗生素用于病毒性疾病；还应区分感染与致病。', 'guide-06-11': '测量误差是测量值与真值之差，分系统误差和随机误差；有效数字反映测量精度，由可靠数字和一位可疑数字组成。运算时加减看小数位，乘除看有效位数。写作中可用于分析实验数据可信度，或设计记录表格的读数与修约规则。常见误区是把有效数字当小数位数，或忽略仪器分度值随意多写位数。应说明估读规则并保留不确定度。', 'guide-06-12': '模型假设是简化实际问题的前提条件，适用范围是模型结论成立的边界。例如质点模型忽略物体大小和形状，仅当尺寸远小于运动范围时适用。可用于写作中评估物理模型的解释力，或图解假设与现实的差异。常见误区是把模型结论无条件推广，或把假设当作事实；应明确每条假设对应的适用条件与失效情形。', 'guide-06-13': '碰撞中动量变化指物体碰撞前后动量的矢量差，系统不受外力时总动量守恒，单个物体动量通常改变。可用动量定理分析冲量，区分弹性与非弹性碰撞。写作中适合解释缓冲、反冲等现象，或图解速度矢量变化。常见误区是只比较速率忽略方向，或把动量守恒误用于有外力系统；应规定正方向并说明系统选取。', 'guide-06-14': '透镜成像由物距与焦距关系决定像的虚实、倒正和放大率，凸透镜可成实像或虚像，凹透镜通常成缩小虚像。观察实像需光屏承接，虚像需从透镜另一侧透过透镜观察。可用于写作说明照相机、投影仪和放大镜的成像条件，或画光路图分析。常见误区是混淆实像与虚像的观察方式，或把像距公式中符号约定用错；应结合物距范围判断。', 'guide-06-15': '声波是介质中的机械纵波，传播需要介质，在空间中的衰减与距离、介质吸收和障碍物反射有关。声音不能在没有介质的真空中传播。可用于写作解释回声、隔音和声源定位，或图解声波传播路径与衰减。常见误区是把声速当作光速，或认为声音在真空中也能传播；应区分声波与电磁波，并说明介质和温度对声速的影响。', 'guide-07-01': '原子结构指核外电子按能级排布，元素周期性源于原子序数递增时电子层结构和最外层电子数的周期性变化。同周期从左到右金属性减弱，同主族从上到下金属性增强。可用于写作解释元素性质递变，或制表比较原子半径与化合价。常见误区是把周期性等同于简单重复，或忽略电子排布与价电子关系；应结合能级和主族位置说明。', 'guide-07-02': '化学键是原子间强烈相互作用，离子键、共价键和金属键决定物质的熔沸点、导电性和溶解性等性质。离子晶体多熔点较高且熔融导电，分子晶体多熔沸点较低。可用于写作比较同类物质性质，或图解键型与晶体类型关系。常见误区是认为含共价键的物质一定是分子晶体，或把键的强弱直接等同于物质硬度；应说明晶体整体结构的影响。', 'guide-07-03': '化学反应中的质量关系以质量守恒定律为基础，反应前后元素种类和质量不变，化学方程式中的系数表示粒子数比和物质的量比。可用于写作进行反应物与生成物的定量计算，或图解方程式配平与质量比例。常见误区是忽略化学式下标和配平系数，或把质量比与体积比混用；应依据守恒配平并注明物质状态与条件。', 'guide-07-04': '溶液浓度常用物质的量浓度表示，即单位体积溶液所含溶质的物质的量；配制需经过计算、称量、溶解、转移、定容和摇匀等步骤。可用于写作说明实验配制流程，或图解容量瓶使用与误差来源。常见误区是把体积当作溶剂体积而非溶液体积，或定容时仰视、俯视读数；应说明溶质称量、转移洗涤和定容视线要求。', 'guide-07-05': '酸碱反应是酸与碱作用生成盐和水的过程，实质是氢离子与氢氧根离子结合；指示剂在不同pH范围变色，用于判断滴定终点。可用于写作解释中和滴定和日常酸碱现象，或图解指示剂变色范围与终点判断。常见误区是把指示剂变色点当作中性点，或忽略强酸弱碱滴定突跃差异；应选择合适指示剂并说明误差来源。', 'guide-07-06': '氧化还原反应伴随电子转移，氧化剂得电子被还原，还原剂失电子被氧化，化合价升降可帮助配平。可用于写作分析电池、金属腐蚀和燃烧，或图解电子流向与化合价变化。常见误区是只看氧的得失而忽略电子转移，或混淆氧化剂与氧化产物；应明确氧化剂对应还原反应，并用双线桥或单线桥标出电子转移。', 'guide-07-07': '反应速率受浓度、温度、压强、催化剂和接触面积等因素影响，本质是单位时间内反应物浓度的减少或生成物浓度的增加。可用于写作解释工业条件选择和生活现象，或图解浓度与时间曲线及活化能。常见误区是认为催化剂改变平衡转化率，或把速率与平衡混为一谈；应说明催化剂降低活化能但不改变反应热和平衡移动。', 'guide-08-05': '概率模型用随机变量和分布刻画不确定现象：掷骰子只有六种可能，但长期频率会稳定；把结果映射为数值后，均值、方差和独立性能描述模型的关键结构。建模时要先确定样本空间和事件，再选分布，并检查独立、同分布等前提是否成立。\n\n适合在写作中解释“随机不等于任意”，或画概率树和频率直方图；也适合追问：结果真的等可能吗，事件之间独立吗？常见误区是把概率给单个事件贴上“必然发生”的标签，或把小样本的波动当成规律。', 'guide-08-06': '统计平均数把一组数压缩成一个代表值，适合近似对称、没有极端值、且多数观测接近中心的分布。若收入数据被少数高值拉高，或数据呈偏态，中位数和众数往往更稳健；比较不同组时还要看离散程度和样本量，不能只比均值谁大。\n\n可用于写作时提醒读者“平均值不等于典型值”，图解上可把均值、中位数和分布形状并排展示，提问时追问数据偏态与异常值。常见误区是把它当成总体唯一真相，忽略分布差异，或用组平均推断个体表现。', 'guide-08-07': '抽样偏差指样本不能代表总体，常见来源是覆盖不全、自愿参与、幸存者偏差和测量方式偏差。即便样本很大，偏差也不会自动消失，只会让错误结论更稳定。解释数据前要问样本从哪里来、谁被排除、变量如何定义，以及结论能否推广到目标总体。\n\n适合写调查报道或数据评论时先审计抽样，也可画来源—样本—总体的关系图。常见误区是把样本量当作代表性，把相关性说成因果，或只谈误差范围而忽视系统性偏差。', 'guide-08-08': '数列中的规律可以是通项公式，也可以由前几项推出下一项；递推关系给出初始条件和相邻项之间的关系，比直接写出公式更接近逐步生成的过程。检验规律时要看它能否覆盖所有已知项，并明确从哪一项开始成立，必要时用归纳法说明边界。\n\n可用于写作中说明“看见几项就猜公式”的风险，或画递推流程图、列项对比表。常见误区是只用前两三项下结论，忽略递推起点，或把有限项的巧合误认为普遍规律。', 'guide-08-09': '变化率描述一个量随另一个量改变的快慢，微积分用导数表示瞬时变化率。平均变化率是增量之比，瞬时变化率通过取极限得到；几何上导数对应切线斜率，实际中可理解为位置对时间、成本对产量等关系的局部敏感程度。\n\n适合在写作中区分“平均速度”和“瞬时速度”，或画割线逐渐逼近切线的图。常见误区是把导数当成一个固定常数，忽略单位与变量含义，或在不可导、尖点处仍硬套切线解释。', 'guide-08-10': '矩阵表示把线性变换写成系数阵列：向量经过矩阵后，各分量按行组合，矩阵的列常可看作基向量被变换后的像。乘法对应连续变换，行列式反映面积或体积的缩放，秩说明变换后保留多少独立方向。理解矩阵不只是会算，还要看它如何拉伸、旋转或压缩空间。\n\n可用于写作中解释坐标变换，或画基向量变形前后的网格图。常见误区是把矩阵乘法当成交换运算，混淆行列式为零与“矩阵不存在”，或只看元素大小而不看变换的几何作用。', 'guide-08-11': '图论用节点表示对象，用边表示对象之间的关系，路径是依次经过若干边连接节点的序列。节点可以代表城市、网页或人，边可有方向、权重和容量；最短路径、连通性和环等概念帮助把关系结构说清楚，而不必依赖实际距离。\n\n适合在写作中把交通、社交或流程问题转成节点—边图，或画路径对比示意图。常见误区是混淆路径与简单路径，忽略有向边的方向，或把权重解释成距离却忘记它也可能表示时间、成本。', 'guide-08-12': '优化问题在约束条件下寻找目标函数的最大值或最小值，约束可以是资源上限、时间限制或变量取值范围。先明确目标与约束，再判断可行域是否为空、边界是否取值，线性规划可用顶点思想，非线性问题还要警惕局部最优。\n\n可用于写作中分析“最便宜不一定最可行”，或画可行域与目标等值线。常见误区是把约束当装饰，忽略边界条件，或把局部最优当成全局最优；还要核验变量单位与目标是否一致。', 'guide-08-13': '误差传播研究输入量的误差如何影响计算结果。加减时绝对误差可能叠加，乘除时相对误差更值得关注；函数运算还要看变化率，敏感方向上的小误差会被放大。报告结果时应区分有效数字与测量精度，避免把计算器显示的多位数字都当成可靠信息。\n\n适合在实验写作中说明测量链，或画误差范围随运算扩散的示意图。常见误区是只保留很多小数位就算精确，忽略系统误差，或在接近零的量上滥用相对误差。', 'guide-08-14': '数学建模的假设选择决定模型能解释什么、忽略什么。好的假设要服务于问题目标，明确简化理由，并说明适用范围；例如忽略空气阻力能简化运动模型，但高速或轻物体场景下可能失效。假设不是越少越好，而是要与可用数据、精度需求和结论用途相匹配。\n\n可用于写作中列出假设清单，或画“现实—假设—模型—检验”的流程图。常见误区是把假设藏起来，把模型输出当成现实本身，或用复杂公式掩盖关键假设的不合理。', 'guide-08-15': '反例是检验全称命题的有力方式：要证明“所有满足条件的对象都有某性质”，只需找到一个满足条件却不具该性质的对象。构造反例时要逐条核对前提，确保它真的落在命题范围内；反例还能暴露定义漏洞、边界条件和隐含假设。\n\n适合在写作中检验“总是”“所有”“必然”等强断言，或画条件与结论的对照表。常见误区是拿不满足前提的例子反驳，或只找到一个反例就误以为原命题的反面普遍成立。', 'guide-09-01': '地图投影把球面或椭球面展开到平面上，必然产生变形：有的投影保角但面积失真，有的保面积但形状改变，距离也通常只在特定方向或区域近似正确。选择投影取决于用途，世界地图上的路线、面积比较和角度关系不能同时按平面直觉理解。\n\n适合在写作中讨论地图如何影响认知，或画不同投影下同一区域的形状与面积对比。常见误区是把平面地图上的直线当成大圆航线，用地图面积直接比较国家大小，或忽略投影中心和比例尺变化。', 'guide-09-02': '地形决定河流流向、水系形态与侵蚀方式。山地坡降大利于下切和峡谷形成，山脊走向约束支流排列，平原使曲流与侧向迁移常见，盆地的汇水往往形成湖泊或汇流区。构造抬升、软硬岩层差异以及局部洼地也会改变汇水路径，使分水岭与河流等级关系出现非典型变化。用于写作与图解时，可把流域图、等高线与河网叠加，追问哪条支流何时汇入、坡降怎样变化。常见误区是把“等高线越密河流越急”当成普遍规律，忽略降雨、河床物质与流程对流速的综合影响。', 'guide-09-03': '气候图的季节信息来自各月气温曲线的起伏、降水柱的相对高低以及二者是否同步。关注升温期与雨季是否重合，可区分夏季多雨、冬季多雨或全年湿润；降水柱细而匀、气温平稳的组合偏海洋性，冬季低温峰和夏季高温峰明示大陆性，季节峰值的位置能揭示季风或气压带移动的痕迹。读图时可用“雨季与热季是否重叠、年内极值出现在几月”来比较两地。误区是把某一年的异常当作稳定季节规律，以及只看年降水量就判断干湿状况，忽略逐月分配。', 'guide-09-04': '城市热岛是城市中心段和密集建成区气温高于郊区与周边的现象，强度随昼夜、天气和季节显著变化。深色屋顶和沥青吸热后散热慢，高楼形成街道狭谷，截留辐射并降低长波散失，植被与水体减少蒸发蒸腾的降温作用，人为热排放也推高夜间最低温。分析时可用热红外图或气象站点温差对照地表覆盖。常见误区是把热岛说成全球变暖，或认为只要增加绿化就能全面消除热岛，忽略风道、建筑密度和夜间环境的作用。', 'guide-09-05': '海岸线是海陆在此刻的交界，潮汐、海平面、泥沙收支和风暴能使其短期进退。海滩侵蚀后泥沙可能在下游或沿岸流方向堆积，河口三角洲因泥沙输入与沉降而前伸，护岸和堤坝可造成邻近岸段侵蚀，砂质海岸与溺谷、峡湾的演变方式不同。遥感影像与历史地图叠置可观察侵蚀、淤积和人工改建。写作常误把多年岸线变化简单归因于海平面上升，忽视河流供沙减少和局部工程；也须注意不同潮位下测量的岸线不能直接比较。', 'guide-09-06': '人口金字塔以水平年龄组和男女两侧的条形长度展示年龄结构。底部宽表示少儿比重大、潜在增长强，顶部宽而底部收窄显示老龄化和人口惯性减弱，中段鼓出常与某一时期生育高峰或迁移有关；左右不对称还可提示性别差异。用它可辅助讨论教育与劳动力配置、养老金压力、迁移规模。解读时先看总轮廓，再看具体年龄组，注意横轴刻度是否统一，避免把单一年龄段的凸起当作趋势。常见误区是把增长率直接等同于金字塔外形而不考虑死亡率和预期寿命。', 'guide-09-07': '交通网络与可达性关注从某地出发到达其他地点的成本，常用距离、时间和连通度衡量。网络拓扑可有环状、放射状和网格状，环状提供分流，放射状强化中心，网格状提供替代路径；节点密度、线路等级、换乘协调与地形屏障共同决定可达性。分析时可比较出行等时圈、最短路径或节点间绕行系数，推理商业选址、公共服务覆盖和区域一体化。误区是只看直线距离或道路里程，忽略换乘次数与拥堵；也不应把可达性等同于交通流量，二者衡量的是不同指标。', 'guide-09-08': '遥感影像常以波段组合赋色，真彩色近似人眼所见，植被偏绿；假彩色近红外组合常把健康植被显示为红色，裸土呈浅褐或黄，水体吸收近红外而显深蓝到近黑，建筑与道路常出现灰白或青灰。不同组合用于突出植被长势、水体边界和城市扩展，颜色会随传感器、合成方式变化，所以不能仅凭颜色下结论，应结合波段说明与时间对照。用于写作图解时先问清影像类型和时相。误区是把红色植被误认作红色地表，或把影像颜色看成地物的固定属性。', 'guide-09-09': '土地利用与区域变化指耕林地、草地、建设用地、水体和未利用地在不同时段的组合变化，反映区域开发、农业调整与生态治理的历程。可用分类图和转移矩阵看各地类之间怎样转换，并区分瞬时覆盖与长期利用目的；例如林地可被采伐后再造林，内部利用方式却可能变化。分析时关注变化集中的位置和周边过程，而非只看总面积升降。误区是把单一地类面积变化等同于生态好坏，忽略耕地质差、林种结构和破碎化；也容易把不同分类体系的面积直接相加比较。', 'guide-09-10': '灾害风险显示潜在损失的可能，暴露度是被置于危险区的资产和人口，两者与灾害频率、强度以及脆弱性共同决定风险。同一暴雨中低洼区的高价值住宅区承受更高潜在损失；老弱人口、贫民区和关键基础设施往往脆弱性更高。分析灾害图可叠置危险区、人口密度与设施位置，推断哪些地点需要优先转移和加固。常见误区是危险区大就风险高，忽略暴露与脆弱性，以及把灾后损失数据当成下一次灾害预报。写图解时需注明危险类型和时段。', 'guide-09-11': '流域是有共同出水口、由分水岭划定的汇水区域，河流上下游通过水量、泥沙、养分与污染物的传输相互联系。上游森林和坡地影响径流与产沙，下游平原接纳洪水与沉积；上游抽取或污染会沿河传递，下游用水与工程也可能改变回水与湿地。读流域图时，应关注支流汇入口、干流控制站点和湖泊、水库的位置。误区是把行政区界等同于流域边界，或只统计源头水量而忽略支流和地下水补给；也不能把干流变化全归于气候，需考虑梯田、水坝和取水等人类活动。', 'guide-09-12': '纬度表示南北位置，决定太阳高度和季节昼长的背景；经度表示东西位置，关联地方时和太阳方位。二者配合地貌与海陆关系，可以解释气候差异、时差和航线方向。读图时应先确认网格方向、本初子午线与半球标识，再把度、分、秒或十进制数值放在正确半球；经纬度是球面坐标，不能用方格尺直接测距离，中高纬经线间距会随纬度变小。误区是把经度与纬度说反，或把地图上两点水平距离当作实际距离；写图解时可用网格加注说明比例和投影。', 'guide-09-13': '农业分布受热量、降水、水源、地形、土壤与市场共同塑造。日温与积温决定熟制，降水同季决定旱作是否可行，无霜期限制作物品种；坡地向阳面可补热，河谷阶地便于灌溉，厚层疏松土壤适于耕作，城市周边则出现蔬菜、乳畜等市场指向的农业。分析地图时可把作物带与年降水量、地形和市场区并置，追问自然条件与区位选择的因果。写作时易犯气候决定论的错误，忽视灌溉、品种改良和价格政策；也不能仅凭自然条件判断农户实际种植。', 'guide-10-11': '公共领域文本指著作权保护期届满或明确进入公有领域的作品，阅读时可先确认版本来源与作者，再查证术语、人物和典故，最后结合注释与校勘比较不同版本。这个过程能训练从版本到语义的细读。写作时可用它分析同一母题在不同版本中的差异，或用它设计版本比较的提问；常见误区是把任何网络转载的旧文都当作公共领域文本，忽略版本讹误与编辑改动。', 'guide-10-12': '翻译中的语气取舍指在忠实原意的前提下，对礼貌程度、情感强度、口语或书面语色彩、幽默含蓄等语气要素作出选择。译者需要判断哪些语气承载人物关系，哪些可随目标语习惯调整。写作或图解时，可并列原文、直译与润色译文，标出语气标记的增减；提问可让读者比较不同译法的效果。常见误区是只追求字面对应，把语气一律拉平，或过度改写而丢失原文态度。', 'guide-10-13': '讽刺指用夸张、对比或贬抑批评对象，反讽则常以字面意义与真实态度相反的方式表达，二者可以叠加但并非同义。识别时要看上下文、说话人立场、受众预期和语调线索，而不是只盯反语词。写作时可摘录片段，标注字面义、言外义与判断依据；也可设计提问，让读者区分作者讽刺与人物反讽。常见误区是把一切夸张都当讽刺，或脱离语境把反语硬读成讽刺。', 'guide-10-14': '民间故事的流传变体指同一故事类型在不同地区、年代和讲述者口中形成的情节、角色、母题和结尾差异。比较时可先确定故事类型，再列出各版本的异同，并注意讲述场合与记录方式的影响。写作时可制作变体对照表，或将同一母题并置分析；提问可聚焦“哪个细节在传播中被强化”。常见误区是把最流行的版本当作唯一原本，或把变体差异简单归因于讲述者，而忽略记录与编辑的作用。', 'guide-10-15': '作者、文本与历史语境指阅读时既要考察作者生平与创作意图，也要看文本自身的语言结构，以及作品所处的社会、政治和出版环境。三者互相制约，不能只用作者经历解释一切，也不能把文本完全孤立。写作时可围绕一个文本列出作者、文本内证、历史材料三类证据；图解可用三角关系呈现。常见误区是把作者意图当作唯一答案，或把后世读者的理解直接归为作者原意。', 'guide-11-01': '问卷题目与测量偏差指题目的措辞、顺序、选项设置和作答情境可能使回答偏离真实态度或行为。例如双重问题、诱导性措辞、社会赞许性、回忆误差和默认选项都会带来偏差。写作时可逐题标注潜在偏差来源，并说明改进方式；图解可用“题目—认知—作答”流程呈现。常见误区是认为匿名就消除了偏差，或把量表分数直接当作客观事实，忽略测量工具本身的影响。', 'guide-11-02': '访谈提纲与追问方式指围绕研究问题设计开放式主问题，并通过澄清、举例、对比和追因等追问获取更具体、可核查的经验材料。提纲应留出弹性，追问要避免诱导和连续逼问。写作时可展示主问题与追问的层级，或比较两种追问对回答深度的影响；提问可让读者判断某句追问是否预设了答案。常见误区是把追问变成审问，或只罗列问题而不说明问题与概念之间的对应关系。', 'guide-11-03': '相关关系不等于因果指两个变量同步变化，并不证明其中一个导致另一个；还可能由第三变量、反向因果或选择效应造成。判断时可问：时间顺序是否清楚，是否有合理机制，是否排除了混杂因素，是否有干预或自然实验证据。写作时可把相关数据与因果主张分开陈述，并列出替代解释；图解可用混杂变量箭头表示。常见误区是看到统计显著就宣布因果，或把相关强度当作因果强度。', 'guide-11-04': '样本选择与代表性指样本能否反映目标总体，取决于抽样框、抽样方法和无应答情况。随机抽样有助于减少选择偏差，但小样本、自愿参与和特定渠道招募都可能使结论只适用于某类人群。写作时可说明总体、抽样方式与可能的偏倚，并限定结论范围；提问可让读者判断某项调查能否外推。常见误区是把样本量大等同于有代表性，或忽略被排除在抽样框之外的人。', 'guide-11-05': '社会网络中的关系结构指行动者之间的连接模式，如密度、中心性、聚类、桥接和结构洞。关系结构会影响信息流动、资源获取和群体分化，但节点属性与关系类型同样重要。写作时可用关系图呈现谁连接谁，并区分强关系与弱关系、正式与非正式联系；提问可聚焦“信息经哪条路径传播”。常见误区是把中心性高直接等同于影响力大，或忽略关系的时间变化与测量边界。', 'guide-11-06': '制度如何影响个体选择指规则、激励、产权、惩罚和组织程序会改变行动者的成本收益、可选范围与预期，从而塑造行为。分析时应把制度安排与个体动机、资源条件结合起来，而不是把一切行为都归为文化或性格。写作时可用“规则—激励—行为”链条说明机制，并比较制度变化前后的选择差异；提问可要求指出制度通过哪条路径起作用。常见误区是把相关现象直接归因于制度，忽略执行力度和个体差异。', 'guide-11-07': '群体规范与行为变化指群体中共享的期待和奖惩会引导成员行为，规范可通过示范、同伴压力、信息影响和身份认同改变行为。规范并不总与正式规则一致，其强度也随群体边界和情境变化。写作时可区分描述性规范与命令性规范，并用前后对比说明变化机制；提问可聚焦“谁在传递规范”。常见误区是把规范等同于法律，或假定宣布新规范就会自动改变行为，忽略持续强化与反作用。', 'guide-11-08': '人口统计口径指同一批人因登记、常住、流动、暂住或抽样定义不同而得到不同总量与年龄结构。比较时须先区分户籍、常住、现有人口与年中期平均人口，并核对漏报与重报。可用来写城市人口变化综述、制作口径对照图解或设计提问：为何两个公报的常住数差十万？但要看口径、时点还是统计误差，不能把差异直接当作人口增减。', 'guide-11-09': '对照组是实验研究中未接受处理或接受常规处理的比较组，用来估计若无干预会发生什么。可靠对照应尽量与处理组可比，随机分配可平衡已知与未知因素；无法随机时可用匹配、分层或前后测，但需承认残余混杂。可用于设计干预评估、图解随机与观察比较，或提问组间基线是否平衡。常见误区是把任意未处理群体当对照，或把对照差异归因于干预而忽视选择偏差。', 'guide-11-10': '观察研究中的研究者位置指研究者以何种身份进入场景：完全参与者、参与者观察、观察者或局外人，以及是否公开研究目的。位置影响能接近哪些人、听到哪些话，也影响被观察者的反应和记录方式。可用于写田野方法说明、绘制进入与退出的时间线，或提问哪些资料只能由内部身份获得。误区是只把位置当作伦理标签，忽视它如何改变资料，或声称完全中立而隐去在场效应。', 'guide-11-11': '公共政策的目标是政策希望达成的结果，如安全、公平、效率或可负担性；权衡指目标之间可能冲突，资源与执行能力有限，需说明取舍标准和受益受损分布。可用于写政策方案比较、绘制目标—手段—代价图，或提问某项措施牺牲了谁的什么利益。常见误区是把价值目标当作可同时最大化的技术指标，或只用总收益论证而忽略群体差异、执行成本和长期副作用。', 'guide-11-12': '调查数据的隐私保护涉及在收集、存储、分析和发布各环节降低个人被识别的风险。常用手段包括最小化收集、去标识化、限制访问、聚合发布和披露控制；但去标识化不等于匿名，稀有特征组合仍可能重识别。可用于写调查伦理说明、设计数据发布流程图，或提问小样本交叉表是否该发布。误区是以为删掉姓名即可公开原始数据，或为便利分析而无限保留可识别信息。', 'guide-11-13': '媒体框架是媒体通过选择、突出和解释某些方面，使议题获得特定理解方式。标题、消息源、图像和因果归因都会影响读者把问题看成谁的责任、紧急与否。可用于分析同一事件的报道差异、绘制框架要素表，或提问报道强调了哪些责任主体而省略了哪些。常见误区是把框架等同于虚假报道，或只比较标题而不看消息源、配图和引语，导致把编辑选择误判为事实本身。', 'guide-11-14': '社会分层指资源、地位和机会在社会群体间的不均匀分布，流动指个人或家庭在分层位置间的变动，分代内与代际流动。测量常看职业、收入、教育，并区分绝对流动与相对流动。可用于写教育机会分析、绘制代际流动表，或提问出身对结果的影响是否随制度变化。误区是把流动率高直接当作分层弱，或只看总量而忽略相对机会结构；流动与不平等需要分开讨论。', 'guide-11-15': '跨文化比较的边界指比较不同社会时，概念、测量和样本是否等值。同一词如家庭、信任或幸福，在不同语境中含义和量表可能不同；翻译、抽样框和作答习惯也会造成差异。可用于写比较研究设计、绘制概念—指标对照图，或提问某量表是否在两地都有效。常见误区是把文化差异直接解释为本质差异，或把本地概念硬套到另一社会，忽视测量不等值与样本不可比。', 'guide-12-01': '碳循环是碳在大气、陆地、海洋和生物间交换的过程，温室气体指吸收并再辐射热量的气体，如二氧化碳、甲烷和氧化亚氮。碳源向大气释放碳，碳汇吸收碳；化石燃料燃烧和土地利用变化会改变收支。可用于写排放来源分析、绘制源汇流程图，或提问某活动是源还是汇。误区是把碳中和理解为不排放，或把短期碳汇当作永久抵消，忽视碳储存在时间尺度和泄漏风险。', 'guide-12-02': '能源结构指一次能源与二次能源中各类来源的构成，电力来源则看发电量中煤、气、水、风、光、核等所占比例。结构可用装机容量、发电量或消费量表示，三者含义不同；间歇性电源还需看时段匹配和电网调节。可用于写地区电力低碳化分析、绘制来源构成图，或提问装机占比高为何发电占比低。误区是把装机容量当实际发电量，或只看年度总量而忽略季节与日内波动。', 'guide-12-03': '生命周期评价的边界规定评价从哪一步到哪一步：原料获取、生产、运输、使用到废弃，哪些过程纳入、哪些被排除，以及功能单位和时间空间范围。边界不同，结论可能相反；比较方案时须核对是否覆盖同一功能与同等阶段。可用于写产品比较说明、绘制系统边界图，或提问比较是否漏掉使用阶段。误区是认为总有唯一正确边界，或只比较生产端而忽略使用与末端处理。', 'guide-12-04': '城市废弃物的去向指垃圾从产生、分类收集、运输到焚烧、填埋、堆肥或回收利用的路径，以及各环节的残余物和渗滤液、烟气等二次产物。去向比例受分类制度、处理设施和统计口径影响。可用于写城市垃圾流向图、比较不同处理路径，或提问回收量是否包含未真正再生的部分。误区是把收集量当处理量，或把焚烧和填埋简单等同于消失，忽视二次污染与长期维护。', 'guide-12-05': '水资源压力描述一个流域可供水与用水需求之间的紧张程度，常用取水量与水可用量之比衡量，但农业、工业和居民用水结构不同，造成的压力也各异。流域是汇水与管理的空间单元，上下游取水、排污和生态流量会相互影响，单点的水量丰歉不能代表全流域状况。写作用它分析区域缺水或工程争议时，可先交代流域边界与主要用水部门，再说明压力指标的计算口径。常见误区是把降水量当唯一依据，忽略蒸发、季节分布和跨境调水。', 'guide-12-06': '空气质量指标通常报告污染物浓度，并对照标准判断优劣，常见指标包括细颗粒物、可吸入颗粒物、臭氧、二氧化氮和二氧化硫。阅读时要先确认是小时值还是日均值，再对照相应限值，并留意单位与监测站点位置。写作或图解空气质量事件时，可把浓度、限值、健康提示和时间序列分开呈现，避免把单一高值直接写成长期污染。常见误区是混用不同标准，或把天气现象造成的短期波动与持续排放叠加混为一谈。', 'guide-12-07': '生态修复是通过减少干扰、恢复水文条件和重建植被等措施，使退化生态系统逐步恢复结构与功能的过程。长期监测的作用是检验修复目标是否达到，并识别退化风险，监测内容通常包括植被盖度、物种组成、土壤侵蚀和水质等指标，需要设置对照和重复。写作用它讨论修复项目时，可先明确修复目标，再说明监测的指标、频次和对照设计。常见误区是把短期绿化效果等同于生态恢复，或缺少基线数据，导致无法区分自然波动与修复成效。', 'guide-12-08': '可再生能源的间歇性指风电、光伏等出力随天气、昼夜和季节波动，不能像可调度电源那样按需稳定输出。它不等同于完全不可预测，短期有天气预报，年度也有一定规律，但在小时尺度上会有快速变化。写作用它讨论电力系统时，可把间歇性与储能、跨区输电、需求响应和备用容量联系起来说明。常见误区是把装机容量直接当可保证出力，或把间歇性简单说成不稳定；不同时间和地域的波动特征差别很大，需要具体数据支撑。', 'guide-12-09': '气候趋势是在多年尺度上统计得到的平均或分布变化，天气事件则是特定时间地点发生的短期现象，两者不能凭单次事件直接互相证明。判断趋势需要足够长的观测序列和统计检验，而事件归因通常要比较有无某种影响条件下的概率。写作用它说明极端天气时，可先描述事件观测事实，再讨论它与长期趋势的可能关系及不确定性。常见误区是把一次寒潮或热浪直接当作气候趋势反转，或把趋势预测写成对某次具体天气的确定预报。', 'guide-12-10': '海洋塑料按尺寸可分为大塑料、微塑料和纳米塑料，来源包括陆源输入、渔业活动和航运等，在海水、海滩、沉积物和生物体内都有分布。采样方法直接影响结果，表面拖网、筛网过滤、沉积物取样和生物采样得到的浓度不能直接互相比较，网目尺寸和实验室处理也会造成差异。写作时可用来说明监测数据为何难以统一，并交代采样介质与方法。常见误区是把不同方法的数据直接拼接，或把海面采样浓度当作海洋塑料总量。', 'guide-12-11': '森林覆盖指地表被树冠覆盖的比例，碳储存则包括地上生物量、地下根系、枯落物和土壤中的碳，两者相关但不能简单等同。不同林型的单位面积碳密度差异明显，种植人工林提高覆盖后，未必能在短时间内恢复原始林的高碳储量。写作用它讨论造林项目时，可分别交代覆盖变化与碳储量测算的边界和期限，并说明土壤碳和采伐损失。常见误区是把覆盖率增长直接换算为同等比例碳汇，忽略林龄、树种和经营方式。', 'guide-12-12': '环境正义关注环境风险和收益在不同人群与地区之间是否公平分布，例如污染设施选址、饮用水安全和绿地可达性。风险分布可以用设施与居民区的距离、受影响人口特征和暴露路径来描述，但相关性不等于因果。写作用它分析污染争议时，可先说明谁承受暴露、谁获得收益，再交代数据和选址过程。常见误区是只画污染点与低收入社区的重叠地图就下结论，忽略人口流动、历史用地和多种污染源叠加，也容易忽略风险沟通中的程序公平。', 'guide-12-13': '食物系统中的损耗发生在从生产到消费的多个环节，包括收获后储存、运输、加工、零售和家庭丢弃；损失与浪费有时按环节区分使用。损耗率受基础设施、冷链、商品标准和消费习惯影响，同一种食物的数值随统计口径变化很大。写作用它讨论减损时，可先定位问题出在哪个环节，再说明涉及的资源和排放。常见误区是把所有损耗都归为消费者浪费，或只按重量比较而忽略营养和环境影响，也容易把减少损耗直接等同于减少生产。', 'guide-12-14': '节能措施的反弹效应指提高能效后，单位服务能耗下降，但使用成本降低可能促使使用量增加，从而抵消部分预期节能，例如照明效率提高后照明时长或灯具数量增加。反弹幅度取决于需求弹性和市场条件，不是所有措施都会出现同样结果。写作用它评价节能政策时，可把技术节能量与实际节能量分开讨论，并说明价格和便利性变化。常见误区是认为反弹效应会完全抵消节能，或把宏观层面的能源需求增长都归因于单一措施。', 'guide-13-01': '建筑平面与动线组织关注房间如何布置、出入口和通道如何连接，使人在建筑中的移动顺畅且避免流线交叉。组织动线时要区分公共与私密、服务与访客流线，并考虑通行宽度、转弯和疏散方向。写作用它分析建筑或提出方案时，可先画出主要使用者的路径，再检查关键节点是否拥挤、绕行或缺少导向。常见误区是只追求平面图形对称，或把动线理解为走廊长度；实际使用中的折返、等候和搬运需求同样需要照顾。', 'guide-13-02': '采光方向与空间体验指窗的朝向、开口大小和进深如何影响室内明亮程度、温度感受与视觉舒适。不同朝向获得直射光的时间不同，南向通常日照较充足，北向光线较稳定，但具体还受纬度、遮挡和季节影响。写作用它描述空间时，可把采光方式与人的活动、眩光和热舒适联系起来，而不笼统说明亮或阴暗。常见误区是把窗越大越好当作准则，忽略夏季过热、眩光和隐私，也容易忽视进深大时仅靠侧窗采光的衰减。'}



CONTENT_REVISIONS = {'guide-02-01': '视觉重心是画面中首先吸引目光、并让视线停留或往复的位置，由明暗对比、色彩纯度与冷暖、体量大小、边缘锐度、位置疏密等关系共同形成，而不是某个固定点。它可以是主体，也可以是动作的趋向、留白中的孤立物或冷暖反差处；一个画面通常有一个主重心，也可在主次分明的前提下出现次级重心。构图的任务是让这些关系服从表达意图，使观看顺序与叙事节奏相配合。\n\n实际操作可分几步：先眯眼或缩小画面，看最先跳出的区域；再把画面做灰度化、模糊化处理，判断重心是否仍成立；随后用遮挡法逐一移开元素，找出真正起作用的对比关系；最后调整明暗、位置、大小或留白，让重心与主题一致。需要区分的是，重心不等于画面几何中心，也不一定是最大或最亮的东西；多个元素势均力敌时容易产生游离，需要通过主次关系重新组织。', 'guide-02-13': '抽象艺术以形状、形式、色彩和线条构成画面，可以脱离对现实世界的视觉参照。它与非具象、非客观、非再现等术语含义相近。抽象并非全有或全无，而是一个连续谱：从对现实的轻微偏离，到色彩或形体被明显改变的部分抽象，再到完全找不到可识别对象的总体抽象。几何抽象和抒情抽象常属总体抽象，而野兽派、立体主义则体现部分抽象。\n\n观察抽象作品时，可先辨认画面中的形状、色彩关系与线条节奏，再判断它偏离现实的程度：是完全无参照，还是仍能看出被改造过的对象。接着留意作品的历史语境，例如19世纪末艺术家对技术、科学和哲学变化的回应，以及表现主义对心理状态的强调。需要注意的是，抽象不等于随意涂抹，也不等于没有内容；具象艺术也可能包含部分抽象，不能把“看不懂”直接等同于“抽象”。', 'guide-02-14': '公共艺术是置于街道、广场、公园和市政建筑等开放空间、供公众免费接触和体验的艺术，形式包括壁画、雕塑和无人机或投影等新媒体作品，既可能是受委托的青铜纪念像，也可能是街头活雕塑表演。其核心是公共可达性与公共空间中的放置，许多作品具有场地特异性，回应所在地方与社区。受认可或委托的公共艺术常伴随社区参与、正式公共程序和公共资金，作品可永久也可临时。\n\n分析一件公共艺术时，可先确认它是否在物理和视觉上对公众开放，再考察它与场地的关系：是独立雕塑、融入立面或景观，还是临时表演。随后了解其委托背景、资金来源和社区参与程度，并判断作品是强化公民或国家理想，还是表达少数群体身份、环境或政治议题。需注意，公共性不只在于户外放置，更在于与观众交换的质量；公共艺术可以引入社会观念，但不应强求观众得出唯一结论，也不应把有私人产权场地的作品自动排除在公共艺术之外。', 'guide-03-01': '口述史是通过有计划访谈，用录音、录像或文字转写来收集并研究历史信息的实践。访谈对象是亲历或目睹过去事件的人，他们的回忆与感知被保存为可供后人使用的听觉记录。口述史尤其关注多元视角，其中许多内容无法在书面资料中找到。口述史既指这样收集到的信息，也指基于这些资料形成的文字作品，常保存于档案馆和大型图书馆。其知识特点在于保留了受访者默会性的视角、想法、意见和理解。\n\n开展口述史时，可先明确访谈主题与人物，准备开放式问题，并事先了解背景；访谈中围绕事件经过、时间、地点、人物和感受追问，避免诱导性提问；录音前取得知情同意，记录日期、地点和人物信息，随后整理转写并标注存疑处。需要注意，口述回忆可能受时间、情绪和立场影响，不能当作唯一证据；普通回忆与专业口述史有别，后者强调计划、记录和保存。', 'guide-03-04': '纪念物是承载特定人群共同经历与情感的实物或场所，如纪念碑、雕像、遗址和纪念空间。它们通过物质形态把过去的事件固定下来，为集体记忆提供可见、可触摸的依托。集体记忆则是一个群体共享的、关于过去的叙述与情感，既包括正式纪念活动，也包括日常讲述和仪式。纪念物往往参与塑造集体记忆：选择纪念谁、以什么形式呈现、放在何处，都会影响人们如何理解过去，也可能引发争议和重新解释。\n\n观察纪念物时，可先记录其位置、材质、铭文和周边环境，再分析它纪念的对象、叙事重点以及被省略的内容；接着了解相关群体的使用方式，如仪式、参观或日常经过；最后比较不同人群对同一纪念物的说法与感受。需要注意，纪念物不是中性容器，其意义会随社会变迁而被重新塑造；集体记忆也并非铁板一块，群体内部常存在分歧。', 'guide-03-09': '时间线把事件按发生顺序排列，但相邻并不等于因果。判断先后关系时，先要区分时间上的“先发生”与逻辑上的“导致”：前者只需比较日期或阶段，后者需要说明一个事件如何改变条件、促成另一事件。历史叙述常把相关、同期或共同背景误写为因果，因此阅读时间线要追问证据链：有没有中间环节、反事实情形是否成立、是否存在共同原因或第三因素。\n\n可执行的做法是：先列出事件及各自时间点，再标注直接联系、间接联系与并列背景；对每条“因为……所以……”尝试补出机制和证据来源，删去无法说明机制的因果箭头。还要注意史料纪年、历法差异与事后追述造成的顺序错觉。边界在于：时间线能整理顺序，却不能自动证明因果；因果关系需要史料互证与背景分析，常见误区是把相关性、先后性或叙述者的修辞当成因果定论。', 'guide-03-10': '历史照片来源核查关注图像“从何而来、经过谁手、被怎样使用”。一张照片的真实性不只看画面是否可信，还要核对拍摄者、拍摄时间地点、原始底片或档案编号、首次刊布渠道以及后续复制与裁切情况。历史照片常因多次翻拍、说明文字转抄和编辑选用而脱离原语境，图像本身不会自动说明事件、人物身份或拍摄意图。\n\n核查时可分步进行：先找原始收藏机构或首次发表处的图注与档案记录，再比对不同版本是否裁切、修版或调色；随后查拍摄者生平、同组照片和周边文献，交叉验证时间地点与人物；对网络流传版本，追溯最早的可用链接和上传说明，警惕匿名配图和情绪化标题。边界是：来源清楚不等于内容解释必然正确，来源不明也不能直接判为伪造；常见误区是把清晰度、戏剧性画面或广为转发当作可信依据。', 'guide-03-12': '历史研究依赖一手史料、二手史料与考古实物等多种证据，史家的关键能力在于辨识来源、评估其相对权威性，并将不同证词恰当地组合，以重建可靠的历史图景。史料批判分为外部批判与内部批判：前者考察史料何时、何地、由谁、依据何种既有材料、以何种原始形式产生；后者判断其内容的证据价值。每一条具体陈述都需单独检验可信度，不能因作者整体可信就全盘接受。\n\n当史料彼此矛盾时，可依次检验：多数来源一致并不自动成立，仍须经过文本分析；能由外部权威印证部分内容的来源，在无法全文印证时可整体采信；分歧之处优先考虑专家或目击者的记述，目击者在普通观察者能准确报告的场合尤为可靠；两份独立形成的史料若相互吻合，各自可靠性都会增强；若仍无法评判，则取最合乎常识者。边界在于：这些步骤并非职业史家普遍公认的固定准则，宗教、艺术等领域还需各自适用的工具；且“多数即真理”与“整体可信即逐条可信”都是常见误区。', 'guide-03-14': '地方史是在特定地理范围内考察历史，常聚焦于较小的社区，兼具文化与社会维度。它并非国史的缩小版，而是依据多种文献证据、置于区域与全国的比较语境中研究特定地方的往事。其史料包括政府档案、土地与税收记录、报刊、地图、照片、建筑、口述史、家族文书与社区传统；研究者常比较邻近社区，追踪地方制度、经济与社会关系的变迁，并用人口普查数据与口述故事结合分析工作、迁移与政治模式。\n\n开展地方史研究，可先梳理本地可获取的档案与实物，再对照邻近地区与更大范围背景，注意地方政府边界变迁对统计口径的影响。地方史的独特之处在于它关注谁受益、资料存于何处、研究者如何与既是邻里又是研究对象的社区合作，因此要重视被忽略的来源并建立互信关系。需要留意：地方史往往文献稀少、多依赖口述传说，比国史更易散失；应将其与范围更广、涵盖环境与民族志要素的地方风物研究区分开来，也不要把地方史简化为名人轶事或单纯的地方自豪叙事。', 'guide-04-01': '算法是一套有限、严谨的指令序列，用于求解一类问题或执行计算。它从初始状态和输入出发，经过有限个明确定义的步骤，最终产生输出并终止。每一步的转移未必是确定性的，随机化算法会引入随机输入；而启发式方法用于没有明确定义正确或最优结果的问题，例如社交媒体推荐常被称为“算法”，实际上依赖启发式，因为不存在真正“正确”的推荐。\n\n要建立复杂度直觉，可先写出算法的输入、终止条件和每一步状态变化，判断执行步数如何随输入规模增长，再区分最好、最坏和平均情形。注意，程序只有在最终停止时才算算法；循环条件或递归边界不清，就可能无法终止。复杂度分析关心的是增长趋势而非精确秒数，常数因子和硬件差异不应与阶数混淆，启发式方法也不能用“最优解”标准来评价。', 'guide-04-02': '数据结构是数据的物理实现，既规定数据在内存中的组织与存储格式，也提供插入、删除、遍历、查找等操作。它与抽象数据类型相对：后者只描述逻辑形式和允许的操作及结果，不规定实现方式。同一个抽象数据类型可以有多种具体结构，例如列表可用链表或可扩容数组实现；具体实现的效率需通过基准测试和理论分析评估。\n\n观察数据结构时，先明确要支持哪些操作，再看元素是否连续存放、是否用指针或引用连接。数组把元素放在连续内存中，可用整数索引快速访问，适合顺序处理；链表把下一节点的地址存于节点内，插入删除灵活，但随机访问较慢。选择时应结合任务的数据规模和访问模式，而不是只看单一操作的速度。常见误区是把抽象数据类型与具体实现混为一谈，或忽略内存布局带来的取舍；效率比较必须基于具体实现和实际负载。', 'guide-04-03': '软件测试的目标不只是验证程序在正常输入下能否运行，更在于确认它在异常、极端和非常规条件下仍能做出可预期的反应。边界情况通常出现在输入范围的端点、循环的第一次与最后一次、数据结构的空或满、以及系统资源接近耗尽之处。这些位置最容易暴露判断条件写错、下标越界、空指针未处理或状态切换顺序颠倒等缺陷，因为常规用例往往恰好绕开它们。\n\n实践时可以先梳理每个输入或状态的可取值域，明确最小值、最大值、刚好越界值、空值以及临界前后的相邻值，再据此设计用例；对循环和递归还要检查零次、一次和最大次数的情形。分析结果时应区分真正缺陷与规格本身未定义的行为，并注意不要把边界测试等同于随机输入测试：前者针对的是分界点附近的逻辑，后者覆盖的是分布。常见误区是只测了端点却忽略端点两侧，或把正常路径通过误认为边界也已安全。', 'guide-05-14': '实验对照是为了把自变量之外的因素尽量隔离，使观察到的差异更可能归因于处理本身。对照通过提供比较基线来降低混杂风险：例如给实验动物喂某种甜味剂后出现不适，原因可能是甜味剂，也可能是稀释剂或操作过程，于是需要再设一组只给稀释剂、其余条件相同的处理。阴性对照预期不出现效应，阳性对照预期出现效应，二者都成立时通常足以排除多数潜在混杂变量。\n\n设计时可先列出所有可能同时影响处理与结果的变量，再逐一判断能否通过分组、安慰剂、伪处理或车辆对照等方式固定或抵消；对难以分开的因素，可让对照组经历同样的操作而不施加关键处理。结果解读时应检查对照是否按预期反应，若阴性对照出现效应，说明实验系统本身可能受污染或操作有偏。边界在于对照只能控制已识别并纳入设计的变量，观察性研究中的混杂更难消除，需要额外分析手段；把对照组的正常表现当作处理有效的证据，或忽略对照与实验组在时间和批次上的差异，都是常见误区。', 'guide-05-15': '显微观察旨在突破肉眼分辨极限，利用光学、电子、扫描探针或X射线等显微技术，使微小结构成像成为可能。其核心原理是让电磁辐射或电子束与样品相互作用（如衍射、反射、折射），再收集散射信号或其它信号来构建图像；成像方式包括宽场照射（如普通光镜、透射电镜）和扫描细束（如共聚焦、扫描电镜）。扫描探针则依靠探针与样品表面的相互作用。X射线显微术可三维、无损成像，便于同一标本的重复观察。\n\n应用时需先明确观察目的，再选择技术：需要区分无色透明的活细胞内部结构时，普通明场光学显微镜对比度不足，常需染色或改用能增强衬度的方式，但染色往往需固定并杀死样品，还可能引入处理造成的假象。判断图像尺度时，要意识到光学显微镜受衍射限制，可见光下分辨率约为0.2微米，实用放大倍数上限约1500倍；焦平面外的光会降低清晰度，因此不能只看放大倍数，还要关注分辨率、衬度和聚焦。显微观察的边界在于分辨率、对比度和样品制备之间的权衡，将放大倍数等同于可分辨细节是常见误区。', 'guide-06-01': '速度描述物体位置变化的快慢，是位移与所用时间的比值（平均速度），在极限意义下可得到瞬时速度；加速度描述速度变化的快慢，是速度变化量与时间的比值。二者都是矢量，既有大小也有方向。在直线运动中，通常取一个正方向，用正负号表示方向：速度的正负表示运动方向，加速度的正负表示速度变化的方向。加速度与速度同向时物体加速，反向时减速；加速度的大小并不直接表示速度的大小。\n\n分析运动时，可按步骤进行：先选定参考系和正方向，明确研究对象；再列出已知量，区分位移、路程、速度、速率等概念；根据题意画运动草图或图像（如位置—时间图、速度—时间图）；最后选用合适的关系式求解，并检查单位与正负号是否合理。常见误区包括把速度大小与加速度大小混为一谈、认为速度为零时加速度必为零，以及忽略方向而把矢量当作标量处理。对于曲线运动，还需注意加速度方向与速度方向一般不共线。边界上，匀变速直线运动的关系式只适用于加速度恒定的情形，变加速运动需借助图像或微积分思想分析。', 'guide-06-02': '力是物体之间相互作用的结果，它改变的不是物体“有多快”的单一数值，而是运动状态本身：速度的大小、方向，或二者同时改变。判断力与运动的关系时，先明确研究对象，再梳理它受到的各个力，必要时用受力图表示；合力决定加速度的方向与大小，速度方向则由运动轨迹和受力共同决定。物体可因惯性保持匀速直线运动或静止，这并不意味着它没有受力，而是所受合力为零。\n\n观察一辆加速或转弯的物体时，可按“定对象—画受力—求合力—判断状态变化”的次序分析：先看哪些接触力和非接触力作用在它身上，再判断合力是否为零、方向指向哪里，最后对应速度是增大、减小还是转向。常见误区是把“运动”等同于“有力作用”，或把速度大小不变误认为运动状态不变；匀速圆周运动中速率虽不变，方向却持续改变，仍属运动状态变化。分析时还要注意区分施力物体与受力物体，避免把惯性当成一种力。', 'guide-06-03': '能量转化描述的是能量在不同形式之间转移的过程，如动能、重力势能、弹性势能与内能之间的转换；能量守恒则指出，在一个孤立系统中，能量总量保持不变，减少的形式必然以其他形式出现。理解这一主题的关键，是把“转化”看作过程、把“守恒”看作总量约束：先确定系统边界和参与的能量形式，再追踪能量从哪来、到哪里去，最后核对初末状态的总量是否相等。\n\n分析具体情境时，可先选取研究对象并划定系统，列出初态与末态各自的能量形式，再写出转化关系，检查是否有摩擦生热、空气阻力等耗散渠道。常见误区是只盯住某一种能量而忽略内能等不易观察的形式，或把“能量消失”当作事实；实际上，耗散的能量通常转化为内能并散失到环境中。还需注意，能量守恒并不保证能量可被全部有效利用，转化效率受过程不可逆性限制；判断时要把“守恒”与“可用性”区分开，避免把宏观机械能不变误当作整个系统能量不变。', 'guide-06-04': '波是振动或扰动在介质或空间中的传播。描述一个波，常抓住两个量：频率是单位时间完成的振动次数，单位是赫兹；波长是在同一时刻沿传播方向相邻两个同相位点之间的距离，单位为米。二者的联系由波速决定：波速等于波长乘频率，即 v=λf。波速取决于波的种类和所通过的介质，而不是频率本身。波传播时，介质质点只围绕平衡位置振动并传递能量，整体不随波迁移。\n\n观察时，可先在纸上画出一条波形，标出一个完整振动周期内相邻同相点来读波长，再数单位时间内经过某点的波峰数得到频率，然后用 v=λf 校验两者是否自洽。分析声波、水波或光波时，要注意区分波在介质中的传播速度与振动速度，不要把速度与频率混为一谈。常见误区包括认为频率越高波速一定越大，以及把横波中的质点振动方向当成波的传播方向。对于只给草图、没有时间或空间标尺的情况，波长与频率只能作相对比较，不能给出绝对数值。', 'guide-06-08': '热传递描述能量因温差从高温处向低温处转移的过程，通常分为三种方式。传导依靠分子或自由电子等微观粒子相互接触传递能量，固体中尤其常见；对流依靠流体本身的宏观流动，把热量从一处带到另一处，发生在液体和气体中；辐射则以电磁波形式向外传递能量，不需要介质，任何温度高于绝对零度的物体都在辐射。三者可以同时出现，例如房间里的取暖设备既有辐射，也有空气对流。\n\n分析实际情景时，先判断参与传热的物质状态：只在固体内部相邻部分之间进行，多半是传导；若流体发生上升下降等整体流动，则考虑对流；若热量跨越真空或来自远处高温物体，则考虑辐射。可做的观察包括比较金属勺和木勺放入热水的感受、观察烧杯中水的对流路径、比较深色与浅色表面在阳光下的升温差异。边界在于，真空只能靠辐射传热，不能传导或对流；对流的启动依赖于流体能够流动。常见误区是把温度与热量混为一谈，认为冷物体“吸收冷”，或认为辐射只在发光时发生。判断时应以能量流向和是否有温差为准。', 'guide-06-09': '压强描述流体对接触面的压力作用，通常以单位面积受力定义；浸入流体中的物体所受浮力源于上下表面压强差。静止流体内压强随深度增加，连通器内同种液体自由液面通常相平；当流体流动时，流速大的局部压强较小，这是伯努利关系给出的流动效应。\n\n分析时可先辨别流体是否静止：静止问题用深度与压强关系并注意选取同一水平面；流动问题先看流线疏密、比较流速，再判断压强变化。还要检查流体是否同种、密度是否均匀，容器是否密闭。常见误区是把浮力只看成物体下方压力而忽略上方压力，或把流速大理解为压强大，两者都会导致受力方向判断错误。', 'guide-06-10': '简谐振动是物体在回复力与位移成正比、方向指向平衡位置时的往复运动，位移随时间按正弦或余弦规律变化。振动的快慢由固有频率决定，振幅影响能量大小；当外力变化的频率接近系统固有频率时，受迫振幅会显著增大，这就是共振。\n\n观察时可先找平衡位置和回复力来源，再记录位移随时间的变化，判断周期与振幅是否稳定；对受迫系统则改变驱动频率，比较不同频率下的振幅，寻找最大响应附近。需要注意阻尼会使共振峰变宽、峰值降低，小角度或小位移近似也只在有限范围内成立；不能把共振简单理解为任何振动都会无限增强。', 'guide-07-08': '化学平衡描述的是可逆反应在一定条件下正逆反应速率相等、各组分浓度保持恒定的状态。它并非反应停止，而是一种动态平衡：微观上分子仍在不断碰撞与转化，宏观上净变化为零。判断是否达到平衡，常看正逆速率是否相等、各物质浓度是否不再改变；平衡常数则与温度有关，不随浓度变化而改变。\n\n分析时可按“写方程式—列三段式—代平衡常数—验算”的顺序处理，先明确起始量、转化量和平衡量，再判断移动方向。注意不要把“浓度相等”误当成平衡标志，也不要把催化剂当作改变平衡位置的手段；催化剂只改变达到平衡的快慢。边界在于，平衡常数只适用于给定温度下的可逆反应，勒夏特列原理只是定性判断移动方向，不能替代定量计算。', 'guide-07-09': '热化学关注化学反应中能量以热量等形式释放或吸收的变化，核心是焓变。放热反应的焓变为负，吸热反应的焓变为正；反应热的大小与反应物和生成物的状态、计量数以及测定条件有关，因此书写热化学方程式时必须标明物质聚集状态和对应的焓变。\n\n观察和计算时，可先确认方程式是否配平、是否注明状态，再检查焓变正负号与数值是否对应。应用盖斯定律时，把目标反应拆成已知反应的组合，并同步调整系数和焓变，注意反向反应要改变符号。常见误区是忽略聚集状态对焓变的影响，或把键能、反应热和活化能混为一谈；能量变化不等同于反应速率，能不能发生还涉及活化能等因素。', 'guide-07-10': '有机分子的结构表示，是通过图形呈现分子内原子如何连接以及化学键如何分布。与仅能表达有限信息的分子式不同，结构式还能反映几何排布和立体化学，因此能区分分子式相同但空间结构不同的异构体。常见表示法包括路易斯结构、简缩式、键线式、纽曼投影、环己烷构象、哈沃斯投影和费歇尔投影等。结构式中的键常用线条表示，单线、双线、三线分别对应单键、双键和三键；在键线式中，碳原子常以拐角表示，氢原子则根据碳的四价规则隐含推断。电子可用圆点或圆圈表示，电荷用⊕和⊖标出。立体化学通过实楔形键和虚楔形键表示原子位于纸面前方或后方，波浪键则表示立体化学未指定或为异构体混合物。结构式还可与SMILES、InChI等系统命名格式相互转换，但化学家描述反应时更常用结构式，因为它能直观展示分子及其变化。', 'guide-07-11': '聚合物是由许多重复单元通过共价键连接而成的大分子，这些重复单元通常来自小分子单体。单体之间可以通过加成聚合或缩合聚合等方式连接，形成线形、支化或交联的网络结构。聚合物的链长、重复单元结构、支化程度和交联密度共同决定其力学性能、热稳定性和溶解性等。日常材料中，聚乙烯、聚丙烯、聚氯乙烯、聚苯乙烯和聚酯等都属于常见聚合物；它们的外观和用途差异，往往源于分子链的排列方式和聚集态结构，而不是单一元素组成。例如，线形链容易相互滑动而表现柔软，交联网络则限制链运动而表现弹性或刚性。观察日常塑料制品时，可先查看标识了解材质类别，再结合其透明性、硬度、柔韧性和耐热性推测链结构特点。回收标识中的数字对应不同树脂类别，但同一种聚合物因添加剂和加工方式不同，性能也可能差异很大，不能仅凭外观判断其安全性或可回收性。', 'guide-07-12': '实验室里既有高压高温、腐蚀性或有毒化学品与蒸气，也有辐射、火灾、爆炸和感染性生物因子等风险。防护依靠安全培训与制度落实、对实验设计做安全审查、正确使用个人防护装备，并对特别危险的操作采用同伴制度。许多国家对实验室工作有健康安全法规，事故性或有意的有毒、感染性物质排放还可能造成环境健康危害。\n读者可从识别危害开始：列清所用化学品与生物材料的性质，据此选防护和通风；高风险步骤前做设计审查，操作时落实培训要求和两人互助，事后检查废弃物与泄漏。化学品危害包括致癌、刺激、腐蚀、致敏和损伤血液、肺、眼等；生物危害来自血液体液、培养标本、组织、动物等。边界是防护装备不能替代工程控制与制度，模糊的“小心”不等于措施；也不要只看标签而忽略实验设计中的火灾爆炸等物理风险。', 'guide-07-13': '分离混合物的核心，是利用各组分在物理性质上的差异，使它们进入不同相或不同空间。常见做法包括过滤（分离不溶固体与液体）、蒸发或蒸馏（利用沸点差异）、萃取（利用溶解度差异）、层析（利用吸附与分配差异）和离心（利用密度差异）。选择方法时，要先判断混合物是固态、液态还是气态，再比较各组分在溶解度、沸点、密度、吸附性等方面的差别。\n可执行步骤是：先明确要回收什么、杂质是什么，再选一种或几种方法组合，如过滤除去不溶物后再蒸馏或重结晶。操作中观察是否出现分层、沉淀、沸腾温度变化等，以判断分离是否有效，并检查产物纯度。边界在于蒸馏不能分离沸点相近或形成共沸的组分，过滤不能除去溶解的杂质，萃取剂也不能与体系互溶。常见误区是把“混合物变澄清”当成“已经提纯”，或期待一次操作完成全部分离。', 'guide-09-15': '比例尺是地图上距离与实地距离的比值，通常表示为数字比例尺（如1:50000）或线段比例尺。它决定地图表现的空间范围和细节程度：比例尺越大，地图覆盖的实地范围越小，但要素更详细；比例尺越小，范围越大，但细节被压缩。地图上的距离必须通过比例尺换算，不能直接把图上厘米数当作实地距离。\n\n使用地理数据时，先确认比例尺的形式，再统一单位进行换算：图上距离除以比例尺分母，得到实地距离。比较不同来源的数据前，还要检查比例尺是否一致，避免将不同尺度的数据直接叠加。常见误区是忽略比例尺对概括程度的影响，把大比例尺地图的细节直接套用到小比例尺区域；另外，比例尺会随地图缩放而失效，需以原始标注为准。', 'guide-10-01': '叙述视角决定读者能获取哪些信息，以及信息的可信程度。第一人称视角只能呈现叙述者所见所感，信息带有主观限制；全知视角可以进入多个人物的内心，交代背景和因果；限知第三人称则固定跟随某一人物，信息范围与人物认知同步。视角的选择直接影响悬念设置、人物塑造和情节推进：信息被隐藏时产生悬念，信息被提前透露时可能形成反讽或预兆。\n\n分析文本时，可以先标记叙述人称，再判断信息边界：哪些内容只有叙述者知道，哪些内容被刻意省略，哪些内容超出了人物认知。接着观察视角是否稳定，是否存在转换，以及转换带来的信息落差。常见误区是把第一人称等同于作者本人，或把全知视角理解为任意插入信息；实际上，视角是作者控制信息分配的叙事策略，需要结合上下文判断其效果。', 'guide-10-02': '人物塑造的核心在于让角色的行动动机可信且可追溯。动机通常由欲望、恐惧、价值观与外部压力交织而成，它们既塑造人物在关键时刻的选择，也通过选择反过来暴露人物的内在结构。读者判断一个人物是否立得住，往往不是看作者给了多少性格标签，而是看行动之间是否存在可理解的因果链：角色想要什么、害怕失去什么、愿意付出什么代价，以及这些因素在冲突中如何相互拉扯。\n\n分析人物时，可以先列出其在关键场景中的目标与阻碍，再追问其行动背后的欲望与恐惧，并检查这些动机是否与人物此前的行为一致，或是否存在可解释的转变。写作时则要避免两类常见误区：一是用直白的心理说明替代行动呈现，二是让人物只为推动情节而行动，导致动机断裂。需要注意的是，人物动机不必单一或稳定，矛盾本身也可以成为塑造深度的手段，但矛盾必须能在文本中找到铺垫与回响。', 'guide-10-03': '意象的重复与变化，是指同一意象在文本中多次出现时，既保持可辨识的关联，又因语境、位置和搭配的变化而产生新的意味。重复建立读者对意象的敏感，使它在不同场景中形成呼应；变化则让意象避免沦为机械符号，通过增减细节、转换视角或改变情感色彩，让同一个物象承载递进或转折的意义。意象的效力往往来自这种“同中有异”：读者既能认出它的回响，又能感受到它在新的语境中被重新激活。\n\n分析时，可以先标注意象每次出现的位置、上下文和修饰语，比较其情感倾向与关联对象是否发生变化，再判断这些变化是否与人物处境或主题推进相配合。写作中常见的误区是把重复理解为简单复现，只在数量上堆叠同一意象，却不让它在意义上生长；另一种误区是变化过大，使前后失去可辨识的联系。需要留意的是，意象解读应以文本证据为准，避免把偶然出现的物象过度阐释为精心设计的象征。', 'guide-10-06': '潜台词是对话中未明说却能被听者推断出的隐含意义，它依附于字面话语之下，需要听者“读出言外之意”才能完整理解。潜台词可存在于人物动作、表情、语气、肢体语言以及暗示性指控中，例如一个简短冷淡的回答可能暗示说谎或回避。潜台词不同于明确陈述的内容，后者因缺少隐藏性而不构成潜台词。\n\n要识别潜台词，可先留意话语与语境之间的张力：人物为何在此刻说这句话、回避了什么、伴随何种表情或动作。再结合前文关系与场景，推断未说出的意图或态度。注意区分合理推断与过度解读，避免将一切沉默都视为深意；潜台词需有文本内线索支撑，且常依赖观众对文化惯例的熟悉。', 'guide-10-07': '文学改编是把作品从一种媒介、风格或文化转移到另一种媒介的实践，常见形式包括小说改成电影、电视剧、戏剧、游戏或音乐剧，也包括翻译和小说化。改编可视为互文性与跨媒介交换的特例，涉及符号系统的转码以及对其他文化、语言和审美规范的吸收。历史上，古希腊戏剧对神话的改编、莎士比亚对既有素材的依赖都说明改编由来已久。\n\n分析改编时，可先确认源文本与目标媒介的差异，再观察哪些情节被保留、删减或重组，以及人物动机和主题如何随媒介特性变化。可借鉴“转置、评论、类比”三种类型：贴近原作的呈现、有意或无意的改动、以及大幅重构以生成新作品。注意避免以“忠实度”为唯一标准，改编的成功与否还取决于目标媒介的叙事逻辑；同时要警惕将改编简单视为对原作的降格或复制。', 'guide-10-10': '版本差异与校勘关注同一文本在不同版本中的文字出入，以及如何通过比勘恢复或说明文本原貌。版本差异可能源于抄写、刻印、排印或编辑改动，表现为字词增减、次序颠倒、异体字和标点不同；校勘则依据早期版本、引文、上下文和文意，判断异文的正误或并存理由，并记录依据。\n\n实际比对时，先确定底本与参校本，逐字对照并列出异文表，再按“有无早期依据、是否影响文意、是否与其他段落呼应”逐条判断，存疑处保留并注明。常见误区是把后出版本当作更可靠，或只凭语感改字而不交代依据；校勘的目标是说明文本状态，而非追求单一“正确”文本。', 'guide-13-03': '结构体系指建筑或构件中承受荷载的子体系，通过相互连接的构件传递荷载。按主要设计荷载下构件产生的主要应力，可分为受拉、受压、桁架、受剪和受弯等类型；实际建筑或桥梁常组合多种基本类型以满足功能要求。高层建筑的结构体系还需同时应对竖向重力荷载与风、地震引起的侧向荷载，只有承担荷载的构件属于结构体系。\n\n分析受力路径时，先识别主要荷载及其传递方向，再追踪从荷载作用点到基础的连续路径，判断各构件以拉、压、剪还是弯为主，并检查受压构件的屈曲风险与连接可靠性。常见误区是只看单个构件强度而忽略整体传力连续性，或把非结构构件误认为承重部分；组合体系还需确认各子体系之间的荷载分配与协同工作。', 'guide-13-05': '街道尺度指由建筑高度、街道宽度、界面连续性和街道设施共同构成的围合关系，它直接作用于行人的距离感、安全感与停留意愿。建筑高度与街道宽度的比例是关键变量：比例偏高时产生峡谷般的压迫感，偏低时则显得开阔松散；连续的沿街立面、首层开窗和清晰的路缘，会强化人的方向判断与场所归属。步行感受还受界面材质、遮阴、噪声和视觉干扰影响，这些因素共同决定了街道是否“可走”。\n\n观察时可先取一段街道，记录两侧建筑高度与路面宽度，估出高宽比，再沿步行路线标记立面中断处、出入口、树池和座椅的位置，并用“围合、压迫、松弛、单调”等词描述即时感受。分析时把尺度数据与感受对应，避免只凭宽窄下结论，因为同一比例在不同界面条件下体验差异很大。需注意，步行不只是空间几何问题，还涉及通行宽度、无障碍和交通流量；单看高宽比容易忽略安全和舒适的实际约束。', 'guide-13-09': '字体选择影响信息被看见、读清和记住的速度。字形结构、字重、字距、行距、字号与底色对比共同决定识别难度：笔画粗细差异小、字形过窄或装饰过多时，远距离和低视力条件下的辨识会下降；连续大段文字若行距过密，读者容易串行。不同字体还会传递语气，无衬线体常用于屏幕和导向，衬线体用于较长文本时有其阅读优势，但最终仍取决于使用场景与显示条件。\n\n实际应用可按三步检查：先明确阅读距离和媒介，再在目标尺寸下测试候选字体，最后观察读者能否在短时间内准确读出关键词和数字。测试时保持字号、对比度和光照一致，只更换字体变量，并记录误读位置。常见误区是把字体风格等同于可读性，或只在设计软件的大字号下判断；在真实距离、缩放比例和色觉差异下，间距与对比度往往比字体名气更关键。', 'guide-13-13': '无障碍环境的核心是确保残障人士能够无障碍地使用产品、服务、车辆或建筑环境，既包括无需协助的直接访问，也包括与辅助技术（如屏幕阅读器）兼容的间接访问。它关注消除物理与数字屏障，如轮椅坡道、盲文标识、电梯、过街音响信号、网站可访问性等，并强调通过立法（如《美国残疾人法案》、WCAG）推动标准化。无障碍不同于可用性（特定用户在特定情境下有效、高效、满意地达成目标的程度），也不同于通用设计（以单一方案适应最广泛人群），其重点在于确保所有人（包括残障者）不存在访问障碍。\n\n观察一个环境是否无障碍，可先识别潜在障碍：入口是否有高差且无坡道、通道宽度是否足够、标识是否提供盲文或语音、网站是否支持键盘操作和屏幕阅读器。然后对照相关法规或标准（如ADA、WCAG）检查合规性，并模拟不同残障用户（肢体、视觉、听觉、认知）的实际使用流程，记录卡点。注意无障碍不只是加装坡道，还涉及信息获取、辅助技术兼容和全流程平等参与；常见误区是将无障碍等同于可用性或通用设计，或认为只需满足肢体障碍需求。边界在于不同国家法规和标准存在差异，需结合具体场景与适用法律评估。', 'guide-02-10': '艺术作品的保存与修复需要同时考虑物质结构与作品的历史信息。保存侧重于通过环境控制、包装运输和日常维护减缓老化与损坏；修复则是在此基础上对已有损伤进行处理，强调可逆性、可识别性和最小干预，使作品稳定且不掩盖其原始材料与历史痕迹。\n\n观察一件作品时，可先检查支撑体、涂层和保存环境，再区分表面污渍、开裂、脱落等不同问题，并记录材质、损伤范围与既往修复。修复前应制定方案、拍照记录，材料需经测试且避免不可逆处理；无法判断时宜停止操作并咨询专业人员。常见误区是把“看起来变新”当作目标，或未经评估直接清洁、补色，这反而可能造成二次损伤。'}

def shared_materials():
    return [
        dict(
            id=key,
            category=category,
            title=title,
            source_url=VERIFIED_LINKS.get(key, (url, license_url, terms))[0],
            license_url=VERIFIED_LINKS.get(key, (url, license_url, terms))[1],
            resource_license=VERIFIED_LINKS.get(key, (url, license_url, terms))[2],
            source_verified=key in VERIFIED_LINKS,
            source_title=VERIFIED_SOURCE_TITLES.get(key, title),
            content=CONTENT_REVISIONS.get(key, CONTENT_OVERRIDES.get(key, content)),
            summary=CONTENT_REVISIONS.get(key, CONTENT_OVERRIDES.get(key, content))[:180] + "…",
            content_license="CC0 1.0（本站独立编写的知识卡文字）",
            content_license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            content_kind="知识卡 + 专题页" if key in VERIFIED_LINKS else "知识卡 + 学科入口",
        )
        for key, category, title, url, license_url, terms, content in CATALOG
        if key in VERIFIED_LINKS
    ]


def shared_categories() -> list[str]:
    return list(dict.fromkeys(item[1] for item in CATALOG))


def rank_shared_materials(query: str, categories: list[str] | None, limit: int):
    import re

    def terms(value: str) -> set[str]:
        found: set[str] = set()
        for part in re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+", value.lower()):
            if re.fullmatch(r"[\u3400-\u9fff]+", part):
                found.update(part[i : i + 2] for i in range(len(part) - 1))
                if len(part) == 1:
                    found.add(part)
            else:
                found.add(part)
        return found

    query_terms = terms(query)
    if not query_terms:
        return []
    allowed = set(categories) if categories is not None else None
    ranked = []
    for item in shared_materials():
        if allowed is not None and item["category"] not in allowed:
            continue
        title_terms = terms(item["title"] + " " + item["category"])
        body_terms = terms(item["content"])
        title_score = len(query_terms & title_terms) / len(query_terms)
        body_score = len(query_terms & body_terms) / len(query_terms)
        score = 0.8 * title_score + 0.2 * body_score
        if score > 0.04:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return ranked[:limit]


def material_text(item, original_content: str | None = None, retrieved_at: str | None = None):
    text = (
        f"{item['title']}\n分类：{item['category']}\n\n{item['content']}\n\n"
        f"知识卡许可：{item['content_license']}\n{item['content_license_url']}\n"
        f"参考资源：{item['source_url']}\n外部资源许可：{item['resource_license']}\n"
        f"许可说明：{item['license_url']}\n"
        "说明：本站知识卡并非外部资源原件；导入不包含外部图片、录音或文档全文。"
    )
    if original_content:
        text += (
            f"\n\n原始网页文字（抓取时间：{retrieved_at or '未记录'}）\n"
            f"来源：{item['source_url']}\n以下内容从来源网页提取，供当前账号建立检索索引：\n\n"
            f"{original_content}"
        )
    return text
