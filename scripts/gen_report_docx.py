# -*- coding: utf-8 -*-
"""生成《JavaEE期末大作业分析报告》Word 文档
基于 music-recommendation 真实代码取证，所有类名/方法名/SQL 均可检索。
正文：宋体小四(12pt)、1.5倍行距、首行缩进2字符；代码：Consolas 10.5pt；标题：黑体。
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"D:\代码项目\毕业设计\docs\JavaEE期末大作业分析报告.docx"
IMG = r"D:\代码项目\毕业设计\docs\diagrams"

doc = Document()

# ---------- 页面设置：A4，上下左右 2.4cm ----------
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.4)
sec.left_margin = sec.right_margin = Cm(2.4)

# ---------- Normal 样式：宋体小四 1.5 倍行距 ----------
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = 1.5


def set_run(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=None):
    run.font.name = en
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def first_line_indent(paragraph, chars=2):
    pPr = paragraph._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        pPr.append(ind)
    ind.set(qn("w:firstLineChars"), str(chars * 100))
    ind.set(qn("w:firstLine"), str(int(chars * 240)))


def para(text, size=12, cn="宋体", bold=False, align=None, indent=True, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    if align:
        p.alignment = align
    if indent:
        first_line_indent(p)
    r = p.add_run(text)
    set_run(r, cn=cn, size=size, bold=bold, color=color)
    return p


def heading(text, level=1):
    sizes = {1: 15, 2: 14, 3: 12}
    aligns = {1: WD_ALIGN_PARAGRAPH.CENTER, 2: WD_ALIGN_PARAGRAPH.LEFT, 3: WD_ALIGN_PARAGRAPH.LEFT}
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.alignment = aligns[level]
    r = p.add_run(text)
    set_run(r, cn="黑体", size=sizes[level], bold=True)
    return p


def code_block(lines):
    for ln in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.08
        pf.left_indent = Cm(0.75)
        pf.right_indent = Cm(0.5)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        r = p.add_run(ln)
        set_run(r, cn="宋体", en="Consolas", size=10)


def figure(path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    r = cap.add_run(caption)
    set_run(r, cn="宋体", size=9, bold=True)


def table(headers, rows, caption, size=10.5, header_cn="黑体"):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    r = cap.add_run(caption)
    set_run(r, cn="宋体", size=9, bold=True)
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = ""
        rr = cell.paragraphs[0].add_run(h)
        set_run(rr, cn=header_cn, size=size, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row):
            cell = t.rows[i].cells[j]
            cell.text = ""
            for k, seg in enumerate(str(v).split("\n")):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                rr = p.add_run(seg)
                set_run(rr, cn="宋体", size=size)
                p.paragraph_format.line_spacing = 1.1
    # 行不允许跨页断裂；首行设为重复表头
    for i, tr in enumerate(t.rows):
        trPr = tr._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if i == 0:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)


# =========================================================
# 标题
# =========================================================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("JavaEE 期末大作业源码与架构分析报告")
set_run(r, cn="黑体", size=18, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("—— 基于 Spring Boot 的音乐推荐系统（music-recommendation）")
set_run(r, cn="宋体", size=12)

# =========================================================
# 第一部分 系统概述与技术栈
# =========================================================
heading("一、系统概述与技术栈", 1)

heading("1.1 系统简介与业务角色", 2)
para("本系统是一套音乐推荐与播放管理平台，解决音乐资源信息过载问题：按播放量、点赞量、风格等维度组织歌曲，融合协同过滤、ALS、内容相似度、流行度、探索、Node2Vec 六路算法生成个性化推荐，同时服务 Web 端（Thymeleaf）与微信小程序端（REST API）。")
para("系统按角色区分功能权限：ROLE_ADMIN 可管理歌曲、用户与算法参数；ROLE_USER 可浏览、搜索、播放、点赞、评论、创建歌单；ROLE_BANNED 无法登录；访客仅可浏览与搜索。角色存于 users 表 role 字段，权限拦截在 SecurityConfig 统一配置。")

heading("1.2 技术栈", 2)
para("依据 pom.xml 与 application.yml，本系统技术栈如下：")
table(
    ["层次", "技术", "关键配置/说明"],
    [
        ["语言/框架", "Java 17 + Spring Boot 3.2.12", "spring-boot-starter-web（内嵌 Tomcat）"],
        ["模板渲染", "Thymeleaf + thymeleaf-extras-springsecurity6", "Web 端服务端渲染，配合 Security 标签控制按钮显隐"],
        ["安全认证", "Spring Security 6", "表单登录 + JWT 双通道；JwtAuthFilter 前置过滤器解析 Bearer Token"],
        ["数据访问", "Spring Data JPA（Hibernate 6）", "Repository 接口派生查询 + JPQL @Query，无 MyBatis XML"],
        ["数据库", "MySQL 8 + Druid 1.2.24", "连接池监控页 /druid/；schema.sql 初始化建表"],
        ["缓存", "Spring Cache + Caffeine", "localCache，maximumSize=1000，expireAfterWrite=300s"],
        ["验证码", "kaptcha", "登录页防暴力破解"],
        ["接口文档/监控", "springdoc-openapi + Actuator", "/swagger-ui、/actuator/** 放行"],
        ["其他", "Lombok、Gzip 压缩", "server.compression 开启，静态资源 7 天缓存"],
    ],
    "表1  系统技术栈清单",
    size=9.5,
)
para("需要说明的是：本项目没有 MyBatis Mapper，数据访问层为 Spring Data JPA 的 Repository 接口（等价于作业模板中的“Mapper”层），SQL 由方法名派生或 JPQL @Query 生成，例如 SongRepository 中 @Query(\"SELECT s FROM Song s WHERE s.title LIKE %:keyword% OR s.artist LIKE %:keyword%\")。下文将 Repository 层称为“数据访问层（Mapper 等价层）”。")

heading("1.3 项目包结构与各包职责", 2)
para("后端源码位于 com.music.recommendation 包，结构如图1所示。")
figure(f"{IMG}\\package_tree.png", 14.5, "图1  项目包结构图")
para("各包职责：controller 包（14 个类）为 HTTP 入口与参数校验；service 包承载业务校验与事务边界，其 recommendation 子包封装六路推荐算法与权重融合；repository 包封装全部 JPA 查询；entity 包为 7 个持久化实体（users、songs、playlists、playlist_songs、user_song_interactions、comments、song_vectors）；config 包集中安全、异常、缓存与数据初始化配置；common 包提供统一响应体 ApiResponse。")

# =========================================================
# 第二部分 分层架构与核心流程
# =========================================================
heading("二、分层架构与一个核心流程", 1)

heading("2.1 分层架构总览", 2)
para("系统整体分为四层：表现层（Thymeleaf 页面 + REST Controller）、业务层（Service 接口与实现）、数据访问层（Repository，等价 Mapper）、数据库层（MySQL），并横切安全层（SecurityConfig/JwtAuthFilter）与缓存层（Caffeine）。核心调用关系如图2-1、图2-2所示：图2-1 展示 Controller→Service 的调用，图2-2 展示 Service→Repository→MySQL 的调用，调用线仅标注代表性方法名。")
figure(f"{IMG}\\layered_call_graph_1.png", 14.5, "图2-1  分层调用关系图（上）：Controller→Service")
figure(f"{IMG}\\layered_call_graph_2.png", 14.0, "图2-2  分层调用关系图（下）：Service→Repository→MySQL")
para("从图中可见：Controller 只注入 Service 接口（构造器注入），不直接操作实体仓储（唯一的例外是 PlaylistController 直连 UserRepository 做归属校验，图中以“数据访问层直连”标出）；跨层调用均经过 Service 层业务方法与事务边界；数据访问层只暴露语义化方法（如 existsByPlaylistIdAndSongId、countByPlaylistId），上层不感知 SQL 细节，分层职责清晰。")

heading("2.2 核心流程：把歌曲添加进歌单", 2)
para("本文以“把歌曲添加进歌单”为核心流程：它同时覆盖认证（功能权限）、歌单归属校验（数据范围权限）、去重业务校验、跨 Repository 写入与事务边界，最能体现本系统的权限与事务设计，时序如图3所示。")
figure(f"{IMG}\\sequence_diagram.png", 14.5, "图3  添加歌曲到歌单时序图")
para("流程入口为 POST /playlist/api/addSong，参数 playlistId 与 songId。执行路径如下：")
para("第一步，功能权限：/playlist/** 不在 SecurityConfig 的 permitAll 列表中，落入 anyRequest().authenticated()，未登录请求会被重定向到 /login（Web 表单登录）或被 JwtAuthFilter 以 401 拒绝（小程序 Bearer Token），这是本流程的第一道功能权限防线。")
para("第二步，Controller 层数据范围校验：PlaylistController.apiAddSong 先调用私有方法 isPlaylistOwner(playlistId, currentUser)，其实现为通过 UserRepository.findByUsername 取出当前用户实体，再经 PlaylistService.getPlaylistById 查询歌单并比对 p.getUser().getId().equals(user.getId())；不匹配直接返回 {\"success\":false,\"message\":\"无权操作此歌单\"}。相关代码见下：")
code_block([
    "// PlaylistController.apiAddSong / isPlaylistOwner（片段）",
    "@PostMapping(\"/api/addSong\")",
    "public Map<String, Object> apiAddSong(@RequestParam Long playlistId,",
    "                                     @RequestParam Long songId,",
    "                                     @AuthenticationPrincipal User currentUser) {",
    "    if (!isPlaylistOwner(playlistId, currentUser))",
    "        ... result.put(\"message\", \"无权操作此歌单\"); return result;",
    "    boolean success = playlistService.addSongToPlaylist(playlistId, songId);",
    "    ...",
    "}",
    "private boolean isPlaylistOwner(Long playlistId, User currentUser) {",
    "    ...",
    "    return playlistService.getPlaylistById(playlistId)",
    "            .map(p -> p.getUser() != null && p.getUser().getId().equals(user.getId()))",
    "            .orElse(false);",
    "}",
])
para("第三步，业务层去重与排序：PlaylistServiceImpl.addSongToPlaylist 标注 @Transactional，先以 PlaylistSongRepository.existsByPlaylistIdAndSongId(playlistId, songId) 判断重复（防重依赖唯一索引 uk_playlist_song 兜底），重复返回 false；否则以 countByPlaylistId 得到当前数量赋给 sortOrder，再 save 写入 playlist_songs 表（new PlaylistSong() + setter 方式）。")
code_block([
    "// PlaylistServiceImpl.addSongToPlaylist（片段）",
    "@Transactional",
    "public boolean addSongToPlaylist(Long playlistId, Long songId) {",
    "    if (playlistSongRepository.existsByPlaylistIdAndSongId(playlistId, songId))",
    "        return false;",
    "    long count = playlistSongRepository.countByPlaylistId(playlistId);",
    "    ...setSortOrder((int) count); save(playlistSong); return true;",
    "}",
])
para("综上，本流程权限校验点有两个（认证在过滤器链、归属校验在 Controller），事务边界在 Service 方法 addSongToPlaylist 上，单条 INSERT 由事务保证写入与排序计算的原子性。")

# =========================================================
# 第三部分 权限与事务分析
# =========================================================
heading("三、权限与事务分析", 1)

heading("3.1 功能权限（认证与角色授权）", 2)
para("系统采用“表单登录 + JWT”双通道认证：Web 端使用 Spring Security 默认表单登录（LoginController.doLogin 提交后由 CustomUserDetailsService.loadUserByUsername 装载用户）；小程序端通过 AuthApiController.login 换取 JWT，由 JwtAuthFilter 在 UsernamePasswordAuthenticationFilter 之前解析 Authorization: Bearer 头并注入 SecurityContext。")
para("角色授权在 SecurityConfig.securityFilterChain 中按 URL 统一配置：/admin/** 要求 hasRole(\"ADMIN\")；/api/** 的 GET/HEAD/OPTIONS 公开只读，POST/PUT/DELETE 需要认证（仅 /api/auth/register、/api/auth/login、/api/auth/logout 与 /doRegister 放行）；/song/**、/genre/**、/index、/login、静态资源放行。被封禁用户 ROLE_BANNED 由 CustomUserDetailsService 将 enabled 置为 false，使 loadUserByUsername 抛出禁用异常而无法登录。")
para("值得注意的设计取舍：/song/** 整段放行，导致点赞等写接口是否可用完全依赖 Controller 内对 @AuthenticationPrincipal 的判空，权限判断散落；而 /playlist/** 走统一的 anyRequest().authenticated()，两种风格并存。")

heading("3.2 数据范围权限（行级越权防护）", 2)
para("数据范围权限指“用户只能操作属于自己的数据行”。本系统对歌单做到了行级归属校验（isPlaylistOwner，见 2.2 节），对歌曲行为接口则存在明显缺口：")
code_block([
    "// MusicApiController（片段）",
    "@PostMapping(\"/songs/{id}/play\")",
    "public ApiResponse<Map<String, Object>> recordPlay(",
    "        @PathVariable Long id,",
    "        @RequestParam(required = false, defaultValue = \"0\") Long userId) {",
    "    songService.recordPlay(userId, id);",
    "    return ApiResponse.ok(Map.of(\"success\", true));",
    "}",
])
para("上述两个接口的业务主体（userId）来自请求参数而非 SecurityContext 中的认证主体：登录用户 A 完全可以把 userId 改成任意用户 B 的 id，以 B 的身份写入播放/点赞记录（songs 表的 play_count、like_count 与 user_song_interactions 表都会被污染），从而定向抬高或打击某首歌的排行、扰乱推荐算法输入。同理 GET /api/users/{userId}/liked 直接按路径参数返回任意用户的点赞列表，也属于越权读取。")

heading("3.3 越权路径分析", 2)
para("以模板“员工手动改 URL 中 customerId 访问他人数据”类比：把 /playlist/api/removeSong 的 playlistId 改成他人歌单 id 时，isPlaylistOwner 会拦截并返回“无权操作此歌单”，歌单资源安全；但把 /api/songs/{id}/play 的 userId 参数改成他人 id 时不会被拦截，歌曲行为数据存在横向越权（IDOR）。结论：功能权限覆盖完整，但数据范围权限只在歌单模块落地，歌曲行为模块需改为从认证主体取 userId。")

heading("3.4 事务分析", 2)
para("对源码中全部事务进行盘点（Grep 结果），事务清单见表2。")
table(
    ["事务方法/位置", "事务类型", "涉及表", "是否多表写入", "备注"],
    [
        ["SongServiceImpl.recordPlay\n（L111）", "@Transactional", "songs、user_song_interactions", "是", "@Caching 清除歌曲/热门/推荐缓存"],
        ["SongServiceImpl.recordLike\n（L141）", "@Transactional", "songs、user_song_interactions", "是", "点赞切换 + 计数增减"],
        ["PlaylistServiceImpl.addSongToPlaylist\n（L77）", "@Transactional", "playlist_songs", "否", "含 exists 去重 + count 排序 + insert"],
        ["PlaylistServiceImpl.removeSongFromPlaylist（L93）", "@Transactional", "playlist_songs", "否", "deleteByPlaylistIdAndSongId"],
        ["PlaylistServiceImpl.deletePlaylist（L100）", "@Transactional", "playlists", "否", "子表删除依赖 DB 外键级联"],
        ["DataInitializer.run（种子数据）", "TransactionTemplate（编程式）", "users/playlists/playlist_songs 等", "是", "CommandLineRunner 幂等初始化"],
    ],
    "表2  @Transactional 事务清单",
    size=9.5,
)
para("结论：涉及多表写入的方法（recordPlay、recordLike、DataInitializer 种子初始化）均已正确声明事务，未发现“多表写入缺事务”的反例。但有两类隐患：其一，Controller 层存在绕过 Service 事务边界的直写（SongController.apiComment、AdminController.saveSong、ProfileController.apiUpdate 直接 Repository.save），当前为单表写入所以安全，一旦扩展多表写入将缺事务；其二，AdminController.deleteUser/deleteSong 的级联删除完全依赖外键 ON DELETE CASCADE，若新增关联表忘记建级联外键会产生孤儿数据。")

# =========================================================
# 第四部分 代码问题与改进建议
# =========================================================
heading("四、代码问题与改进建议", 1)

heading("问题1  歌曲行为接口横向越权（数据范围权限缺失）", 3)
para("问题位置：MusicApiController.recordPlay（/api/songs/{id}/play）、toggleLike（/api/songs/{id}/like）、likedSongs（/api/users/{userId}/liked），userId 直接取自 @RequestParam（见 3.2 节代码块），recordPlay 连“userId>0”都不校验。")
para("危害：任意登录用户可伪造他人 userId 写入播放/点赞记录，污染 songs 表计数与 user_song_interactions、干扰推荐算法输入；也可越权读取他人点赞/歌单数据，属 OWASP A01（IDOR）。")
para("改进建议：userId 一律从 SecurityContext 获取（@AuthenticationPrincipal 当前用户 id），删除请求参数中的 userId；若需兼容旧参数则必须校验其与当前用户一致，不一致返回 403，并为 likedSongs 等只读接口增加归属校验。")

heading("问题2  冷启动推荐在歌曲库很小时抛异常", 3)
para("问题位置：service/recommendation 包 HybridRecommenderServiceImpl.getColdStartRecommendations（推荐第 2 步）。")
para("代码依据：")
code_block([
    "// HybridRecommenderServiceImpl.getColdStartRecommendations（片段）",
    "int hotCount = Math.max(1, (int) (limit * hotRatio));",
    "int batch = Math.min(totalSongs, limit * 4);",
    "List<Song> batchSongs = songRepository.findAllByOrderByPlayCountDesc(",
    "        PageRequest.of(0, batch));",
    "List<Song> remaining = new ArrayList<>(batchSongs.subList(hotCount,",
    "        batchSongs.size()));",
])
para("危害：当歌曲总数小于 hotCount（如 limit=12、hotRatio=0.5 时 hotCount=6，而歌曲数≤5）时，subList(hotCount, batchSongs.size()) 因 fromIndex>toIndex 抛 IllegalArgumentException，首页/推荐接口直接 500。当前 70 首种子数据不触发，清库重建即崩溃。")
para("改进建议：截断取安全值，例如 int safeHot = Math.min(hotCount, batchSongs.size()) 后 remaining 取 batchSongs.subList(safeHot, batchSongs.size())，并补充歌曲数量不足时的边界测试。")

heading("问题3  全局异常处理向客户端泄露内部信息", 3)
para("问题位置：config 包 GlobalExceptionHandler.handleException。")
para("代码依据：")
code_block([
    "// GlobalExceptionHandler.handleException（片段）",
    "@ExceptionHandler(Exception.class)",
    "public ResponseEntity<ApiResponse<Object>> handleException(Exception e) {",
    "    String msg = \"服务器内部错误: \" + e.getMessage();",
    "    return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)",
    "            .body(ApiResponse.error(500, msg));",
    "}",
])
para("危害：e.getMessage() 常携带 SQL、表名、类名等内部细节，直接返回给调用方等于提供系统结构与数据库探针；500 文案对普通用户也不友好。")
para("改进建议：对外统一返回“服务器内部错误，请稍后重试”，详情仅写日志（log.error 已保留堆栈），并对已知业务异常（参数、状态冲突等）提前转为 4xx 语义错误码。")

heading("问题4  小程序 Token 保存在内存 Map 中（补充）", 3)
para("问题位置：AuthApiController 的私有静态 Map TOKENS、TOKEN_CREATED。")
para("危害：Token 存于 JVM 内存——服务重启后所有小程序用户强制下线；多实例部署时登录状态互不可见；无法主动吊销某用户的 token。")
para("改进建议：将 Token 及其有效期落库（或引入 Redis）并支持吊销；至少增加过期定时清理，避免 TOKENS 无限增长。")

# =========================================================
# 第五部分 总结
# =========================================================
heading("五、总结", 1)
para("本系统在架构上的主要优点：分层边界清晰，Controller 仅面向 Service 接口编程；六路混合推荐算法体系完整，并配套自适应档位权重（RecommenderProperties 读取阈值）与算法评估闭环（AdminRecommendController.evaluate 调用 RecommendationEvaluator）；工程化细节到位，如 Caffeine 缓存配合 @Caching 定向失效、Gzip 压缩、Druid 监控、幂等种子数据。")
para("主要短板：数据范围权限实现不一致——歌单模块有 isPlaylistOwner 归属校验，而歌曲行为接口信任客户端传入的 userId，存在横向越权；另外 Token 内存存储、冷启动边界处理、全局异常信息泄露也属于需要治理的问题。")
para("改造优先级：优先修复 MusicApiController 越权（userId 改从认证主体获取），其次修复 getColdStartRecommendations 的 subList 越界并补测试，再完成 GlobalExceptionHandler 错误脱敏与 Token 有效期清理。")

doc.save(OUT)
print("saved:", OUT)
