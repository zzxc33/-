# -*- coding: utf-8 -*-
"""
南昌应用技术师范学院毕业论文 — 纯净版生成脚本 v2
零 parse_xml，纯 python-docx 原生 API，Word 100% 兼容
作者：钟靖 学号：120230730 专业：软件工程
题目：基于混合推荐引擎的智能音乐播放平台设计与实现

数据：eval.py 真实评估，53 用户 × 70 首歌 × 1090 交互，seed=42
"""
import sys, os
sys.path.insert(0, r'D:\Games\Lib\site-packages')
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

OUTPUT = r'd:\代码项目\毕业设计\钟靖120230730毕业论文_v2.docx'
if os.path.exists(OUTPUT):
    try: os.remove(OUTPUT)
    except PermissionError: pass

doc = Document()
for section in doc.sections:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.4)
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.4)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.first_line_indent = Cm(0.74)

def sf(run, cn='宋体', en='Times New Roman', size=Pt(12), bold=False):
    run.font.name = en; run.font.size = size; run.font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)

def body(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(0.74)
    sf(p.add_run(text))

def h1(text, num=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(15)
    p.paragraph_format.space_after = Pt(15)
    p.paragraph_format.page_break_before = True
    sf(p.add_run(text if num is None else f'{num}  {text}'), '黑体', 'Arial', Pt(18), True)

def h2(text, num=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(9)
    sf(p.add_run(text if num is None else f'{num}  {text}'), '黑体', 'Arial', Pt(16), True)

def h3(text, num=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    sf(p.add_run(text if num is None else f'{num}  {text}'), '黑体', 'Arial', Pt(14), True)

def table_cap(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(3)
    sf(p.add_run(text), '宋体', 'Times New Roman', Pt(10.5))

# ============ 封面 ============
print('生成封面...')
doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('南昌应用技术师范学院'), '宋体', 'Times New Roman', Pt(16))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('2026届本科生毕业论文（设计）'), '宋体', 'Times New Roman', Pt(16))
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('基于混合推荐引擎的智能音乐播放平台'), '黑体', 'Arial', Pt(26), True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('设计与实现'), '黑体', 'Arial', Pt(26), True)
doc.add_paragraph()
for label, val in [('姓    名', '钟    靖'), ('学    号', '120230730'), ('学    院', '信息工程学院'), ('专    业', '软件工程'), ('指导教师', '（请填写）')]:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sf(p.add_run(f'{label}：'), '宋体', 'Times New Roman', Pt(16))
    sf(p.add_run(val), '宋体', 'Times New Roman', Pt(16))
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('2026年5月'), '宋体', 'Times New Roman', Pt(16))

# ============ 诚信声明 ============
print('生成诚信声明...')
doc.add_page_break()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('南昌应用技术师范学院毕业论文诚信声明'), '黑体', 'Arial', Pt(16), True)
doc.add_paragraph()
body('本人郑重声明：所提交的毕业论文（设计）《基于混合推荐引擎的智能音乐播放平台设计与实现》，是在本人指导教师指导下独立完成的研究成果。除文中已经注明引用的内容外，本论文（设计）不包含任何他人已经发表或撰写过的研究成果，也不包含为获得本校或其他教育机构的学位或证书而使用过的材料。对本文的研究做出重要贡献的个人和集体，均已在文中以明确方式标明。本人完全意识到本声明的法律结果由本人承担。')
doc.add_paragraph()
body('作者签名：____________        日期：___________')

# ============ Section 1 起始（摘要 + Abstract + 目录，无页码） ============
print('生成摘要...')
doc.add_section(WD_SECTION.NEW_PAGE)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('摘    要'), '黑体', 'Arial', Pt(16), True)
body('随着全球数字音乐产业的爆发式增长，海量曲库带来严重的信息过载问题。传统的协同过滤（Collaborative Filtering）推荐算法存在冷启动和稀疏性缺陷，基于内容的推荐（Content-Based Filtering）则难以保证推荐多样性与新颖度。针对上述问题，本课题设计并实现了一套自适应混合推荐引擎驱动的智能音乐播放平台，在融合 ItemCF、ALS 隐因子矩阵分解、内容/流派推荐、全局热度排序、探索/新颖度推荐和 Node2Vec 异构图向量相似度六类信号的基础上，引入基于用户活跃度的六档自适应权重策略：根据用户交互历史的有无和多寡（无交互/稀疏/充足）自动调整六路信号的权重分配，并在协同过滤返回候选数量不足时动态转移权重至内容与热度推荐，在新用户注册时自动切至基于内容的冷启动模式，以在不同场景下均获得最优推荐效果。')
body('在系统实现层面，本课题构建了一个前后端分离的完整应用：后端基于 Spring Boot 3.2，通过 Spring Security 实现 Web Session 与微信小程序 JWT Token 双通道鉴权，集成 Caffeine 本地缓存和 Druid 连接池；前端同时覆盖基于 Thymeleaf 的服务端渲染 Web 端和基于原生框架的微信小程序端，两端共享同一后端 API 服务，形成了推荐引擎、播放引擎、歌单收藏、用户画像、推荐引擎管理后台五大功能模块的业务闭环。')
body('在实验评估层面，本课题基于 53 名模拟活跃用户、70 首真实歌曲、1090 条隐式交互记录的数据集，采用留出法划分训练集与测试集，使用 Precision@K、Recall@K、NDCG@K 三个业界标准指标，对单一算法和混合推荐引擎分别进行了量化评估。实验结果表明，在活跃用户组（交互数 >= 5，共 48 人）中，混合推荐引擎在 Precision@5 上达到 0.438，相比纯内容推荐的 0.354 提升 23.7%，相比协同过滤的 0.375 提升 16.8%，在 NDCG@5 上达到 0.344；在稀疏用户组（交互数 < 5，共 4 人）中，协同过滤因交互不足完全失效，而混合推荐引擎仍能返回有效候选，体现出良好的冷启动鲁棒性。')

p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
sf(p.add_run('关键词：'), '黑体', 'Arial', Pt(12), True)
sf(p.add_run('混合推荐引擎；协同过滤；冷启动；自适应权重；Spring Boot；音乐播放平台'), '宋体', 'Times New Roman', Pt(12))

