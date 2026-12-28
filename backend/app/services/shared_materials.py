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

# fmt: on


def shared_materials():
    return [
        dict(
            id=key,
            category=category,
            title=title,
            source_url=url,
            license_url=license_url,
            resource_license=terms,
            content=content,
            summary=content[:75] + "…",
            content_license="CC0 1.0（本站独立编写的知识卡文字）",
            content_license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            content_kind="知识卡 + 开放资源入口",
        )
        for key, category, title, url, license_url, terms, content in CATALOG
    ]


def material_text(item):
    return (
        f"{item['title']}\n分类：{item['category']}\n\n{item['content']}\n\n"
        f"知识卡许可：{item['content_license']}\n{item['content_license_url']}\n"
        f"参考资源：{item['source_url']}\n外部资源许可：{item['resource_license']}\n"
        f"许可说明：{item['license_url']}\n"
        "说明：本站知识卡并非外部资源原件；导入不包含外部图片、录音或文档全文。"
    )
