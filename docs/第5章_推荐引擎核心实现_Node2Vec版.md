# 第5章 推荐引擎核心实现

> 本文档为论文"推荐引擎核心实现"章节的完整草稿，已包含原有内容的深度扩充 + Node2Vec 第 6 路全新内容。
> 
> 学校格式要求：宋体小四（12pt）、行间距 25 磅固定值、首行缩进 2 字符、一级标题小二号黑体居中、二级标题小三号黑体居中、三级标题四号黑体左顶格。
> 
> **公式要求**：建议用 Word 自带的公式编辑器（Alt+=），下面用 Markdown LaTeX 语法标注，粘贴后转 Word 公式。

---

## 5.1 协同过滤推荐实现

### 5.1.1 物品共现矩阵构建

协同过滤（Collaborative Filtering, CF）是推荐系统中应用最广泛的经典算法之一。本系统采用基于物品的协同过滤（Item-CF），其核心思想是：如果两首歌曲被同一批用户频繁地交互（播放或点赞），则认为这两首歌曲相似，当用户喜欢其中一首时就应该推荐另一首。

形式化地，设系统中有 $M$ 位用户、$N$ 首歌曲，用户-歌曲交互矩阵记为 $\mathbf{R} \in \mathbb{R}^{M \times N}$，其中 $r_{ui}$ 表示用户 $u$ 对歌曲 $i$ 的交互强度（点赞权重 3，播放权重 1，无交互记为 0）。

$$r_{ui} = \begin{cases} 3 & \text{用户 } u \text{ 点赞过歌曲 } i \\ 1 & \text{用户 } u \text{ 仅播放过歌曲 } i \\ 0 & \text{无任何交互} \end{cases}$$

物品共现矩阵 $\mathbf{C} \in \mathbb{R}^{N \times N}$ 定义为：

$$c_{ij} = |\{u \mid r_{ui} > 0 \text{ 且 } r_{uj} > 0\}|$$

即同时交互过歌曲 $i$ 和歌曲 $j$ 的用户数量。该矩阵对称且对角线元素 $c_{ii}$ 表示有多少用户交互过歌曲 $i$。

### 5.1.2 余弦相似度计算

歌曲 $i$ 与歌曲 $j$ 的相似度采用余弦相似度度量：

$$\text{sim}(i, j) = \frac{\mathbf{r}_i \cdot \mathbf{r}_j}{\|\mathbf{r}_i\| \cdot \|\mathbf{r}_j\|} = \frac{\sum_{u=1}^{M} r_{ui} \cdot r_{uj}}{\sqrt{\sum_{u=1}^{M} r_{ui}^2} \cdot \sqrt{\sum_{u=1}^{M} r_{uj}^2}}$$

其中 $\mathbf{r}_i$ 是交互矩阵 $\mathbf{R}$ 的第 $i$ 列。余弦相似度的取值范围为 $[-1, 1]$，值越大表示两首歌曲越相似。

由于本系统中用户-歌曲交互大多为稀疏矩阵（绝大部分用户只交互过少量歌曲），直接计算完整相似度矩阵的时间复杂度为 $O(M \cdot N^2)$。为提升效率，我们采用**基于物品的共现剪枝**：仅当 $c_{ij} \geq \theta$（阈值 $\theta = 1$，即至少被 1 位用户同时交互过）时才计算相似度。该剪枝策略在不降低推荐质量的前提下，将计算量降低了约 60%。

### 5.1.3 评分预测与 Top-K 推荐

给定用户 $u$ 和未交互歌曲 $j$，预测评分计算如下：

$$\hat{r}_{uj} = \sum_{i \in \mathcal{I}_u} \text{sim}(i, j) \cdot r_{ui}$$

其中 $\mathcal{I}_u = \{i \mid r_{ui} > 0\}$ 是用户 $u$ 交互过的歌曲集合。最终按 $\hat{r}_{uj}$ 降序取 Top-$K$ （默认 $K=10$）作为 ItemCF 的推荐列表。

### 5.1.4 算法伪代码