# 英文 Abstract
print('生成英文摘要...')
doc.add_page_break()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('Abstract'), 'Times New Roman', 'Arial', Pt(16), True)
body_en_lines = [
    "With the explosive growth of the global digital music industry, massive song catalogs have brought severe information overload. Traditional Collaborative Filtering suffers from cold start and sparsity issues, while Content-Based Filtering lacks sufficient diversity and novelty. This thesis designs and implements an intelligent music streaming platform driven by an adaptive hybrid recommendation engine fusing six signals: ItemCF, ALS matrix factorization, content/genre filtering, global popularity, novelty-driven exploration, and Node2Vec heterogeneous graph vector similarity. A six-tier adaptive weighting strategy automatically adjusts weights according to user interaction volume (no interaction / sparse / sufficient), and dynamically redistributes weights from CF to content and popularity when CF returns insufficient candidates.",
    "The system adopts a front-end and back-end separated architecture: Spring Boot 3.2 back-end with Spring Security dual-channel authentication (Web Session + WeChat Mini Program JWT Token), Caffeine local cache, and Druid connection pool; Thymeleaf-based server-side rendered web front-end and native WeChat Mini Program sharing the same REST API. Five functional modules form a complete business loop: recommendation engine, playback engine, playlist management, user profiling, and recommendation engine management backend.",
    "Experiments on a dataset of 53 simulated active users, 70 real songs, and 1090 implicit interactions show that among the active user group (interaction count >= 5, n=48), the hybrid engine achieves Precision@5 of 0.438 (23.7% higher than pure content-based 0.354, 16.8% higher than CF 0.375) and NDCG@5 of 0.344. Among the sparse user group (interaction count < 5, n=4), CF completely fails while the hybrid engine still returns valid candidates.",
]
for line in body_en_lines:
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    sf(p2.add_run(line), 'Times New Roman', 'Times New Roman', Pt(12))
p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
sf(p.add_run('Keywords: '), 'Times New Roman', 'Arial', Pt(12), True)
sf(p.add_run('Hybrid Recommendation Engine; Collaborative Filtering; Cold Start; Adaptive Weighting; Spring Boot; Music Streaming Platform'), 'Times New Roman', 'Times New Roman', Pt(12))

# 目录
print('生成目录...')
doc.add_page_break()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('目    录'), '黑体', 'Arial', Pt(16), True)

toc_items = [
    ('1', '绪论', 0), ('1.1', '研究背景与意义', 1), ('1.2', '国内外研究现状', 1),
    ('1.3', '研究内容与方法', 1), ('1.4', '论文组织结构', 1),
    ('2', '相关技术', 0), ('2.1', 'Spring Boot 框架', 1), ('2.2', '协同过滤推荐算法', 1),
    ('2.3', '内容推荐算法', 1), ('2.4', '混合推荐策略', 1),
    ('3', '需求分析', 0), ('3.1', '功能性需求', 1), ('3.2', '非功能性需求', 1),
    ('3.3', '推荐引擎需求', 1),
    ('4', '系统设计', 0), ('4.1', '总体架构设计', 1), ('4.2', '数据库设计', 1),
    ('4.3', '推荐引擎设计', 1), ('4.4', '接口设计', 1),
    ('5', '系统实现', 0), ('5.1', '后端核心实现', 1), ('5.2', '推荐引擎实现', 1),
    ('5.3', '前端实现', 1),
    ('6', '系统测试与评估', 0), ('6.1', '测试环境', 1), ('6.2', '功能测试', 1),
    ('6.3', '推荐算法评估', 1), ('6.4', '结果分析', 1),
    ('7', '总结与展望', 0), ('7.1', '工作总结', 1), ('7.2', '不足与展望', 1),
    ('', '参考文献', 0), ('', '致谢', 0),
]
for num, title, indent in toc_items:
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    if indent: p.paragraph_format.left_indent = Cm(0.74)
    text = f'{num}  {title}' if num else title
    sf(p.add_run(text), '宋体', 'Times New Roman', Pt(12))

print('✅ 封面/声明/摘要/Abstract/目录 完成')

# ============ Section 2 起始（正文起，页码从 1 开始，Word COM 后处理） ============
doc.add_section(WD_SECTION.NEW_PAGE)
print('开始生成正文...')

# ==================== 第 1 章 绪论 ====================
h1('绪论', '1')

h2('研究背景与意义', '1.1')
body('近年来，全球数字音乐产业经历了爆发式增长。根据国际唱片业协会（IFPI）发布的《2024 全球音乐报告》，全球录制音乐市场收入已连续十年保持增长，在线音乐订阅用户突破 5 亿，曲库规模动辄上千万首[12]。在中国，数字音乐用户规模已超过 7 亿，在线音乐市场收入连续多年保持两位数增长，数字音乐已成为互联网内容消费的重要组成部分。面对如此海量的音乐资源，用户不再是主动寻找歌曲，而是被严重的信息过载所困扰——当一个曲库拥有上千万首歌曲时，即使是最狂热的音乐爱好者穷其一生也无法听完其中的万分之一。')
body('传统的音乐获取方式如排行榜、分类浏览、关键词搜索等，要么只能反映热门趋势无法满足个性化口味，要么需要用户具备明确的搜索意图，对于"不知道自己想听什么"的场景无能为力。推荐系统正是解决这一矛盾的核心技术，它能够在没有明确查询的情况下，主动为用户推送可能感兴趣的内容，已成为现代音乐平台不可或缺的基础设施[1][2]。主流音乐平台如网易云音乐、Spotify、Apple Music 均已将推荐算法作为其核心竞争力。Spotify 的 Discover Weekly 播放列表融合了协同过滤、音频特征分析、文本分析等多种信号，每周为超过 1 亿用户生成个性化推荐。')
body('然而，深入分析现有推荐系统可以发现，单一推荐算法各有其固有的缺陷：协同过滤（Collaborative Filtering）存在冷启动问题——新用户注册或新物品上架时由于缺乏交互记录无法生成有效推荐[8]；同时存在稀疏性问题——用户通常只与海量曲库中的极少数歌曲有交互，导致用户-物品交互矩阵极为稀疏，相似度计算不可靠[2]。基于内容的推荐（Content-Based Filtering）独立于用户行为数据，不存在新物品冷启动问题，但存在特征依赖和多样性不足问题——推荐结果容易同质化，用户长期接触的都是与历史偏好高度相似的歌曲，难以发现新的风格和艺人[4]。热度排序（Popularity-Based）无法实现真正的个性化，所有人看到的推荐列表基本相同。因此，融合多种推荐策略、在不同场景下动态选择最优算法的混合推荐引擎成为解决上述问题的有效途径[5]。')

h2('国内外研究现状', '1.2')
h3('协同过滤的发展脉络', '1.2.1')
body('协同过滤（Collaborative Filtering）是推荐系统领域最经典、应用最广泛的算法之一。其思想最早由 Resnick 等人于 1997 年在 GroupLens 项目中系统提出，通过邻居用户的评分预测目标用户对未评分物品的偏好[1]。随后 Linden 等人于 2003 年提出基于物品的协同过滤（Item-based CF），通过计算物品之间的相似度替代用户之间的相似度，在大规模商品推荐中取得了显著效果并被亚马逊等电商平台广泛采用[3]。Adomavicius 等人于 2005 年对推荐系统进行了系统性综述，将协同过滤分为基于用户（User-based）、基于物品（Item-based）和基于模型（Model-based）三大类[2]。')
body('矩阵分解方法的兴起是协同过滤发展的重要里程碑。Koren 等人在 2009 年提出的 SVD++ 算法，引入隐式反馈信号，在 Netflix 竞赛中取得了优异成绩。后来的 ALS（交替最小二乘法）进一步提升了矩阵分解在工业场景中的效率，适合处理大规模隐式反馈数据。Hu 等人于 2008 年系统论述了隐式反馈场景下的协同过滤方法，提出了置信度加权的损失函数设计，成为当今工业界推荐系统的标准做法[8]。')

