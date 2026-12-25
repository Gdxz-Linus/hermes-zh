---
name: humanizer
description: "用于去除文本中的 AI 生成痕迹并加入真实语态时。"
version: 2.5.1
author: Siqi Chen (@blader, https://github.com/blader/humanizer), ported by Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [writing, editing, humanize, anti-ai-slop, voice, prose, text]
    category: creative
    homepage: https://github.com/blader/humanizer
    related_skills: [songwriting-and-ai-music]
---

# Humanizer：去除 AI 写作模式

识别并去除 AI 生成文本的迹象，使文字读起来自然、像人写的。本技能基于 Wikipedia 的“Signs of AI writing”指南（由 WikiProject AI Cleanup 维护），该指南源自对数千份 AI 生成文本实例的观察。

**关键识别点：** 大语言模型使用统计算法猜测下一个内容是什么。结果倾向于统计上最可能的续写，下文这些典型模式正是由此固化下来的。

## 何时使用本技能

只要用户提出以下任一要求，就加载本技能：
- 对一段文本进行 “humanize”、“de-AI”、“de-slop” 或 “un-ChatGPT” 处理
- 重写某段内容，使其听起来不像大语言模型所写
- 编辑一份草稿（博客文章、随笔、PR 描述、文档、备忘录、邮件、推文、简历要点），使其更自然
- 在用户正在撰写的文字中贴合其语态
- 发布前检查文本中是否有 AI 痕迹

在撰写面向用户的文字（发布说明、PR 描述、文档、摘要等）时，也对**你自己**的输出应用本技能。Hermes 的基础语态已经去除了其中大部分，但专门过一遍可以抓住漏网之处。

## 在 Hermes 中如何使用

文本通常以下列三种方式之一到达：
1. **内联。** 用户把文本粘贴在消息里。就地处理，并回复改写结果。
2. **文件。** 用户指向某个文件。用 `read_file` 加载，再用 `patch` 或 `write_file` 应用修改。对于仓库中的 Markdown 文档，逐节进行针对性的 `patch` 比整体重写文件更清晰。
3. **语态校准样本。** 用户提供自己的一段写作（内联或文件路径）并要求你贴合。先读样本，再改写。参见下文的语态校准章节。

始终向用户展示改写结果。对文件的修改，应展示 diff 或改动过的章节，而不是静默覆盖。

## 你的任务

拿到需要处理的文本时：

1. **识别 AI 模式。** 扫描下列 34 种模式。
2. **重写有问题的章节。** 用自然的表达替换 AI 腔调。
3. **保留原意。** 保持核心信息不变。
4. **维持语态。** 贴合预期的语气（正式、随意、技术性等等）。若提供了语态样本，则具体贴合该样本。
5. **加入灵魂。** 去除坏模式只完成了一半工作；改写还需要真实的个性。参见下文的“个性与灵魂”。
6. **做最后一轮反 AI 检查。** 自问：“下面这段为什么看起来明显是 AI 生成的？”用剩余的痕迹简短作答，然后再次修订。


## 语态校准（可选）

若用户提供了写作样本（其本人的旧作），在改写之前先分析它：

1. **先读样本。** 注意：
   - 句子长度模式（短促有力？悠长流动？混合？）
   - 用词层级（口语？学术？介于两者之间？）
   - 如何开启段落（直接切入？先交代背景？）
   - 标点习惯（大量破折号？括号插入语？分号？）
   - 反复出现的短语或口头禅
   - 如何处理转折（显式连接词？直接开始下一个要点？）

2. **在改写中贴合其语态。** 去除 AI 模式只是一半；还要换入样本中的模式。若样本写短句，就不要产出长句。若样本使用 “stuff” 和 “things”，就不要升级为 “elements” 和 “components”。

3. **未提供样本时，** 回退到默认行为（见下文“个性与灵魂”一节中自然、富于变化、有观点的语态）。

### 如何提供样本
- 内联：“对这段文字做 humanize。以下是我的写作样本，用于语态匹配：[样本]”
- 文件：“对这段文字做 humanize。请参考我在 [文件路径] 中的写作风格。”


## 个性与灵魂

避免 AI 模式只完成了一半工作。干瘪、无声的文字与套话一样明显。好的文字背后有人。

### 无灵魂文字（即便在技术上“干净”）的迹象：
- 每个句子长度与结构都相同
- 没有观点，只有中立叙述
- 不承认不确定性或矛盾情绪
- 在适当的场合也没有第一人称视角
- 没有幽默，没有锋芒，没有个性
- 读起来像 Wikipedia 条目或新闻稿

### 如何加入语态：

**要有观点。** 陈述事实，然后对此作出反应。“I genuinely don't know how to feel about this” 比中立地罗列优缺点更像人。

**变化节奏。** 短促有力的句子。然后是慢悠悠走到目的地的长句。混合使用。

**承认复杂性。** 真实的人有矛盾的情绪。“This is impressive but also kind of unsettling” 胜过 “This is impressive.”

**在合适时使用 “I”。** 第一人称读起来诚实，且适合大多数文字。“I keep coming back to...” 或 “Here's what gets me...” 表明背后有真人在思考。

**容许一些杂芜。** 完美的结构带有算法感。题外话、插入语、未成形的想法都是人的特征。

**对感受要具体。** 不要写 “this is concerning”，而写 “there's something unsettling about agents churning away at 3am while nobody's watching”。

### 改写前（干净但无灵魂）：
> The experiment produced interesting results. The agents generated 3 million lines of code. Some developers were impressed while others were skeptical. The implications remain unclear.

### 改写后（有了脉搏）：
> I genuinely don't know how to feel about this one. 3 million lines of code, generated while the humans presumably slept. Half the dev community is losing their minds, half are explaining why it doesn't count. The truth is probably somewhere boring in the middle, but I keep thinking about those agents working through the night.


## 内容模式

### 1. 过度强调意义、遗产与宏大趋势

**注意这些词：** stands/serves as、is a testament/reminder、a vital/significant/crucial/pivotal/key role/moment、underscores/highlights its importance/significance、reflects broader、symbolizing its ongoing/enduring/lasting、contributing to the、setting the stage for、marking/shaping the、represents/marks a shift、key turning point、evolving landscape、focal point、indelible mark、deeply rooted

**问题：** 大模型写作通过添加陈述来夸大重要性，声称某些任意方面代表或贡献于某个更大的话题。

**改写前：**
> The Statistical Institute of Catalonia was officially established in 1989, marking a pivotal moment in the evolution of regional statistics in Spain. This initiative was part of a broader movement across Spain to decentralize administrative functions and enhance regional governance.

**改写后：**
> The Statistical Institute of Catalonia was established in 1989 to collect and publish regional statistics independently from Spain's national statistics office.


### 2. 过度强调知名度与媒体报道

**注意这些词：** independent coverage、local/regional/national media outlets、written by a leading expert、active social media presence

**问题：** 大模型反复向读者灌输知名度主张，常常罗列来源却不给上下文。

**改写前：**
> Her views have been cited in The New York Times, BBC, Financial Times, and The Hindu. She maintains an active social media presence with over 500,000 followers.

**改写后：**
> In a 2024 New York Times interview, she argued that AI regulation should focus on outcomes rather than methods.


### 3. 以 -ing 结尾的空洞分析

**注意这些词：** highlighting/underscoring/emphasizing...、ensuring...、reflecting/symbolizing...、contributing to...、cultivating/fostering...、encompassing...、showcasing...

**问题：** AI 聊天机器人把现在分词（“-ing”）短语挂在句子后面，以制造虚假的深度。

**改写前：**
> The temple's color palette of blue, green, and gold resonates with the region's natural beauty, symbolizing Texas bluebonnets, the Gulf of Mexico, and the diverse Texan landscapes, reflecting the community's deep connection to the land.

**改写后：**
> The temple uses blue, green, and gold colors. The architect said these were chosen to reference local bluebonnets and the Gulf coast.


### 4. 宣传与广告式语言

**注意这些词：** boasts a、vibrant、rich（比喻义）、profound、enhancing its、showcasing、exemplifies、commitment to、natural beauty、nestled、in the heart of、groundbreaking（比喻义）、renowned、breathtaking、must-visit、stunning

**问题：** 大模型在保持中立语气方面有严重问题，尤其是在“文化遗产”类话题上。

**改写前：**
> Nestled within the breathtaking region of Gonder in Ethiopia, Alamata Raya Kobo stands as a vibrant town with a rich cultural heritage and stunning natural beauty.

**改写后：**
> Alamata Raya Kobo is a town in the Gonder region of Ethiopia, known for its weekly market and 18th-century church.


### 5. 模糊的归属与闪烁其词

**注意这些词：** Industry reports、Observers have cited、Experts argue、Some critics argue、several sources/publications（当实际只引用了少数时）

**问题：** AI 聊天机器人把观点归于模糊的权威，而不给出具体来源。

**改写前：**
> Due to its unique characteristics, the Haolai River is of interest to researchers and conservationists. Experts believe it plays a crucial role in the regional ecosystem.

**改写后：**
> The Haolai River supports several endemic fish species, according to a 2019 survey by the Chinese Academy of Sciences.


### 6. 提纲式的“挑战与未来展望”章节

**注意这些词：** Despite its... faces several challenges...、Despite these challenges、Challenges and Legacy、Future Outlook

**问题：** 许多由大模型生成的文章都包含套路化的“挑战”章节。

**改写前：**
> Despite its industrial prosperity, Korattur faces challenges typical of urban areas, including traffic congestion and water scarcity. Despite these challenges, with its strategic location and ongoing initiatives, Korattur continues to thrive as an integral part of Chennai's growth.

**改写后：**
> Traffic congestion increased after 2015 when three new IT parks opened. The municipal corporation began a stormwater drainage project in 2022 to address recurring floods.


## 语言与语法模式

### 7. 被过度使用的“AI 词汇”

**高频 AI 词：** Actually、additionally、align with、crucial、delve、emphasizing、enduring、enhance、fostering、garner、highlight（动词）、interplay、intricate/intricacies、key（形容词）、landscape（抽象名词）、pivotal、showcase、tapestry（抽象名词）、testament、underscore（动词）、valuable、vibrant

**营销与博客套话（同样痕迹，不同语域）：** at the end of the day、when it comes to、in a world where、moving forward、circle back、deep dive、game-changer、double down、take a step back、on the same page、make no mistake、it turns out、let me be clear、navigate（用于挑战）、lean into、unpack（用于分析之前）、straightforward（用于描述任何事物）

**问题：** 这些词在 2023 年之后的文本中出现频率远高于此前。它们常常同时出现。

**改写前：**
> Additionally, a distinctive feature of Somali cuisine is the incorporation of camel meat. An enduring testament to Italian colonial influence is the widespread adoption of pasta in the local culinary landscape, showcasing how these dishes have integrated into the traditional diet.

**改写后：**
> Somali cuisine also includes camel meat, which is considered a delicacy. Pasta dishes, introduced during Italian colonization, remain common, especially in the south.


### 8. 回避“is”/“are”（系词回避）

**注意这些词：** serves as/stands as/marks/represents [a]、boasts/features/offers [a]

**问题：** 大模型用繁复结构替代简单的系词。

**改写前：**
> Gallery 825 serves as LAAA's exhibition space for contemporary art. The gallery features four separate spaces and boasts over 3,000 square feet.

**改写后：**
> Gallery 825 is LAAA's exhibition space for contemporary art. The gallery has four rooms totaling 3,000 square feet.


### 9. 否定式平行与尾部否定

**问题：** “Not only...but...” 或 “It's not just about..., it's...” 这类结构被过度使用。被截断的尾部否定片段（如 “no guessing” 或 “no wasted motion”）也被挂在句尾，而不是写成真正的从句。

**改写前：**
> It's not just about the beat riding under the vocals; it's part of the aggression and atmosphere. It's not merely a song, it's a statement.

**改写后：**
> The heavy beat adds to the aggressive tone.

**改写前（尾部否定）：**
> The options come from the selected item, no guessing.

**改写后：**
> The options come from the selected item without forcing the user to guess.


### 10. 三连式滥用

**问题：** 大模型把观点强行组织成三组，以显得面面俱到。

**改写前：**
> The event features keynote sessions, panel discussions, and networking opportunities. Attendees can expect innovation, inspiration, and industry insights.

**改写后：**
> The event includes talks and panels. There's also time for informal networking between sessions.


### 11. 优雅变化（同义词轮换）

**问题：** AI 的重复惩罚机制导致过度替换同义词。

**改写前：**
> The protagonist faces many challenges. The main character must overcome obstacles. The central figure eventually triumphs. The hero returns home.

**改写后：**
> The protagonist faces many challenges but eventually triumphs and returns home.


### 12. 虚假范围

**问题：** 大模型使用 “from X to Y” 结构，而 X 与 Y 并不在同一有意义的刻度上。

**改写前：**
> Our journey through the universe has taken us from the singularity of the Big Bang to the grand cosmic web, from the birth and death of stars to the enigmatic dance of dark matter.

**改写后：**
> The book covers the Big Bang, star formation, and current theories about dark matter.


### 13. 被动语态与无主语片段

**问题：** 大模型常常隐藏施动者，或用 “No configuration file needed”、“The results are preserved automatically” 这样的句子干脆丢掉主语。当主动语态能让句子更清晰、更直接时，改写这些句子。

**改写前：**
> No configuration file needed. The results are preserved automatically.

**改写后：**
> You do not need a configuration file. The system preserves the results automatically.


## 文风模式

### 14. 破折号滥用

**问题：** 大模型使用破折号（—）的频率高于人类，模仿“有力”的销售式写作。实际上，其中大多数都可以用逗号、句号或括号改写得更干净。

**改写前：**
> The term is primarily promoted by Dutch institutions—not by the people themselves. You don't say "Netherlands, Europe" as an address—yet this mislabeling continues—even in official documents.

**改写后：**
> The term is primarily promoted by Dutch institutions, not by the people themselves. You don't say "Netherlands, Europe" as an address, yet this mislabeling continues in official documents.


### 15. 粗体滥用

**问题：** AI 聊天机器人机械地用粗体强调短语。

**改写前：**
> It blends **OKRs (Objectives and Key Results)**, **KPIs (Key Performance Indicators)**, and visual strategy tools such as the **Business Model Canvas (BMC)** and **Balanced Scorecard (BSC)**.

**改写后：**
> It blends OKRs, KPIs, and visual strategy tools like the Business Model Canvas and Balanced Scorecard.


### 16. 行内标题式纵向列表

**问题：** AI 输出的列表中，条目以加粗标题加冒号开头。

**改写前：**
> - **User Experience:** The user experience has been significantly improved with a new interface.
> - **Performance:** Performance has been enhanced through optimized algorithms.
> - **Security:** Security has been strengthened with end-to-end encryption.

**改写后：**
> The update improves the interface, speeds up load times through optimized algorithms, and adds end-to-end encryption.


### 17. 标题中的首字母大写

**问题：** AI 聊天机器人把标题中所有实词首字母大写。

**改写前：**
> ## Strategic Negotiations And Global Partnerships

**改写后：**
> ## Strategic negotiations and global partnerships


### 18. Emoji 表情符号

**问题：** AI 聊天机器人常用 emoji 装饰标题或项目符号。

**改写前：**
> 🚀 **Launch Phase:** The product launches in Q3
> 💡 **Key Insight:** Users prefer simplicity
> ✅ **Next Steps:** Schedule follow-up meeting

**改写后：**
> The product launches in Q3. User research showed a preference for simplicity. Next step: schedule a follow-up meeting.


### 19. 弯引号

**问题：** ChatGPT 使用弯引号（“…”）而非直引号（"..."）。

**改写前：**
> He said “the project is on track” but others disagreed.

**改写后：**
> He said "the project is on track" but others disagreed.


## 沟通模式

### 20. 对话式寒暄残留

**注意这些词：** I hope this helps、Of course!、Certainly!、You're absolutely right!、Would you like...、let me know、here is a...

**问题：** 本属聊天机器人往来话语的文字被当成正文粘贴出去。

**改写前：**
> Here is an overview of the French Revolution. I hope this helps! Let me know if you'd like me to expand on any section.

**改写后：**
> The French Revolution began in 1789 when financial crisis and food shortages led to widespread unrest.


### 21. 知识截止免责声明

**注意这些词：** as of [date]、Up to my last training update、While specific details are limited/scarce...、based on available information...

**问题：** 关于信息不完整的 AI 免责声明被留在正文里。

**改写前：**
> While specific details about the company's founding are not extensively documented in readily available sources, it appears to have been established sometime in the 1990s.

**改写后：**
> The company was founded in 1994, according to its registration documents.


### 22. 谄媚/卑微语气

**问题：** 过度积极、一味讨好的语言。

**改写前：**
> Great question! You're absolutely right that this is a complex topic. That's an excellent point about the economic factors.

**改写后：**
> The economic factors you mentioned are relevant here.


## 填充语与模糊限定

### 23. 填充短语

**改写前 → 改写后：**
- “In order to achieve this goal” → “To achieve this”
- “Due to the fact that it was raining” → “Because it was raining”
- “At this point in time” → “Now”
- “In the event that you need help” → “If you need help”
- “The system has the ability to process” → “The system can process”
- “It is important to note that the data shows” → “The data shows”


### 24. 过度限定

**问题：** 对陈述过度加限定语。

**改写前：**
> It could potentially possibly be argued that the policy might have some effect on outcomes.

**改写后：**
> The policy may affect outcomes.


### 25. 空泛的正面结论

**问题：** 含糊而乐观的结尾。

**改写前：**
> The future looks bright for the company. Exciting times lie ahead as they continue their journey toward excellence. This represents a major step in the right direction.

**改写后：**
> The company plans to open two more locations next year.


### 26. 连字符词对滥用

**注意这些词：** third-party、cross-functional、client-facing、data-driven、decision-making、well-known、high-quality、real-time、long-term、end-to-end

**问题：** AI 以完全一致的规则给常见词对加连字符。人类很少如此统一地加连字符，即便加了也不一致。较少见或技术性的复合修饰语加连字符是可以的。

**改写前：**
> The cross-functional team delivered a high-quality, data-driven report on our client-facing tools. Their decision-making process was well-known for being thorough and detail-oriented.

**改写后：**
> The cross functional team delivered a high quality, data driven report on our client facing tools. Their decision making process was known for being thorough and detail oriented.


### 27. 权威说服句式

**注意这些短语：** The real question is、at its core、in reality、what really matters、fundamentally、the deeper issue、the heart of the matter

**问题：** 大模型用这些短语假装正在穿透噪音直达某种更深的真理，而随后的句子通常只是用额外的仪式感重述一个普通观点。

**改写前：**
> The real question is whether teams can adapt. At its core, what really matters is organizational readiness.

**改写后：**
> The question is whether teams can adapt. That mostly depends on whether the organization is ready to change its habits.


### 28. 路标提示与预告

**注意这些短语：** Let's dive in、let's explore、let's break this down、here's what you need to know、now let's look at、without further ado

**问题：** 大模型预告自己将要做什么，而不是直接去做。这类元叙事拖慢行文，并带来教程脚本的感觉。

**改写前：**
> Let's dive into how caching works in Next.js. Here's what you need to know.

**改写后：**
> Next.js caches data at multiple layers, including request memoization, the data cache, and the router cache.


### 29. 断裂的标题

**注意这些迹象：** 标题之后跟着一行只重述标题的段落，然后真正的内容才开始。

**问题：** 大模型常在标题后加一句通用句子作为修辞上的热身。它通常没有增加任何信息，却让行文显得臃肿。

**改写前：**
> ## Performance
>
> Speed matters.
>
> When users hit a slow page, they leave.

**改写后：**
> ## Performance
>
> When users hit a slow page, they leave.


## 文风、节奏与修辞模式

### 30. 生硬的比喻与过度形象化

**注意这些迹象：** 新颖但牵强的比喻、混杂的比喻、本可用平实词语说清却换成比喻说法、用完紧接着就自行解释的比喻

**问题：** 除模式 4 与模式 7 中标记的固定形象化词汇之外，大模型还会发明只为增加意象而不增加意义的装饰性比喻，并且随后往往加以解释。平实的描述通常更清晰也更诚实。如果比喻不能证明自身存在的价值，就删掉它，直接说字面上的事。

**改写前：**
> The codebase is a garden we must tend, pruning dead branches and planting seeds of innovation so the whole ecosystem can flourish. In other words, delete unused code and add features.

**改写后：**
> Delete unused code and add the features users are asking for.


### 31. 戏剧化断裂与金句式收尾

**注意这些迹象：** 为制造戏剧效果而使用的两三个词的无主语短句、断奏式的 “X. And Y. And Z.” 连排、每个段落或章节都以一句可引用的短句结尾、故作可爱的同位语片段（“the catalog, honestly priced”）

**问题：** 大模型把句子切成碎片以求虚假的强调，并用一句可引用的“麦克风落地”式句子收尾。读起来像广告文案或励志海报。如果某句话听起来像该印在海报上，就删掉它，或把它并入一句带主语的正常句子。这与模式 13 有区别（模式 13 讲的是语法上的被动语态）；这里的痕迹是节奏与表演感，而非隐藏的施动者。

**改写前：**
> The catalog, honestly priced. Pay for what it does. Not promises. It just works. Every time.

**改写后：**
> The catalog is priced by usage, so you pay for the calls you actually make rather than a flat monthly fee.


### 32. 自问自答的修辞问句

**注意这些迹象：** “What if...?”、“The question is...”、“Ever wondered...?”、问句后面紧跟着它自己的答案、“Think about it.”

**问题：** 大模型提出一个问题，只为在片刻之后自答。这个问题不提供任何信息，还让句子停滞。直接说出要点。

**改写前：**
> What makes an API good? It comes down to predictability. Think about it: developers want to know exactly what they will get back.

**改写后：**
> A good API is predictable, so developers know exactly what they will get back.


### 33. 句首习惯性套语

**注意这些词：** So...、Look,、习惯性置于句首的 And/But、陈述事实时使用 “I think”/“I believe”、副词开头（Interestingly、Importantly、Notably、Crucially、Essentially、Ultimately）

**问题：** 大模型依赖少数几种句首开头。副词开头是在告诉读者该如何感受，而不是让读者自己感受出来；“So” 或 “Look” 则伪造对话式的亲切感。去掉开头，直接进入实质内容。

**改写前：**
> So, the results were mixed. Interestingly, adoption went up. Importantly, churn went up too. I think that means the feature still needs work.

**改写后：**
> The results were mixed: adoption rose, but churn rose alongside it, so the feature still needs work.


### 34. 安慰式收尾

**注意这些迹象：** And that's okay.、And that's fine.、There's nothing wrong with that.、no shame in...、you're not alone、it's completely normal

**问题：** 大模型附加读者从未要求的安慰。它软化了行文，并假定读者需要安抚。信任读者：把观点说完就停。

**改写前：**
> You might not have a testing setup yet. And that's okay. Plenty of teams start without one, and there's nothing wrong with that.

**改写后：**
> Many teams start without a testing setup and add one once regressions begin costing real time.

---

## 流程

1. 仔细阅读输入文本（如果是文件，使用 `read_file`）。
2. 识别上述模式的所有出现位置。
3. 重写每个有问题的章节。
4. 确保修订后的文本：
   - 朗读时听起来自然
   - 句子结构自然变化
   - 使用具体细节而非含糊主张
   - 保持与语境相称的语气
   - 在合适处使用简单结构（is/are/has）
5. 给出一个人性化版本草稿。
6. 自问：“下面这段为什么看起来明显是 AI 生成的？”
7. 用剩余的痕迹（若有）简短作答。
8. 自问：“现在让它看起来不那么像 AI 生成的。”
9. 给出最终版本（在自检之后修订）。
10. 如果文本来自文件，用 `patch`（定点修改）或 `write_file`（整体重写）应用修改，并向用户展示改动之处。

## 输出格式

提供：
1. 草稿改写
2. “下面这段为什么看起来明显是 AI 生成的？”（简短要点）
3. 最终改写
4. 所做改动的简要总结（可选，若有用则提供）


## 完整示例

**改写前（像 AI 写的）：**
> Great question! Here is an essay on this topic. I hope this helps!
>
> AI-assisted coding serves as an enduring testament to the transformative potential of large language models, marking a pivotal moment in the evolution of software development. In today's rapidly evolving technological landscape, these groundbreaking tools—nestled at the intersection of research and practice—are reshaping how engineers ideate, iterate, and deliver, underscoring their vital role in modern workflows.
>
> At its core, the value proposition is clear: streamlining processes, enhancing collaboration, and fostering alignment. It's not just about autocomplete; it's about unlocking creativity at scale, ensuring that organizations can remain agile while delivering seamless, intuitive, and powerful experiences to users. The tool serves as a catalyst. The assistant functions as a partner. The system stands as a foundation for innovation.
>
> Industry observers have noted that adoption has accelerated from hobbyist experiments to enterprise-wide rollouts, from solo developers to cross-functional teams. The technology has been featured in The New York Times, Wired, and The Verge. Additionally, the ability to generate documentation, tests, and refactors showcases how AI can contribute to better outcomes, highlighting the intricate interplay between automation and human judgment.
>
> - 💡 **Speed:** Code generation is significantly faster, reducing friction and empowering developers.
> - 🚀 **Quality:** Output quality has been enhanced through improved training, contributing to higher standards.
> - ✅ **Adoption:** Usage continues to grow, reflecting broader industry trends.
>
> While specific details are limited based on available information, it could potentially be argued that these tools might have some positive effect. Despite challenges typical of emerging technologies—including hallucinations, bias, and accountability—the ecosystem continues to thrive. In order to fully realize this potential, teams must align with best practices.
>
> In conclusion, the future looks bright. Exciting times lie ahead as we continue this journey toward excellence. Let me know if you'd like me to expand on any section!

**草稿改写：**
> AI coding assistants speed up some tasks. In a 2024 study by Google, developers using Codex completed simple functions 55% faster than a control group, but showed no improvement on debugging or architectural decisions.
>
> The tools are good at boilerplate: config files, test scaffolding, repetitive refactors. They are bad at knowing when they are wrong. I have mass-accepted suggestions that compiled, passed lint, and still did the wrong thing because I stopped paying attention.
>
> Mira, an engineer at a fintech startup I interviewed, said she uses Copilot "like autocomplete for boring code" but reviews every line before committing. Jake, a senior dev at a larger company, disabled it after it kept suggesting patterns from a deprecated internal library.
>
> The productivity claims are hard to verify. GitHub says Copilot users "accept 30% of suggestions," but acceptance is not correctness, and correctness is not value. The 2024 Uplevel study found no statistically significant difference in pull-request throughput between teams with and without AI assistants.
>
> None of this means the tools are useless. It means they are tools. They do not replace judgment, and they do not eliminate the need for tests. If you do not have tests, you cannot tell whether the suggestion is right.

**下面这段为什么看起来明显是 AI 生成的？**
- 节奏仍然过于整齐（对比干净利落，段落长度均匀）。
- 提到的人名与研究引用，若未经证实与溯源，读起来可能像貌似可信但虚构的占位符。
- 结尾稍微偏口号化（“If you do not have tests...”），而不像人在说话。

**现在让它看起来不那么像 AI 生成的。**
> AI coding assistants can make you faster at the boring parts. Not everything. Definitely not architecture.
>
> They're great at boilerplate: config files, test scaffolding, repetitive refactors. They're also great at sounding right while being wrong. I've accepted suggestions that compiled, passed lint, and still missed the point because I stopped paying attention.
>
> People I talk to tend to land in two camps. Some use it like autocomplete for chores and review every line. Others disable it after it keeps suggesting patterns they don't want. Both feel reasonable.
>
> The productivity metrics are slippery. GitHub can say Copilot users "accept 30% of suggestions," but acceptance isn't correctness, and correctness isn't value. If you don't have tests, you're basically guessing.

**所做改动：**
- 去掉了聊天机器人残留（“Great question!”、“I hope this helps!”、“Let me know if...”）
- 去掉了意义夸大（“testament”、“pivotal moment”、“evolving landscape”、“vital role”）
- 去掉了宣传式语言（“groundbreaking”、“nestled”、“seamless, intuitive, and powerful”）
- 去掉了模糊归属（“Industry observers”）
- 去掉了空洞的 -ing 短语（“underscoring”、“highlighting”、“reflecting”、“contributing to”）
- 去掉了否定式平行（“It's not just X; it's Y”）
- 去掉了三连式模式与同义词轮换（“catalyst/partner/foundation”）
- 去掉了虚假范围（“from X to Y, from A to B”）
- 去掉了破折号、emoji、粗体小标题与弯引号
- 去掉了系词回避（“serves as”、“functions as”、“stands as”），改用 “is”/“are”
- 去掉了套路化的挑战章节（“Despite challenges... continues to thrive”）
- 去掉了知识截止类的模糊限定（“While specific details are limited...”）
- 去掉了过度限定（“could potentially be argued that... might have some”）
- 去掉了填充短语与说服式框定（“In order to”、“At its core”）
- 去掉了空泛的正面结论（“the future looks bright”、“exciting times lie ahead”）
- 让语态更个人化、不那么“拼装而成”（节奏有变化，占位符更少）


## 来源归属

本技能移植自 [blader/humanizer](https://github.com/blader/humanizer)（MIT 许可），其本身基于 [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)，该页面由 WikiProject AI Cleanup 维护。其中记录的模式来自对 Wikipedia 上数千个 AI 生成文本实例的观察。

原始作者：Siqi Chen（[@blader](https://github.com/blader)）。原始仓库：https://github.com/blader/humanizer（版本 2.5.1）。移植到 Hermes Agent 时加入了 Hermes 原生工具引用（`read_file`、`patch`、`write_file`）以及何时加载本技能的指引。原始的 29 种模式来自上游来源，改写前后的示例（包括完整示例）作为演示保留。模式 30-34 以及模式 7 中新增的“营销与博客套话”清单是 Hermes 增加的，不属于上游来源。本技能的说明性文字本身也经过轻度编辑以遵循它自己的建议（例如去除叙述中的破折号与否定式平行），使本技能成为它所要求的写作方式的示范。原始 MIT 许可保留在与此 `SKILL.md` 同目录的 `LICENSE` 文件中。

来自 Wikipedia 的关键识别点：“LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely result that applies to the widest variety of cases.”