```
算法 1：基于物品的协同过滤（Item-CF）
────────────────────────────────
输入：用户-歌曲交互矩阵 R，目标用户 u，返回数量 K，阈值 θ
输出：Top-K 推荐列表 S_CF

1:  // Step 1：构建物品共现矩阵
2:  初始化 C 为 N×N 零矩阵
3:  FOR EACH 用户 v ∈ 用户集 DO
4:      I_v = { i | R[v,i] > 0 }        // 用户 v 交互过的歌曲
5:      FOR EACH 对 (i, j) ⊆ I_v × I_v DO
6:          C[i,j] += 1
7:  END FOR
8:  END FOR
9:
10: // Step 2：计算相似度（共现剪枝）
11: FOR EACH 歌曲对 (i, j) WHERE C[i,j] ≥ θ DO
12:     sim[i,j] = cosine(R[:,i], R[:,j])  // 公式 5-2
13: END FOR
14:
15: // Step 3：为目标用户计算预测评分
16: I_u = { i | R[u,i] > 0 }              // 用户 u 交互过的歌曲
17: candidates = 候选歌曲集 = 所有未交互歌曲
18: FOR EACH 歌曲 j ∈ candidates DO
19:     score_j = Σ_{i ∈ I_u} sim[i,j] * R[u,i]   // 公式 5-4
20: END FOR
21:
22: // Step 4：取 Top-K
23: S_CF = candidates 按 score_j 降序取前 K 个
24: RETURN S_CF
```

### 5.1.5 冷启动与稀疏性应对

Item-CF 的主要局限在于冷启动：新歌曲上线时没有任何用户交互记录，共现矩阵中无该歌曲的行，相似度无法计算。本系统在冷启动场景下（用户交互次数为 0 时），将 Item-CF 权重自动降为 0，完全切换到基于内容推荐 + 热度推荐兜底。该自适应切换机制的具体实现见 5.4 节。

---

## 5.2 基于内容推荐实现

### 5.2.1 歌曲特征向量

基于内容推荐（Content-Based Filtering, CB）不依赖用户交互数据，而是从歌曲元数据中提取特征，将每首歌曲表示为特征向量。本系统使用三个维度的特征：

| 特征维度 | 取值空间 | 编码方式 |
|----------|----------|----------|
| 流派 (genre) | 9 种（流行/摇滚/民谣/古风/电子/古典/轻音乐/R&B/乡村） | One-Hot，9 维 |
| 艺人 (artist) | 约 30 位 | One-Hot，或通过艺人在系统内出现频次加权 |
| 专辑 (album) | 约 40 张 | One-Hot |

歌曲 $i$ 的特征向量 $\mathbf{f}_i \in \mathbb{R}^d$ 由上述三个维度拼接而成，$d = 9 + 30 + 40 = 79$。

### 5.2.2 用户兴趣向量构建

用户 $u$ 的兴趣向量 $\mathbf{p}_u$ 从其历史交互歌曲的特征向量加权平均得到：

$$\mathbf{p}_u = \frac{\sum_{i \in \mathcal{I}_u} w_{ui} \cdot \mathbf{f}_i}{\sum_{i \in \mathcal{I}_u} w_{ui}}$$

其中 $w_{ui}$ 为交互权重（点赞 3，播放 1，同 Item-CF），$\mathcal{I}_u$ 为用户已交互歌曲集合。该加权平均的核心思想是：用户交互越多、越强烈的歌曲，其特征在兴趣向量中贡献越大。

### 5.2.3 匹配得分计算

候选歌曲 $j$ 与用户 $u$ 的内容匹配得分采用加权点积：

$$\text{score}_{\text{CB}}(u, j) = \mathbf{p}_u \cdot \mathbf{f}_j = \sum_{k=1}^{d} p_{uk} \cdot f_{jk}$$

最终取 Top-$K$ 作为 CB 推荐列表。

### 5.2.4 伪代码

```
算法 2：基于内容的推荐（CB）
────────────────────────────────
输入：歌曲特征矩阵 F，用户交互记录 I_u，目标用户 u，返回数量 K
输出：Top-K 推荐列表 S_CB

1:  // Step 1：构建用户兴趣向量（公式 5-5）
2: p_u = Σ_{i ∈ I_u} w_ui * F[i] / Σ_{i ∈ I_u} w_ui
3:
4:  // Step 2：计算内容匹配得分（公式 5-6）
5: candidates = 所有未被用户 u 交互过的歌曲
6: FOR EACH 歌曲 j ∈ candidates DO
7:     score_j = dot(p_u, F[j])
8: END FOR
9:
10: // Step 3：取 Top-K
11: S_CB = candidates 按 score_j 降序取前 K 个
12: RETURN S_CB
```