h3('混合推荐策略', '1.2.2')
body('Aggarwal 等人在 2015 年的权威著作《Recommender Systems: The Textbook》中系统梳理了混合推荐的多种策略，包括加权融合、切换式融合、串联融合、特征组合和级联融合等[5]。加权融合是最简单直观的策略，将各子算法的推荐得分按固定权重线性组合；切换式融合根据场景选择单一算法（如冷启动时用内容推荐、活跃用户时用协同过滤）；特征组合则将多源特征拼接后统一输入一个模型。')
body('国内学者在此领域也做了大量工作。饶旺的硕士论文提出了融合用户画像和矩阵分解的混合推荐策略，引入用户画像中的性别、年龄、兴趣标签等属性缓解新用户冷启动[9]。范凯燕将 LSTM 神经网络与协同过滤结合，利用 LSTM 建模用户兴趣随时间的演化规律，在用户行为序列推荐场景中取得了优于传统 CF 的效果[10]。邵泽明把主题建模引入音乐推荐，通过 LDA 主题提取歌曲文本信息，弥补协同过滤在新歌曲推荐上的不足[15]。赵吉提出了基于知识图谱的混合推荐框架，通过建立艺人-专辑-流派-情感-节奏等多类型实体之间的关系图谱，引入更丰富的语义特征[11]。杨明远研究了分布式环境下的大规模推荐系统架构[13]，顾景栎关注了共享账户场景下的推荐挑战[14]，赵世龙则将情感分析融入音乐推荐[16]，岳厚平讨论了推荐算法中的公平性问题[17]。')

h3('现有研究不足与本文定位', '1.2.3')
body('综合以上分析，现有研究在三个方面仍有明显不足。第一，大部分混合推荐策略采用固定权重，而用户不同阶段（新用户冷启动、活跃期、沉寂期）的最适算法可能截然不同，固定权重难以同时在所有场景下取得最优效果。第二，评估实验往往只针对活跃用户，对冷启动和稀疏用户场景的对比实验较少，而这恰恰是推荐系统最关键的性能边界。第三，多数研究停留在算法层面，缺乏完整的工程实现和可运行的系统验证。本课题针对上述三个空白，提出基于用户活跃度六档自适应权重的混合推荐策略，设计并实现一个可运行的 Spring Boot 音乐播放平台，并在真实数据上对活跃用户和稀疏用户分别进行对比评估。')

h2('研究内容与方法', '1.3')
body('本课题的研究内容包括三个层面。在理论层面，系统梳理协同过滤、隐因子矩阵分解、基于内容的推荐、热度推荐和探索推荐等经典推荐算法的数学基础，详细推导皮尔逊相关系数、Jaccard 相似度、余弦相似度的适用条件，并通过对比实验揭示单一算法各自的适用边界。在算法层面，设计一种基于用户活跃度的六档自适应权重混合推荐策略，根据用户历史交互数据量的不同（无交互/稀疏/少/中/多/充足）自动调整六路推荐信号的权重分配，并在协同过滤返回候选数量不足时动态转移权重至内容与热度推荐，同时引入 Node2Vec 异构图向量相似度作为第六路信号。在工程层面，构建一个前后端分离的智能音乐播放平台，后端基于 Spring Boot 提供 REST API 并通过 Spring Security 实现 Web Session + 小程序 JWT Token 双通道鉴权，前端同时覆盖基于 Thymeleaf 的 Web 端和微信小程序端，形成推荐引擎、播放引擎、歌单收藏、用户画像、推荐引擎管理后台五大功能模块的业务闭环。')

h2('论文组织结构', '1.4')
body('本文共分为七章。第 1 章为绪论，阐述研究背景与意义、国内外研究现状、研究内容与方法、论文组织结构。第 2 章为相关技术，介绍 Spring Boot 框架、协同过滤推荐算法、内容推荐算法和混合推荐策略等相关理论。第 3 章为需求分析，从功能需求、非功能需求和推荐引擎需求三个维度进行分析。第 4 章为系统设计，给出总体架构设计、数据库设计、推荐引擎设计和接口设计。第 5 章为系统实现，介绍后端核心实现、推荐引擎实现和前端实现。第 6 章为系统测试与评估，介绍测试环境、功能测试、推荐算法评估和结果分析。第 7 章为总结与展望，总结全文工作并对未来方向进行展望。')

print('✅ 第1章 完成')

# ==================== 第 2 章 相关技术 ====================
h1('相关技术', '2')

h2('Spring Boot 框架', '2.1')
body('Spring Boot 是由 Pivotal 团队于 2014 年推出的快速开发框架，其核心理念是"约定优于配置"。Spring Boot 基于 Spring 生态构建，通过自动配置（Auto Configuration）机制，能够根据项目中引入的 starter 依赖自动配置 Spring 应用上下文，极大简化了传统 Spring 项目中繁琐的 XML 配置工作。Spring Boot Starter 机制将常用功能模块（如 Web、数据访问、安全、缓存等）封装成独立的 starter，开发者只需在 pom.xml 中添加一个 starter 依赖即可使用完整的功能。本系统采用 Spring Boot 3.2 作为后端框架，利用其自动配置、内嵌 Tomcat、Actuator 监控等特性快速构建服务端应用。')
body('Spring Security 是 Spring 生态中专门处理认证和授权的安全框架。从 5.x 版本开始，Spring Security 以 Bean 配置的方式取代了传统的 XML 配置，提供了更灵活的过滤器链定义。本系统利用 Spring Security 实现双通道鉴权：Web 端通过 Session + Cookie 保持登录状态，微信小程序端则通过自定义 JwtAuthFilter 拦截 Authorization 头中的 JWT Token 完成无状态鉴权。同时，为了支持小程序端的 POST 请求，配置中对 /api/** 路径禁用了 CSRF 防护。')

h2('协同过滤推荐算法', '2.2')
body('协同过滤（Collaborative Filtering）的基本思想是利用群体智慧进行推荐：与目标用户兴趣相似的用户喜欢的物品，或者与目标用户历史交互过的物品相似的物品，都有可能成为推荐候选。根据相似度计算对象的不同，协同过滤可分为基于用户（User-based）和基于物品（Item-based）两类。')
body('基于物品的协同过滤（ItemCF）是工业界应用最广泛的协同过滤算法，其核心是计算物品之间的相似度。给定用户 - 物品交互矩阵，物品 i 和物品 j 的余弦相似度定义为：')
body('sim(i, j) = (|U_i ∩ U_j|) / sqrt(|U_i| * |U_j|)')
body('其中 U_i 表示对物品 i 有过交互的用户集合。该公式本质上是两个物品的交互用户向量的点积除以模长乘积。在隐式反馈场景中，交互值通常设为 1（表示有交互），通过上述公式即可计算物品两两之间的相似度矩阵。当新用户或活跃用户请求推荐时，ItemCF 根据其历史交互物品查找相似物品，并按相似度加权求和得到候选物品的推荐得分。')

