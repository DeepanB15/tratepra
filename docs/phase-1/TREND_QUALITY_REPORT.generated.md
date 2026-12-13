# Trend quality evaluation (generated, dry run — nothing was persisted)

- Status: **dry_run**  ·  run key: `79ea1988aa464a53…`

## Input

| Measure | Value |
|---|---|
| text documents in window | 186 |
| with embedding | 186 |
| without embedding | 0 |
| non text documents in window | 0 |
| undated text documents | 0 |
| future dated | 0 |
| eligible after validation | 156 |
| rejected | 30 |
| &nbsp;&nbsp;rejected: non english | 30 |

## Topic model

| Measure | Value |
|---|---|
| topics discovered | 11 |
| documents in topics | 136 |
| noise documents | 20 (12.82%) |
| topic size min / mean / median / max | 5 / 12.36 / 11 / 31 |
| size histogram | {'20-49': 2, '10-19': 4, '<10': 5} |
| source distribution | {'google_news': 156} |
| embedding cohesion mean / min | 0.6816 / 0.57 (tightness only, not semantic coherence) |

## Scores and naming

- Topics with a withheld score: **11 / 11**
- Topics flagged for naming review: **8 / 11**
- Identity outcomes vs stored topics: {'new': 11, 'matched': 0, 'potential_split': 0, 'potential_merge': 0, 'uncertain': 0}

## Manual review (fill in; do not publish metrics from unreviewed rows)