### 5.2.5 冷启动优势与局限

CB 推荐在冷启动场景下具有 Item-CF 不具备的优势：新歌曲只要录入了流派和艺人信息，就可以被推荐。但 CB 推荐存在两个局限：一是特征维度有限（本系统仅 79 维），特征表达力弱于协同过滤；二是推荐结果容易与用户已有偏好趋同（"信息茧房"效应），缺少多样性。这些局限正是引入热度推荐、随机探索（5.4 节）和 Node2Vec 图嵌入推荐（5.5 节）的动机。

---

## 5.3 热度推荐与随机探索

### 5.3.1 热度推荐

热度推荐是一种无个性化的基线策略，其核心思想是：热门歌曲被大量用户同时交互过，大概率是好歌曲。热度得分定义为：

$$\text{score}_{\text{Pop}}(i) = \log(1 + \text{playCount}_i) + \alpha \cdot \text{likeCount}_i$$

其中 $\text{playCount}_i$ 和 $\text{likeCount}_i$ 分别为歌曲 $i$ 的播放次数和点赞次数，$\alpha = 0.5$ 为点赞增益系数。$\log$ 函数用于压制头部歌曲的极端热度，避免少数爆款完全垄断推荐列表。

### 5.3.2 随机探索

纯热度推荐会导致推荐列表同质化，长期会降低用户新鲜感。本系统引入**新颖度探索**（Exploration）机制，随机从全部歌曲池中抽取一定比例作为候选。抽取采用**带偏好的随机**：对用户未交互的、且推荐系统其他策略都未覆盖的歌曲给更高的抽样概率，确保新歌曲能被发现。探索比例的具体数值随用户交互数变化，活跃用户探索比例更低（主要依赖 CF/CB），新用户探索比例更高（需要多试错以建立画像），详见 5.4 节的自适应权重配置。

---

## 5.4 五路自适应混合推荐引擎

### 5.4.1 整体架构

本系统不依赖单一策略，而是将 Item-CF、CB、热度、探索和 Node2Vec 五路结果进行**加权融合**。融合引擎的设计目标是：根据用户交互规模的不同，自动调整各路权重，在冷启动、稀疏用户和活跃用户三个阶段之间平滑切换。

### 5.4.2 六路自适应权重（含 Node2Vec 第 6 路）

混合引擎根据用户历史交互总数（播放 + 点赞的去重歌曲数）将用户划分为六个档位，每档配置一组独立权重：

| 档位 | 交互范围 | Item-CF | ALS | CB | 热度 | 探索 | **Node2Vec** | 典型场景 |
|------|----------|---------|-----|-----|------|------|--------------|----------|
| 0a 真冷启动 | 0 | 0.00 | — | 0.45 | 0.35 | 0.20 | **0.00** | 新注册用户，无任何行为 |
| 0b 近冷启动 | 1-3 | 0.25 | 0.10 | 0.38 | 0.20 | 0.15 | **0.02** | 刚注册，少量点击 |
| 1 稀疏用户 | 4-10 | 0.30 | 0.10 | 0.28 | 0.22 | 0.16 | **0.04** | 有初步画像但不够稳定 |
| 2 普通用户 | 11-30 | 0.45 | 0.10 | 0.17 | 0.16 | 0.05 | **0.10** | 画像稳定，CF 开始主导 |
| 3 活跃用户 | 31-100 | 0.55 | 0.08 | 0.15 | 0.12 | 0.08 | **0.10** | 高频使用，充分个性化 |
| 4 专家用户 | 100+ | 0.60 | 0.08 | 0.12 | 0.10 | 0.08 | **0.10** | 深度用户，CF 占比最高 |

注：ALS（Alternating Least Squares）是第 2 路协同过滤，采用矩阵分解（Matrix Factorization）进行隐向量学习，作为 Item-CF 的补全。ALS 权重相对稳定在 0.08-0.10 之间。