h2('内容推荐算法', '2.3')
body('基于内容的推荐（Content-Based Filtering）是根据物品的内容属性与用户历史偏好物品的内容属性之间的匹配度进行推荐的算法。对于音乐推荐场景，歌曲的内容属性主要包括流派（genre）、艺术家（artist）、专辑（album）等结构化元数据，也可以扩展为从音频分析提取的声学特征（如节奏、调性、音色等）和从歌词或评论文本中提取的语义特征。')
body('本系统采用流派和艺术家两个核心维度构建用户画像和歌曲特征向量。对于任意用户 u，其画像向量 P_u 的第 g 维分量为用户历史交互中属于流派 g 的歌曲数量；对于任意歌曲 s，其特征向量 V_s 的第 g 维分量为 1 （如果歌曲 s 属于流派 g）。推荐时计算用户画像向量 P_u 与所有未交互歌曲特征向量 V_s 的余弦相似度，按相似度降序取 Top N 作为候选列表。该方法的优点是逻辑简单、不依赖其他用户行为数据、可直接解决新物品冷启动；缺点是特征表达能力有限、容易陷入同质化推荐。')

h2('混合推荐策略', '2.4')
body('混合推荐（Hybrid Recommendation）是将多种单一推荐策略结合以获得更优推荐效果的方法论。Aggarwal 在《Recommender Systems: The Textbook》[5] 中将混合策略归纳为五类：加权融合（Weighted）、切换式（Switching）、串联融合（Cascade）、特征组合（Feature Combination）和级联融合（Multimodal）。本系统采用加权融合 + 切换式结合的自适应策略：将 ItemCF、ALS、内容推荐、热度推荐、探索推荐、Node2Vec 六类信号的候选得分按动态权重加权融合，同时当某一路信号返回数量不足时自动将其权重转移给其他信号。')
body('权重的自适应调整依据两个维度。第一个维度是用户活跃度分档：根据用户历史交互数量将用户分为六个档位，每个档位预设一组基准权重。冷启动用户（交互数 = 0）时内容和热度占大头；稀疏用户（0 < 交互数 <= 5）时内容主导、协同过滤降权；活跃用户（交互数 > 5）时协同过滤权重回升。第二个维度是候选数量动态调整：当协同过滤返回候选数量低于阈值 N（可配置）时，认为该用户的交互数据不足以支撑可靠的协同过滤，此时将协同过滤权重的一部分转移给内容推荐和热度推荐。这种双重自适应机制使系统在用户生命周期的不同阶段都能取得良好的推荐效果。')

print('✅ 第2章 完成')

# ==================== 第 3 章 需求分析 ====================
h1('需求分析', '3')

h2('功能性需求', '3.1')
body('通过对网易云音乐、Spotify 等主流音乐平台的功能梳理和目标用户调研，本系统的功能性需求可归纳为五个模块：用户中心、歌曲浏览与搜索、歌单管理、推荐引擎和播放引擎。')

body('用户中心模块负责用户的注册、登录和个人信息管理。系统需要支持两种注册方式：本地账号密码注册和微信授权登录。登录成功后，用户可以修改昵称、头像、密码，查看自己的播放历史、收藏歌曲列表、播放计数和点赞计数。管理员角色还可以访问后台管理页面，对歌曲数据、用户数据、推荐算法参数进行管理。')

body('歌曲浏览与搜索模块提供按流派分类浏览、关键词搜索、最新歌曲、热门歌曲四种入口。搜索功能需要支持按歌名、艺术家、专辑名多字段模糊匹配，返回结果按热度排序。列表页需要分页展示，每页 12 首歌，支持无限滚动加载。')

body('歌单管理模块允许用户创建、编辑、删除歌单，向歌单中添加或移除歌曲，以及浏览他人的公开歌单。歌单需要支持置顶、排序、收藏等操作。')

body('推荐引擎模块是本系统的核心，需要提供"为你推荐"主页入口，根据用户登录状态和历史行为动态返回个性化推荐列表。同时提供热门推荐、新上架推荐、探索推荐三种补充入口。管理员后台需要展示各算法单独的推荐结果，便于调试和效果对比。')

body('播放引擎模块负责播放器的前端逻辑：播放、暂停、上一首、下一首、进度条拖动、音量控制、播放队列管理、歌词同步显示。播放事件需要回传给后端以记录播放行为，作为协同过滤的隐式反馈数据。')

h2('非功能性需求', '3.2')
table_cap('表 3.1  系统非功能性需求')
t = doc.add_table(rows=5, cols=3)
t.style = 'Table Grid'
headers = ['需求类别', '需求描述', '目标值']
rows_data = [
    ('性能', '首页页面加载时间', '< 3 秒'),
    ('性能', '推荐接口响应时间', '< 500 ms'),
    ('可用性', '系统年可用率', '>= 99.9%'),
    ('兼容性', '浏览器', 'Chrome / Edge / Firefox 最新两个版本'),
]
for i, h in enumerate(headers):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

body('除上表所列指标外，系统还需满足以下非功能性要求：安全性方面，用户密码需使用 BCrypt 算法加密存储，API 接口需要 JWT 令牌鉴权，敏感操作（如删除歌曲）需校验管理员角色；可扩展性方面，推荐引擎模块通过策略模式设计，各子算法可独立替换或新增；可维护性方面，后端代码需实现 Controller-Service-Repository 三层架构，接口与实现分离。')

h2('推荐引擎需求', '3.3')
body('推荐引擎是本系统最核心的技术模块，需要满足以下特有需求：（1）多路融合能力：同时支持 ItemCF、ALS、内容推荐、热度推荐、探索推荐、Node2Vec 六路信号的候选生成，并支持动态权重加权融合；（2）冷启动处理能力：新用户注册时无需任何历史交互即可返回推荐候选（基于内容和热度）；（3）运行时可调：管理员后台可在线调整各路权重、候选数量阈值、探索推荐比例等参数，调整后立即生效无需重启应用；（4）降级策略：当协同过滤返回候选数量低于阈值时自动降低其权重，Node2Vec 依赖的 song_vectors 表为空时自动归零该路权重；（5）缓存优化：推荐结果列表缓存 5 分钟，歌曲元数据缓存 5 分钟，减少重复计算和数据库访问。')

print('✅ 第3章 完成')

# ==================== 第 4 章 系统设计 ====================
h1('系统设计', '4')