| # | Name | Size | Name coverage | Score / coverage | Top terms | Representative titles | Coherent? (y/n) | Too broad? | Duplicate of # | Name OK? | Explanation accurate? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026 / Agent / Launches | 31 | 0.484 | withheld / 0.0 | 2026, ai, best, agent, launches | Top AI App Developers (2026) - Business of Apps<br>10 Best AI App Builders for Business in 2026, Ranked - Analytics Insight<br>Microsoft's new AI coder is gunning for Claude and ChatGPT. It's coming with a p<br>Tencent Launches Hy4, Joining the Ranks of the World’s Leading Open-Source AI Mo<br>TTEC Releases CX Trends 2027 Report on Moving Beyond AI in Customer Experience - |  |  |  |  |  |
| 2 | Gov / 2027 / Better | 20 | 0.4 | withheld / 0.0 | intelligence ai, artificial, artificial intelligence, intelligence, gov | 3 Dirt Cheap Artificial Intelligence (AI) Stocks to Load Up on Before 2027 - Yah<br>3 Dirt Cheap Artificial Intelligence (AI) Stocks to Load Up on Before 2027 - The<br>3 Dirt Cheap Artificial Intelligence (AI) Stocks to Load Up on Before 2027 - The<br>Best AI Stocks to Buy: Smart Artificial Intelligence Investments - Kiplinger<br>BigBear.ai vs. SoundHound AI: Which Artificial Intelligence Stock Is a Better Bu |  |  |  |  |  |
| 3 | Amazon / Aws / Web Services | 15 | 0.467 | withheld / 0.0 | amazon, aws, web services, amazon web, services aws | Amazon SageMaker Inference: 2026 launches in review, part 2 - Amazon Web Service<br>Introducing the Amazon SageMaker JumpStart Model Leaderboard - Amazon Web Servic<br>Gemini 4 Neon surfaces in Google Cloud billing and developer tools ahead of laun<br>Introducing enhanced infrastructure observability in Amazon SageMaker HyperPod -<br>PolyAI Dialog-RSN-1 is now on Amazon SageMaker JumpStart - Amazon Web Services ( |  |  |  |  |  |
| 4 | 2027 / Trends / 10 | 13 | 0.769 | withheld / 0.0 | technology, 2027, trends, 10, simplilearncom | Top 12 Cybersecurity Trends to Watch in 2027 - Simplilearn.com<br>5 data management and analytics trends to watch for in 2027 - TechTarget<br>10 Most Popular Programming Certifications for 2027 - Simplilearn.com<br>Highest Paying Tech Jobs in 2027: Top 25 Roles to Consider - Simplilearn.com<br>Top strategic technology trends in software engineering for 2026 and beyond - ET |  |  |  |  |  |
| 5 | National / Detection / Gov | 12 | 0.417 | withheld / 0.0 | artificial intelligence, artificial, intelligence, national, detection | National Lab Discovery Series: PermitAI™: Using Artificial Intelligence to Accel<br>Artificial Intelligence Outperforms Doctors In Drafting Hospital Discharge Notes<br>Prior Authorization in Medicaid: Regulating Artificial Intelligence - National H<br>Artificial intelligence for antibiotic discovery and design - Nature<br>Artificial Intelligence in Earth Science Data Systems - NASA Earthdata (.gov) |  |  |  |  |  |
| 6 | University / Era / Economic | 11 | 0.364 | withheld / 0.0 | university, use, artificial intelligence, artificial, intelligence | What role can artificial intelligence play in education? - Central Michigan Univ<br>Artificial intelligence (AI) for schoolwork - Britannica<br>Scholars consider how to use AI in education, without sacrificing learning - Joh<br>AI in African education: Benefits, risks & policy solutions - World Economic For<br>What parents should know as children turn to artificial intelligence for emotion |  |  |  |  |  |
| 7 | Daily / Decide / Help | 9 | 0.222 | withheld / 0.0 | ai, daily, news, decide, help | 98 per cent of scientists expect AI to accelerate scientific discoveries, OpenAI<br>AI is changing the world. College of Computing and Artificial Intelligence wants<br>Larson: AI’s math breakthroughs are a warning — pause the AI race now - Brown Da<br>AI needs a new vocabulary that takes into account the risk of humanizing artific<br>Why Artificial Intelligence May Never Be Truly Conscious, No Matter How Smart It |  |  |  |  |  |
| 8 | Bank / Good / Wrong | 9 | 0.333 | withheld / 0.0 | business, artificial intelligence, intelligence, artificial, bank | Artificial intelligence and the economy - Brookings<br>Artificial Intelligence: Why are traditional industries adopting it? - BBC<br>Artificial intelligence is already in your business - but is your business prote<br>Artificial Intelligence and Labor Market Reallocation - Federal Reserve Bank of <br>OPINION / BOX: Artificial Intelligence has good and bad aspects - The McDonald C |  |  |  |  |  |
| 9 | Herald / Daily | 6 | 0.333 | withheld / 0.0 | says, using, using artificial, news, artificial intelligence | A cyberattack using artificial intelligence targeted the EU in October, official<br>A cyberattack using artificial intelligence targeted the EU in October, official<br>A cyberattack using artificial intelligence targeted the EU in October, official<br>A cyberattack using artificial intelligence targeted the EU in October, official<br>A cyberattack using artificial intelligence targeted the EU in October, official |  |  |  |  |  |
| 10 | Breakthroughs / American / Economic | 5 | 0.6 | withheld / 0.0 | breakthroughs, technology, american, updates, economic | UKRI invests in 20 Turing AI Fellows to strengthen UK capability - UK Research a<br>Singapore updates AI strategy with aim to contribute globally valuable breakthro<br>The Once and Future Guilds - The Foundation for American Innovation<br>Building the Infrastructure Behind Medical Breakthroughs - Georgia Institute of <br>BHG Financial Celebrates 25 Years of Innovation with Women in Technology Panel a |  |  |  |  |  |
| 11 | Times / Hear / Know | 5 | 0.6 | withheld / 0.0 | times, updates, hear, know, experts | PODCAST: Where the artificial intelligence boom goes next - Reuters<br>Google is disrupting itself with its embrace of artificial intelligence - The Se<br>Tech experts say recent outages could be tied to artificial intelligence updates<br>U.S. bishops hear update on Church’s efforts to address AI - EWTN News<br>A.I. Has Changed How We Talk. Here Are the Words You Need to Know. - The New Yor |  |  |  |  |  |