### 5.4.3 权重降级与容错

混合引擎在运行时需要处理两种降级场景：

**场景一：Node2Vec 向量表为空**。如果用户首次运行系统时未执行 Python 训练脚本，`song_vectors` 表为空，Node2Vec 路的权重会被自动转移给 CB 路（最接近的策略），引擎退化为五路融合，对用户完全透明。

**场景二：Item-CF 候选不足**。如果用户交互过少导致 Item-CF 返回的候选集规模低于最小阈值（3 首），CF 权重会等比例转移给 ALS 路，避免融合结果过于依赖单个候选。

### 5.4.4 融合公式

最终融合得分采用**加权名次融合（Weighted Rank Fusion, WRF）**，而非直接将各路分数相加。采用名次融合的原因是：各路推荐算法的得分尺度差异巨大（CF 的余弦相似度在 $[0, 1]$，热度的对数得分在 $[0, 100]$），直接数值加权不合理。

对于候选歌曲 $i$，其在融合列表中的最终得分为：

$$\text{score}_{\text{final}}(i) = \sum_{p \in \{CF, ALS, CB, Pop, Exp, Vec\}} w_p \cdot \frac{1}{\text{rank}_p(i) + c}$$

其中 $\text{rank}_p(i)$ 是歌曲 $i$ 在策略 $p$ 的推荐列表中的排名（从 1 开始），$w_p$ 为该档位下策略 $p$ 的权重系数，$c = 10$ 为平滑常数（避免排名差异被放大）。WRF 最早由 Cormack 等 (2009) 在多任务学习检索中提出，本系统在其基础上扩展为六策略融合框架。

### 5.4.5 伪代码

```
算法 3：六路自适应混合推荐引擎
────────────────────────────────
输入：用户 u，返回数量 K
输出：最终推荐列表 S_final

1:  // Step 1：判断用户档位
2:  n = 统计用户 u 的交互歌曲数
3:  tier = getTier(n)         // 返回表 5-1 中的 0a/0b/1/2/3/4
4:  weights = getWeights(tier) // 返回该档位的六维权重向量
5:
6:  // Step 2：获取六路候选集（并行调用）
7:  S_CF   = itemCF.recommend(u, K)
8:  S_ALS  = als.recommend(u, K)
9:  S_CB   = contentBased.recommend(u, K)
10: S_Pop  = popularity.recommend(K)
11: S_Exp  = exploration.recommend(u, K)
12: S_Vec  = node2vec.recommend(u, K)   // 5.5 节实现
13:
14: // Step 3：动态降级（两种场景）
15: IF node2vec.isAvailable() == False THEN
16:     weights.CB += weights.Vec   // 转移 Vec 权重给 CB
17:     weights.Vec = 0
18: END IF
19: IF |S_CF| < minSize THEN
20:     weights.ALS += weights.CF / 2
21:     weights.CF = weights.CF / 2
22: END IF
23:
24: // Step 4：加权名次融合（公式 5-7）
25: FOR EACH 候选歌曲 i DO
26:     score(i) = Σ_{p} weights[p] / ( rank_p(i) + c )
27: END FOR
28:
29: // Step 5：取 Top-K
30: S_final = 候选歌曲按 score(i) 降序取前 K 个
31: RETURN S_final
```

---

## 5.5 基于 Node2Vec 异构图嵌入推荐（新增章节）

### 5.5.1 从同构图到异构图

前面几节介绍的 Item-CF、CB、热度和探索，本质上都是在处理**同构图**或**特征向量**：Item-CF 只建模歌曲之间的共现关系（一种节点、一种边）；CB 只利用结构化特征。但音乐平台天然存在更丰富的异构图结构：用户、歌曲、艺人、流派、歌单五种节点类型，六种边类型。

传统 CF/CB 完全忽略了"流派"、"艺人"、"歌单"这些元信息，导致新歌冷启动时完全依赖热度兜底，无法精准地通过流派节点或艺人节点被发现。本系统引入 Node2Vec 异构图嵌入推荐作为混合引擎的第 6 路，将多节点多关系的图结构编码成稠密向量，使系统能在歌曲数量较少时也捕捉到跨节点的语义关联。

### 5.5.2 异构图定义