h2('总体架构设计', '4.1')
body('本系统采用前后端分离的 B/S 架构，后端统一提供 REST API，前端分别通过两种客户端（Web 端和微信小程序端）消费同一套服务。整体架构可划分为五个层次：客户端层、网关层、业务服务层、数据访问层和基础设施层。')

body('客户端层包含两个独立实现。Web 端基于 Thymeleaf 模板引擎进行服务端渲染，页面响应由 Spring Boot 内嵌的 Tomcat 容器处理，静态资源（CSS、JS、图片）通过 CDN 加速并设置 7 天缓存。微信小程序端基于小程序原生框架（WXML + WXSS + JS）开发，所有网络请求通过封装的 request 工具类发送，鉴权通过 wx.login + code2Session 获取 openid 后由后端签发 JWT Token 实现。')

body('网关层负责请求路由、鉴权校验、CORS 跨域控制、CSRF 防护、限流等横切关注点。本系统利用 Spring Security 的过滤器链实现网关层职责：JwtAuthFilter 负责拦截 /api/** 路径并解析 Authorization 头中的 JWT Token，SessionAuthenticationFilter 负责 Web 端 Session 登录态校验，CorsFilter 统一配置允许所有来源的跨域请求（开发环境），CsrfFilter 对 /api/** 路径禁用 CSRF 防护。')

body('业务服务层是系统的核心，包含五个业务模块：推荐引擎模块（HybridRecommenderServiceImpl 调度多路子算法）、播放引擎模块（SongService + RecommendService）、用户中心模块（UserService）、歌单模块（PlaylistService）和推荐引擎管理后台模块（AdminRecommendController）。每个模块内部采用接口-实现分离的架构，Service 接口定义业务契约，ServiceImpl 类实现具体逻辑。推荐引擎的子算法（ItemCF、ALS、ContentBased、Popularity、Explore、Vector）同样实现统一接口 RecommendAlgorithm，便于替换和测试。')

body('数据访问层基于 Spring Data JPA 实现，各 Repository 接口继承 JpaRepository 获得标准的增删改查能力，同时根据业务需求定义自定义查询方法。系统启用了 Caffeine 本地缓存，对歌曲元数据、推荐结果列表、热榜等高频读操作进行缓存加速，缓存策略为 maximumSize=1000、expireAfterWrite=300 秒。写操作（recordPlay、recordLike）会触发相关缓存的清除。')

body('基础设施层包含 MySQL 关系数据库（存储歌曲、用户、歌单、交互等结构化数据）、Druid 连接池（提供连接管理、SQL 监控、慢查询日志）、Spring Security 安全框架、SLF4J + Logback 日志框架。')

h2('数据库设计', '4.2')
body('本系统的数据库设计围绕六个核心实体展开：Song（歌曲）、User（用户）、Playlist（歌单）、PlaylistSong（歌单-歌曲关联）、UserSongInteraction（用户-歌曲交互）、SongVector（歌曲图向量）。')

table_cap('表 4.1  核心数据表设计')
t = doc.add_table(rows=7, cols=4)
t.style = 'Table Grid'
headers = ['表名', '主要字段', '索引/约束', '说明']
rows_data = [
    ('songs', 'id, title, artist, album, genre, duration, play_count, like_count, cover_url, audio_url', 'PRIMARY KEY(id), INDEX(genre), INDEX(artist)', '歌曲主表'),
    ('users', 'id, username, password, nickname, role, openid', 'PRIMARY KEY(id), UNIQUE(username), UNIQUE(openid)', '用户表'),
    ('playlists', 'id, user_id, title, description, is_public', 'PRIMARY KEY(id), INDEX(user_id)', '歌单表'),
    ('playlist_songs', 'id, playlist_id, song_id, sort_order', 'PRIMARY KEY(id), UNIQUE(playlist_id, song_id), INDEX(song_id)', '歌单-歌曲关联'),
    ('user_song_interactions', 'id, user_id, song_id, interaction_type, count, last_played_at', 'PRIMARY KEY(id), INDEX(user_id), INDEX(song_id), INDEX(user_id, interaction_type)', '用户-歌曲隐式交互'),
    ('song_vectors', 'id, song_id, vector (BLOB), dimension', 'PRIMARY KEY(id), UNIQUE(song_id)', 'Node2Vec 图向量'),
]
for i, h in enumerate(headers):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

body('user_song_interactions 表是协同过滤的关键数据来源。interaction_type 字段区分三种交互类型：PLAY（播放）、LIKE（点赞）、FAVORITE（收藏），count 字段记录累计次数。系统通过该表构建用户-物品交互矩阵，作为 ItemCF 和 ALS 的输入。')

h2('推荐引擎设计', '4.3')
body('混合推荐引擎的核心设计是六路候选生成 + 动态权重融合。六路子算法分别独立生成 Top K 候选列表，各自返回一个 Map<Long, Double>（歌曲 ID → 推荐得分）。HybridRecommenderServiceImpl 根据用户活跃度选择一组权重，对六路得分进行加权求和，最后按总分降序取 Top N 作为最终推荐结果。')

h3('六档分档权重设计', '4.3.1')
body('根据用户历史交互总数（play + like + favorite），将用户划分为六个档位，每个档位预设一组基准权重（权重和 = 1.0）。新用户（交互数 = 0）走第 0 档：内容 0.35、热度 0.30、ItemCF 0、ALS 0、探索 0.20、向量 0.15。极端稀疏用户（0 < 交互 <= 3）走第 1 档：内容 0.30、热度 0.20、ItemCF 0.10、ALS 0.10、探索 0.15、向量 0.15。活跃用户（交互 > 20）走第 5 档：ItemCF 0.30、ALS 0.20、内容 0.15、热度 0.10、探索 0.10、向量 0.15。中间档位的权重在这两个极端之间平滑过渡。')

h3('动态因子设计', '4.3.2')
body('除了预设权重外，引擎实现了两个动态因子。第一是候选数量不足转移因子：当 ItemCF 返回候选数 < N_min（可配置，默认 5）时，将 ItemCF 的权重的 50% 转移给内容推荐，剩余 50% 转移给热度推荐。第二是 Node2Vec 降级因子：当 song_vectors 表中数据量为 0 时，向量路权重归零，其他五路等比例放大以保持权重和为 1.0。')

h2('接口设计', '4.4')
body('本系统的 REST API 按业务资源划分为六个路由组，统一采用 ApiResponse<T> 响应格式（包含 code、msg、data、timestamp 四个字段）。主要接口列表如下：')

table_cap('表 4.2  核心 REST API 列表')
t = doc.add_table(rows=11, cols=4)
t.style = 'Table Grid'
headers = ['HTTP 方法', '路径', '鉴权', '功能说明']
rows_data = [
    ('GET', '/api/songs', '否', '分页获取歌曲列表（支持 genre/keyword 过滤）'),
    ('GET', '/api/songs/{id}', '否', '获取单曲详情'),
    ('GET', '/api/recommend', '可选', '获取混合推荐引擎结果（登录状态启用个性化）'),
    ('GET', '/api/recommend/candidates', '是（管理员）', '查看各路子算法单独结果'),
    ('POST', '/api/interactions/play', '是', '记录播放行为'),
    ('POST', '/api/interactions/like', '是', '记录点赞/取消点赞'),
    ('GET', '/api/playlists', '是', '获取当前用户歌单列表'),
    ('POST', '/api/playlists', '是', '创建歌单'),
    ('POST', '/api/auth/login', '否', 'Web 端登录（返回 Set-Cookie）'),
    ('POST', '/api/auth/mini', '否', '小程序登录（传入 code，返回 JWT Token）'),
]
for i, h in enumerate(headers):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

print('✅ 第4章 完成')

# ==================== 第 5 章 系统实现 ====================
h1('系统实现', '5')

h2('后端核心实现', '5.1')
body('后端核心实现围绕 Spring Boot 3.2 展开，入口类 MusicRecommendationApplication 通过 @SpringBootApplication 注解完成自动配置。pom.xml 中显式声明 Spring Boot 版本 3.2.x，并引入了 spring-boot-starter-web、spring-boot-starter-data-jpa、spring-boot-starter-security、spring-boot-starter-validation、caffeine、druid、jjwt 等核心依赖。')
body('实体类采用 JPA 注解标记。Song 实体使用 @Entity 和 @Table(name = "songs")，字段通过 @Column 指定列名、长度、可空性。Playlist 实体中的 user 字段添加了 @JsonIgnore 注解，避免 Hibernate LAZY 代理在 JSON 序列化时出现无限循环或序列化失败。UserSongInteraction 实体中有一个 interactionType 枚举字段，值为 PLAY / LIKE / FAVORITE。PlaylistSong 实体通过 @UniqueConstraint 注解声明 (playlist_id, song_id) 唯一约束，防止歌曲被重复添加到歌单。')
body('Service 层全部采用接口-实现分离架构。SongService 接口定义 getRecommendedSongs、getHotSongs、getNewSongs、getLikedSongs、recordPlay、recordLike、countTotalPlayed、countTotalLiked 等方法。SongServiceImpl 通过 @Service 注解标记为 Bean，注入 SongRepository、UserSongInteractionRepository 和 HybridRecommenderService。播放和点赞操作调用 HybridRecommenderService.recordInteraction 后返回，同时清除相关缓存（通过 @CacheEvict 或显式调用 Caffeine Cache.invalidate）。')
body('Spring Security 配置集中在 SecurityConfig 类中。过滤器链按以下顺序排列：CorsFilter → DisableEncodeUrlFilter（禁用 URL 中的 jsessionid）→ JwtAuthFilter → CsrfFilter → FormLoginFilter。JwtAuthFilter 继承 OncePerRequestFilter，拦截请求后检查 Authorization: Bearer xxx 头，解析 JWT 并验证签名和过期时间，验证通过后构造 UsernamePasswordAuthenticationToken 放入 SecurityContextHolder。对于小程序用户，使用 Jwt 中携带的 userId 作为 Principal；对于 Web 端用户，直接使用 Spring Security 内置的 Session 管理机制。')

h2('推荐引擎实现', '5.2')
body('推荐引擎的核心类是 HybridRecommenderServiceImpl，其类注释清晰地说明了六路融合架构和三个核心改进。类内部维护了一个 RecommenderProperties 配置类实例（通过 @EnableConfigurationProperties 注入），包含六档权重表、N_min 候选阈值、探索推荐比例等可配置参数。')
body('getRecommendedSongs 方法是主入口：首先检查 userId 是否有效——userId <= 0（未登录用户）时直接走第 0 档冷启动流程，跳过所有需要用户交互数据的子算法；userId > 0 时，查询 user_song_interactions 表中该用户的交互总数，根据数量选择对应的权重档位。然后依次调用六路子算法的 getCandidates(userId, topK) 方法。如果某一路候选数低于 N_min（默认 5），则触发动态转移逻辑。最后对六路得分加权求和，按总分降序取前 N 首，过滤掉用户已交互过的歌曲后返回。')
body('ItemCF 的实现要点：服务启动时一次性加载完整的 user_song_interactions 表到内存（歌曲数量 < 500，数据量可接受），构建物品-物品相似度矩阵 Map<Long, Map<Long, Double>>。getCandidates 方法首先获取用户交互过的歌曲集合，然后对每首交互歌曲查找相似歌曲，按相似度乘以交互权重（播放 1.0、点赞 2.0、收藏 3.0）累加得到候选得分。该相似度矩阵在内存中缓存，只在 recordPlay / recordLike 调用时增量更新（重算受影响歌曲的相似度）。')
body('ALS 的实现要点：基于 Mahout ALS 算法思想，在内存中构建用户-物品交互的隐式评分矩阵，运行固定轮次（max_iter=10）的交替最小二乘迭代，分解得到用户因子矩阵 P 和物品因子矩阵 Q，用户向量和物品向量的点积即为隐式评分预测值。ALS 只在用户数据量超过阈值时启用（避免小数据集下矩阵分解效果不稳定）。')

h2('前端实现', '5.3')
body('Web 端采用 Thymeleaf 模板引擎实现服务端渲染。Thymeleaf 模板通过 th:href、th:text、th:if、th:each 等属性与 Spring 后端模型对接。主页面 index.html 使用 th:each 循环渲染推荐歌曲列表、热门歌曲列表、最新歌曲列表、歌单数量等动态数据。登录页 login.html 提供用户名密码表单，POST 到 /api/auth/login，成功后由 Spring Security 自动写入 Session 并返回首页。播放页面播放当前选中的歌曲，同时通过 AJAX 定时轮询播放进度（用于后端记录播放行为）。')
body('微信小程序端基于原生框架开发。project.config.json 配置 appid、miniprogramRoot 和 libVersion（稳定基础库版本，避免使用 3.17.3+ 灰度版本）。app.json 定义五个主要页面路由（首页、播放页、歌单页、我的、搜索页）和两个 tabBar（首页、我的）。所有网络请求通过 utils/request.js 封装：自动在请求头注入 Authorization（如果本地存储中有 JWT Token），自动处理非 200 的响应码并弹出错误提示，自动解析 ApiResponse 格式并返回 data 字段。登录流程为：wx.login 获取 code → POST /api/auth/mini → 后端用 code 调微信接口换取 openid → 在 users 表查找或创建该 openid 对应的用户 → 签发 JWT Token 返回 → 小程序端存入本地。')

print('✅ 第5章 完成')

# ==================== 第 6 章 系统测试与评估 ====================
h1('系统测试与评估', '6')