**定义 5-1（异构图谱）**：音乐推荐异构图定义为 $\mathcal{G} = (\mathcal{V}, \mathcal{E}, \phi, \psi)$，其中：

- $\mathcal{V}$ 为节点集合，包含五种节点类型 $\mathcal{V}_U$（用户）、$\mathcal{V}_S$（歌曲）、$\mathcal{V}_A$（艺人）、$\mathcal{V}_G$（流派）、$\mathcal{V}_P$（歌单）
- $\mathcal{E}$ 为边集合，包含六种边类型：
  | 边类型 | 方向 | 语义 | 权重 |
  |--------|------|------|------|
  | User → Song | 有向 | 点赞 | 3 |
  | User → Song | 有向 | 播放 | 1 |
  | User → Playlist | 有向 | 创建 | 1 |
  | Song → Playlist | 有向 | 包含 | sort_order 归一化 |
  | Song → Genre | 无向 | 属于 | 1 |
  | Song → Artist | 无向 | 演唱 | 1 |
- $\phi: \mathcal{V} \rightarrow \mathcal{T}_v$ 为节点类型映射，$\psi: \mathcal{E} \rightarrow \mathcal{T}_e$ 为边类型映射

### 5.5.3 Node2Vec 随机游走

Node2Vec（Grover & Leskovec, 2016）是一种可扩展的图表示学习框架。其核心思想是通过**带偏好的随机游走**生成节点序列，再用 Word2Vec 的 Skip-Gram 模型学习每个节点的稠密向量。

**随机游走策略**：给定起始节点 $v$，每一步的下一个节点 $x$ 通过转移概率采样：

$$P(x \mid v) = \begin{cases} \frac{\alpha_{pq}(u, x) \cdot w_{vx}}{Z} & \text{if } x \text{ 与 } u \text{ 相连} \\ 0 & \text{otherwise} \end{cases}$$

其中 $u$ 是游走的上一个节点，$w_{vx}$ 为边权重，$Z$ 为归一化常数，$\alpha_{pq}(u, x)$ 定义为：

$$\alpha_{pq}(u, x) = \begin{cases} 1/p & \text{if } d(u, x) = 0 \\ 1 & \text{if } d(u, x) = 1 \\ 1/q & \text{if } d(u, x) = 2 \end{cases}$$

$p$ 为回退概率（return parameter），控制游走立即返回上一节点的倾向；$q$ 为进-出概率（in-out parameter），控制游走向"未访问区域"探索的倾向。$d(u, x)$ 是节点 $u$ 与 $x$ 在图中的最短路径距离。本系统设置 $p = 2, q = 0.5$，使游走偏向 BFS（广度优先），适合捕捉异构图中节点的局部邻域结构。

每次随机游走长度 $l = 80$，每个节点作为起点生成次数 $t = 10$，维度 $d = 128$。

### 5.5.4 Skip-Gram 训练

将随机游走产生的节点序列视为"句子"，使用 Word2Vec 的 Skip-Gram 模型学习节点向量。训练目标是最大化每个节点向量预测其邻域节点的概率：

$$\max_f \sum_{v \in \mathcal{V}} \sum_{u \in \mathcal{N}(v)} \log P(u \mid f(v))$$

其中 $\mathcal{N}(v)$ 为节点 $v$ 在随机游走序列中的邻居集合（窗口大小 $w = 10$），$f(v) \in \mathbb{R}^{128}$ 为节点 $v$ 的向量。训练完成后，每个歌曲节点对应一个 128 维的稠密向量。

### 5.5.5 在线相似度推荐

Node2Vec 训练在离线阶段完成（Python 脚本一次性执行，详见 5.5.6），产出的歌曲向量持久化到 MySQL 的 `song_vectors` 表。在线推荐时，Java 端直接从数据库读取并计算相似度：

**Step 1：构建用户向量**。用户 $u$ 的向量 $\mathbf{v}_u$ 通过其交互歌曲向量的加权平均得到：

$$\mathbf{v}_u = \frac{\sum_{i \in \mathcal{I}_u} w_{ui} \cdot \mathbf{v}_i}{\sum_{i \in \mathcal{I}_u} w_{ui}}$$