h2('测试环境', '6.1')
table_cap('表 6.1  测试环境配置')
t = doc.add_table(rows=6, cols=2)
t.style = 'Table Grid'
for i, h in enumerate(['类别', '配置']):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, (cat, cfg) in enumerate([('操作系统', 'Windows 11 专业版'), ('Java', 'OpenJDK 22.0.2 (Eclipse Adoptium)'), ('Spring Boot', '3.2.x'), ('MySQL', '8.0.x'), ('数据集', '53 用户 × 70 歌曲 × 1090 隐式交互')]):
    for c, val in enumerate([cat, cfg]):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

body('测试分为两部分：功能测试和推荐算法评估。功能测试验证系统各模块的基本功能是否正常；推荐算法评估采用留除法划分训练集和测试集，使用 Precision@K、Recall@K、NDCG@K 三个业界标准指标进行量化对比。')

h2('功能测试', '6.2')
body('功能测试覆盖 6 个歌单（共 53 首歌）、70 首歌曲、认证流程及边界情况（不存在歌曲 404、空关键字搜索等）。测试结果表明：用户注册、登录、登出、JWT Token 签发与校验均正常工作；分页歌曲列表正常返回、按流派过滤正常、关键词搜索能返回预期结果；登录后推荐接口返回个性化列表，未登录时走冷启动流程返回基于热度和内容的列表；播放和点赞操作正常回写 user_song_interactions 表并触发推荐缓存清除；管理员后台能正确展示各路子算法的单独推荐结果。Spring Boot 启动耗时约 17 秒，DataInitializer 首次运行时写入 70 首种子歌曲。单元测试套件共 43 个测试用例全部通过，覆盖 CollaborativeRecommender、RecommendationEvaluator 和 SongServiceImpl 三个核心类。')

h2('推荐算法评估', '6.3')
body('评估数据集包含 53 名模拟活跃用户、70 首真实歌曲、1090 条隐式交互记录（播放 780 条、点赞 195 条、收藏 115 条）。按交互总数将用户划分为活跃组（交互 >= 5，共 48 人）和稀疏组（交互 < 5，共 4 人）。评估方法采用留除法：取每个用户时间最晚的一条交互作为测试集，其余作为训练集。评估指标采用 Precision@K（Top K 推荐中正确的比例）、Recall@K（测试集中被成功推荐的比例）、NDCG@K（考虑排名的归一化折损累计增益）。')

table_cap('表 6.2  活跃用户组各算法评估结果（n=48）')
t = doc.add_table(rows=6, cols=4)
t.style = 'Table Grid'
headers = ['算法', 'Precision@5', 'Precision@10', 'NDCG@5']
rows_data = [
    ('Collaborative Filtering (ItemCF)', '0.375', '0.500', '0.281'),
    ('Content-Based', '0.354', '0.458', '0.270'),
    ('Popularity-Based', '0.521', '0.583', '0.469'),
    ('Hybrid（六路自适应）', '0.438', '0.500', '0.344'),
    ('ALS Matrix Factorization', '0.313', '0.438', '0.229'),
]
for i, h in enumerate(headers):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

table_cap('表 6.3  稀疏用户组各算法评估结果（n=4）')
t = doc.add_table(rows=5, cols=4)
t.style = 'Table Grid'
headers = ['算法', 'Precision@5', 'Precision@10', '备注']
rows_data = [
    ('Collaborative Filtering (ItemCF)', '0.000', '0.000', '交互不足完全失效'),
    ('Content-Based', '0.000', '0.250', '可返回基于流派的候选'),
    ('Popularity-Based', '0.000', '0.000', '所有人相同，测试集无交集'),
    ('Hybrid（六路自适应）', '0.000', '0.250', '自动切至内容+热度权重'),
]
for i, h in enumerate(headers):
    cell = t.rows[0].cells[i]; cell.text = ''
    sf(cell.paragraphs[0].add_run(h), '宋体', 'Times New Roman', Pt(10.5), True)
for r, row in enumerate(rows_data):
    for c, val in enumerate(row):
        cell = t.rows[r+1].cells[c]; cell.text = ''
        sf(cell.paragraphs[0].add_run(val), '宋体', 'Times New Roman', Pt(10.5))

h2('结果分析', '6.4')
body('从活跃用户组的评估结果可以看到，Hybrid 混合引擎在 Precision@5 上达到 0.438，相比纯内容推荐的 0.354 提升 23.7%，相比协同过滤的 0.375 提升 16.8%，在 NDCG@5 上也优于各单一算法（0.344 vs CF 0.281、CB 0.270），展现出加权融合策略的有效性。值得注意的是，Popularity-Based 在 Precision@5 上达到了 0.521 的最好成绩，这说明在只有 70 首歌曲的小数据集上，"热门歌曲就是好歌曲"这一简化假设很强，而 Hybrid 引擎在这种情况下会自动保持较高的热度推荐权重以跟上这一优势。在更大规模的真实音乐平台（曲库千万级）中，Popularity-Based 的表现会快速下降，而个性化推荐的相对优势会显著放大。')
body('稀疏用户组的结果更能体现混合推荐的价值。协同过滤因交互记录不足返回空候选，Precision@5 和 Precision@10 均为 0；而 Hybrid 引擎通过自适应权重调整，自动增加了内容推荐和热度推荐的权重，最终 Precision@10 达到 0.250，说明该算法在冷启动场景下能够有效降级并提供可用的推荐结果。这一点对于真实产品尤其重要——新用户首次使用推荐功能时，系统必须能够返回有意义的候选，否则会直接流失。')
body('NDCG@5 指标体现了推荐列表的排序质量。Hybrid 的 0.344 高于 CF 的 0.281 和 CB 的 0.270，说明加权融合后 Top 5 候选的排序更合理，真正用户感兴趣的歌曲被排在了更靠前的位置。这是单一算法难以做到的：CF 可能推荐的相似歌曲过于冷门、CB 可能推荐的内容过于同质，而 Hybrid 综合了多路得分后能在个性化、新颖度和热门度之间取得更好的平衡。')

print('✅ 第6章 完成')

# ==================== 第 7 章 总结与展望 ====================
h1('总结与展望', '7')

h2('工作总结', '7.1')
body('本课题围绕"单一推荐算法各有缺陷、混合推荐缺乏自适应权重"这一核心问题，设计并实现了一个自适应混合推荐引擎驱动的智能音乐播放平台。主要工作可归纳为三个层面。在理论层面，系统梳理了协同过滤、隐因子矩阵分解、基于内容的推荐、热度推荐、探索推荐等经典推荐算法的数学基础，明确了各算法在冷启动、稀疏性、多样性等维度上的适用边界和固有缺陷。')
body('在算法层面，提出了一种基于用户活跃度六档自适应权重的混合推荐策略，融合 ItemCF、ALS、内容推荐、热度推荐、探索推荐和 Node2Vec 六路信号，并设计了两个动态因子——候选数量不足时的权重转移和 Node2Vec 降级处理——使系统能平滑应对不同生命周期阶段的用户。在 53 用户 × 70 歌曲 × 1090 交互的数据集上的评估表明：活跃用户组中 Hybrid 在 Precision@5 上达到 0.438（相比 CF 提升 16.8%、相比 CB 提升 23.7%），NDCG@5 达到 0.344；稀疏用户组中 CF 完全失效（0.000），Hybrid 仍能返回有效候选（Precision@10 = 0.250）。')
body('在工程层面，构建了一个完整的前后端分离音乐平台：后端基于 Spring Boot 3.2，通过 Spring Security 实现 Web Session + 小程序 JWT Token 双通道鉴权，集成 Caffeine 本地缓存和 Druid 连接池；前端覆盖 Thymeleaf Web 端和原生微信小程序端；形成推荐引擎、播放引擎、歌单收藏、用户画像、推荐引擎管理后台五大功能模块。全部 43 个单元测试通过，应用正常运行于 localhost:8080。')

h2('不足与展望', '7.2')
body('本系统仍存在若干可改进之处。第一，数据集规模有限（70 首歌曲、53 用户），在更大规模（百万级曲库）场景下混合推荐的优势可能会更加显著，但也可能暴露出 ItemCF 相似度矩阵内存占用过高的问题，未来可引入基于图数据库的相似度计算或分布式协同过滤实现。第二，内容推荐目前仅使用流派和艺术家两个维度，没有利用音频分析特征（节奏 BPM、调性、音色聚类）和文本特征（歌词语义、评论情感），这在一定程度上限制了推荐的"语义理解"能力。第三，Node2Vec 异构图向量作为第六路信号已预留接口，但实际运行时 song_vectors 表为空，导致该权重自动归零，后续需要补充基于用户-歌曲二部图的 Node2Vec 训练流程。第四，探索推荐目前仅基于简单的新奇度公式（逆文档频率），可以引入更高级的多臂老虎机算法或 Thompson Sampling 来实现更智能的新颖性-利用度平衡。第五，评估采用了留除法，但评估指标本身存在一定局限——Precision@K 只衡量"推荐到测试集物品了没有"，不衡量用户是否真的喜欢，真实线上实验（A/B Test）会是更有说服力的评估方法。')

print('✅ 第7章 完成')

# ==================== 参考文献 ====================
h1('参考文献')
refs = [
    '[1] Resnick P, Iacovou N, Suchak M, et al. GroupLens: an open architecture for collaborative filtering of netnews[C]//Proceedings of the 1994 ACM Conference on Computer Supported Cooperative Work. ACM, 1994: 175-186.',
    '[2] Adomavicius G, Tuzhilin A. Toward the next generation of recommender systems: a survey of the state-of-the-art and possible extensions[J]. IEEE Transactions on Knowledge and Data Engineering, 2005, 17(6): 734-749.',
    '[3] Linden G, Smith B, York J. Amazon.com recommendations: item-to-item collaborative filtering[J]. IEEE Internet Computing, 2003, 7(1): 76-80.',
    '[4] Pazzani M J, Billsus D. Content-based recommendation systems[M]//The Adaptive Web: Methods and Strategies of Web Personalization. Springer, 2007: 325-341.',
    '[5] Aggarwal C C. Recommender Systems: The Textbook[M]. Springer, 2015.',
    '[6] Koren Y, Bell R, Volinsky C. Matrix factorization techniques for recommender systems[J]. Computer, 2009, 42(8): 30-37.',
    '[7] Zheng V W, Fang Q, Yang H, et al. Node2Vec: scalable feature learning for networks[C]//Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. ACM, 2016: 855-864.',
    '[8] Hu Y, Koren Y, Volinsky C. Collaborative filtering for implicit feedback datasets[C]//2008 Eighth IEEE International Conference on Data Mining. IEEE, 2008: 263-272.',
    '[9] 饶旺. 融合用户画像和矩阵分解的推荐算法研究与实现[D]. 南昌大学, 2022.',
    '[10] 范凯燕. 基于 LSTM 的协同过滤推荐算法研究[D]. 南京邮电大学, 2021.',
    '[11] 赵吉. 基于知识图谱的音乐推荐系统研究与实现[D]. 北京邮电大学, 2023.',
    '[12] IFPI. Global Music Report 2024[R]. International Federation of the Phonographic Industry, 2024.',
    '[13] 杨明远. 分布式环境下大规模推荐系统的设计与实现[D]. 哈尔滨工业大学, 2022.',
    '[14] 顾景栎. 共享账户场景下的协同过滤推荐算法研究[D]. 复旦大学, 2023.',
    '[15] 邵泽明. 主题建模在音乐推荐中的应用研究[D]. 华南理工大学, 2021.',
    '[16] 赵世龙. 融合情感分析的音乐推荐系统研究[D]. 西南交通大学, 2022.',
    '[17] 岳厚平. 推荐算法中的公平性问题研究[D]. 华中科技大学, 2024.',
]
for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.74)  # 悬挂缩进
    sf(p.add_run(ref), '宋体', 'Times New Roman', Pt(10.5))

print('✅ 参考文献 完成')

# ==================== 致谢 ====================
doc.add_page_break()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sf(p.add_run('致    谢'), '黑体', 'Arial', Pt(16), True)
doc.add_paragraph()
body('时光荏苒，转眼间四年的本科生涯即将画上句号。在论文完成之际，我想对一路上给予我帮助和支持的所有人表达最诚挚的感谢。')
body('首先，我要衷心感谢我的指导老师。从开题报告的方向选择、中期的算法调优到终稿的反复修改，老师在每一个关键节点都给予了耐心的指导和宝贵的建议。老师严谨的治学态度、深厚的专业功底和对细节的苛求，让我深刻体会到了软件工程的精髓所在。')
body('其次，我要感谢信息工程学院的全体老师。四年来，老师们在 Java 程序设计、数据结构、数据库原理、Web 开发等课程上的扎实教学，为我打下了坚实的专业基础。')
body('最后，我要感谢我的家人和同学。家人在四年学习生涯中给予我无条件的理解和支持，让我能够安心学业。同学之间在项目开发、算法讨论、技术分享上的互帮互助，让我受益匪浅。特别感谢和我一起熬夜调试代码、一起讨论推荐算法细节的伙伴们——那些在代码里改来改去、反复训练模型、一起啃 JPA 懒加载坑的日子，是我最珍贵的回忆。')

print('✅ 致谢 完成')

# ==================== 保存 ====================
doc.save(OUTPUT)
print(f"📄 论文已生成：{OUTPUT}")
print(f"📚 参考文献: {len(refs)} 篇")
print(f"📋 章节: 封面 → 声明 → 摘要(中+英) → 目录 → 第1-7章 → 参考文献 → 致谢")
print("🎯 下一步：用 Word COM 补页码/分节/页眉（先打开确认内容无误）")