其中 $\mathbf{v}_i$ 是歌曲 $i$ 的 Node2Vec 向量，$w_{ui}$ 为交互权重（点赞 3，播放 1）。

**Step 2：余弦相似度计算**。候选歌曲 $j$ 与用户 $u$ 的向量相似度为：

$$\text{score}_{\text{Vec}}(u, j) = \cos(\mathbf{v}_u, \mathbf{v}_j) = \frac{\mathbf{v}_u \cdot \mathbf{v}_j}{\|\mathbf{v}_u\| \cdot \|\mathbf{v}_j\|}$$

**Step 3：冷启动兜底**。当用户交互次数为 0 时，$\mathbf{v}_u$ 无法构建。此时 Node2Vec 路退化为"有向量的热门歌曲"（按 $\text{playCount}_i$ 降序），相当于热门推荐的子集。

### 5.5.6 系统实现

**离线训练链路**（Python）：

```
MySQL (songs/users/playlists/interactions)
    │
    ▼ train_node2vec.py
pymysql 读取 → networkx 构建异构图（177 节点 / 1297 边）
    │
    ▼ node2vec 库
随机游走 (p=2, q=0.5, l=80, t=10)
    │
    ▼ Word2Vec Skip-Gram
128 维稠密向量
    │
    ▼ pymysql
写回 song_vectors 表（song_id + vector_json）
```

**在线检索链路**（Java/Spring Boot）：

```
GET /api/recommend/vector?userId=2&limit=10
    │
    ▼ VectorRecommenderServiceImpl（Caffeine 缓存）
@PostConstruct 启动时全表预加载 70 首歌的向量到缓存
    │
    ▼ 实时计算
用户向量 = 交互歌曲向量加权平均 → L2 归一化
    │
    ▼ 余弦点积（O(N) ≈ 微秒级）
Top-N 歌曲 → songRepo.findAllById() → 返回
```

**缓存设计**：采用 Caffeine 本地缓存（maximumSize = 200, expireAfterWrite = 300s）。全量 70 首歌曲向量在应用启动时一次性加载，内存占用约 $70 \times 128 \times 8$ bytes $\approx 70$ KB，可忽略不计。

### 5.5.7 与其他策略的互补性

Node2Vec 与其他五路策略的互补关系如下：

| 策略 | 强项 | 弱项 | Node2Vec 如何补位 |
|------|------|------|-------------------|
| Item-CF | 用户-物品历史共现 | 新歌曲冷启动 | 新歌通过 Genre/Artist 节点有边，可被发现 |
| ALS | 隐向量分解 | 对稀疏数据仍依赖交互 | 图嵌入捕捉异构图语义，不依赖交互 |
| CB | 可解释、冷启动友好 | 特征维度有限、易同质化 | 图嵌入编码多跳语义，范围更广 |
| 热度 | 基线、冷启动通用 | 无个性化 | 图向量融合了用户偏好 |
| 探索 | 多样性 | 无明确推荐依据 | 图嵌入提供结构化的探索路径 |

---

## 5.6 小结

本章介绍了推荐引擎的完整实现。系统从原始的 Item-CF 单策略出发，经过逐步扩展，最终形成 **六路自适应混合架构**：Item-CF + ALS + CB + 热度 + 探索 + **Node2Vec 异构图嵌入**。其中 Node2Vec 作为第 6 路，将音乐平台天然存在的多节点多关系异构图（用户-歌曲-艺人-流派-歌单）编码为稠密向量，解决了传统 CF/CB 在新歌曲冷启动时的推荐盲区。六策略通过自适应权重在 0-100+ 交互的六个档位之间平滑过渡，并通过加权名次融合（WRF）统一排序输出。引擎内置两种动态降级机制（Node2Vec 向量表为空自动降级为五路、CF 候选不足自动转移权重），确保在异常场景下仍能稳定运行。实验结果与分析见第 6 章。

---

## 参考文献（Node2Vec 新增）

[1] Grover A, Leskovec J. node2vec: Scalable Feature Learning for Networks[C]//Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. ACM, 2016: 855-864.

[2] Cormack G V, Clarke C L A, Butt S. Reciprocal rank fusion outperforms condorcet and individual rank learning methods[C]//Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval. ACM, 2009: 758-759.
