# AI Use Log

Course: Capstone Project (Astana IT University), instructor Zunimova Gulnaz
Student: Ibrayev Ansar, SE-2424 (individual submission)
Project: Development of a Mobile Recommender System for Identifying Obesity Factors and Personalized Weight Management

This log records the key prompts given to AI tools and what their output was used for. It is updated for every assignment.
The AI Use Statement in each report refers to this file.

---

## Entry 1 — PA1 "Problem Definition and Related Work"

| | |
|---|---|
| **Date** | 20 December 2026 |
| **Tool** | Claude (Anthropic), Claude app |
| **Assignment** | Assignment 1 / PA1 (30 points), Moodle deadline 21 December 2026 00:00 |
| **Inputs given to the tool** | Assignment_1.docx (task text and criteria); public repository https://github.com/AnsarIbrayev/DiplomaProjects; YouTrack board https://yeralytemir.youtrack.cloud/projects/DOA |
| **Output** | Draft of the PA1 report (Word and PDF), sections ordered as listed on the Moodle assignment page; this log; a Russian defence cheat sheet; a pre-submission checklist |

### Prompt 1.1 — task (verbatim, original language)

> Помоги мне сделать индивидуальное задание по курсу Capstone Project (Astana IT University, преподаватель Zunimova Gulnaz): "Assignment 1 / PA1 – Problem Definition and Related Work" (30 баллов). Дедлайн в Moodle — сегодня, 21 Dec 2026 00:00. Текст задания и критерии — в приложенном Assignment_1.docx: прочитай полностью и выполни каждый пункт A, B, C, разделы 3–4 и критерии из раздела 6.
>
> Я: Ibrayev Ansar, группа SE-2424. Проект — мой диплом "Development of a Mobile Recommender System for Identifying Obesity Factors and Personalized Weight Management". В дипломе команда из 3 человек (я — project manager / analyst), но этот курс я сдаю ИНДИВИДУАЛЬНО.
>
> Главный источник — публичный репозиторий https://github.com/AnsarIbrayev/DiplomaProjects. Склонируй и прочитай: README.md, docs/proposal/proposal.md, docs/research/existing-systems.md, docs/research/literature-review.md, docs/research/relevance-summary.md, docs/research/survey/results.md, docs/architecture/technology-comparison.md, docs/requirements/requirements.md, docs/evaluation/evaluation-plan.md, docs/project-management.md. Таск-борд: YouTrack https://yeralytemir.youtrack.cloud/projects/DOA
>
> Что должно быть в отчёте:
> A) Problem, users/stakeholders, relevance + evidence (только из репо и реальных источников), чёткое разделение problem vs solution, aim + specific objectives, constraints. Week 1 Charter я не сдавал и фидбека не получал — собери обновлённый charter из proposal и честно укажи, что Week 1 feedback не было. Фидбек не выдумывай.
> B) 3–5 источников/решений (смесь 2–3 существующих приложений и 1–2 исследований из existing-systems.md и literature-review.md), пометка "proposed, to be confirmed with instructor and supervisor". Сначала общие критерии сравнения, потом comparison matrix по шаблону из задания, synthesis, practical limitation (gap не выдумывать; нет данных — "unknown"). Baseline — self-monitoring-only версия того же приложения (control arm): обоснуй честность сравнения и метрики. Обоснование стека (Flutter, FastAPI, PostgreSQL, rule engine) против альтернатив и trade-offs, со ссылками на Richards & Ford, Fundamentals of Software Architecture (2020), ch. 2, 4–5, 18 (без выдуманных цитат).
> C) In-scope / out-of-scope, constraints, MVP, реально выполнимый мной за 150 часов этого курса, success criteria таблицей (metric, target, verification method), результаты не выдумывать.
> + Prior-work snapshot: что было сделано до курса (pre-defense 1, 24 Oct 2026: документы, кликабельный Flutter-прототип) и что делаю в рамках курса. Contribution statement. Ссылки на repo и YouTrack. References в IEEE только реальные, с DOI/URL. Каждую ссылку проверь, что открывается; непроверяемые замени.
>
> Порядок работы:
> 1. Прочитай всё и пришли мне ОДНИМ коротким сообщением до 5 решений на подтверждение, к каждому свой вариант по умолчанию: источники, критерии, baseline, MVP на 150 ч, 3–4 ключевые метрики. Я отвечу "ок" или поправлю.
> 2. Затем сделай всё за один заход: отчёт на английском в Word (.docx) и PDF, с титульным листом, таблицами и нормальным оформлением.
> 3. Отдельно дай: (а) содержимое docs/ai-log.md с ключевыми промптами (я закоммичу сам); (б) шпаргалку к защите на русском: проблема, критерии, baseline, стек, scope + 8 вероятных вопросов с короткими ответами; (в) чек-лист "что проверить руками перед сдачей".
>
> AI Use Statement в отчёте — честный. Инструмент — Claude (Anthropic). Claude: черновик текста и таблиц на основе материалов дипломного репозитория, оформление, первичная проверка ссылок. Я: выбор источников, baseline, MVP и метрик (шаг 1), проверка ссылок и фактов по чек-листу, финальные правки. В "что я проверил" пиши только то, что есть в чек-листе и что я реально сделаю.

### Step 1.2 — decisions proposed by Claude, confirmed by me

Claude read the assignment, both repositories and the YouTrack board, and proposed five decisions with a default for each. I answered "Окей" (accepted all defaults).

| # | Decision | Accepted default |
|---|---|---|
| 1 | Sources (5) | MyFitnessPal, Noom, TayQazan Tracker (apps); SMARTER trial (Burke 2022); eNutri trial (Zenun Franco 2022) |
| 2 | Common criteria (6) | K1 personalization mechanism; K2 joint nutrition + activity, factor identification; K3 explainability, guideline constraints, safety; K4 evidence and comparator; K5 local context; K6 engagement definition and measurement |
| 3 | Baseline | Same app in self-monitoring-only mode (FR-31); arm comparison only in the diploma pilot after the course; for SQ1 the reference is the hard constraints HC1–HC4 |
| 4 | MVP (150 h) | Rule base v1 (35 h), evaluator + rule trace + independent checker (35 h), 200 synthetic profiles + verification report (25 h), thin FastAPI + PostgreSQL service with arm flag (25 h), Flutter "Plan/Why" link (10 h, stretch), reports and defences (20 h) |
| 5 | Key metrics | Constraint compliance 100%; explanation completeness 100%; reproducibility (identical hash) and fault detection (100%); baseline isolation (0 recommendations for control/ineligible) |

Facts reported by Claude in that step: two repositories exist (DiplomaProjects and DiplomaProject); no commits after 24 Oct 2026; YouTrack DOA-16 … DOA-31 in Backlog.

### Step 1.3 — generation

> Окей, что дальше делать? Что от меня требуется дальше? Или что нужно делать еще?

Claude then produced the report, this log, the cheat sheet and the checklist.

### Step 1.4 — revisions requested by me

- Formatting changed to match my other submissions: header block instead of a title page, all text black.
- Sections reordered and renamed to match the list on the Moodle assignment page.
- This log appended to the PDF as Appendix A.

### What the AI output was used for

| Part of the PA1 report | AI contribution | My contribution |
|---|---|---|
| 1 Problem Definition and Objectives (charter, prior work) | Draft text and tables from the proposal, relevance summary and requirements | Confirmed facts; final edits |
| 1.8–1.10 Prior work, repository links | Draft from pre-defense package, git history and YouTrack API | Checked task owners and statuses in YouTrack |
| 2 Related Work; 3 Baseline Selection; 4 Technology Stack Justification | Draft criteria, per-source analysis, matrix, synthesis, baseline, stack table | Chose sources, criteria and baseline (step 1.2); checked figures against abstracts and listings |
| 5 Project Scope and Success Criteria | Draft MVP table, success criteria | Chose MVP and metrics (step 1.2) |
| 6 Contribution statement, AI Use Statement | Draft | Kept only the checks I actually did |
| References | IEEE formatting; initial link/DOI check (Crossref metadata, App Store listings, documentation pages) | Opened every link before submission |

### Reference check performed by the AI (initial, 20 Dec 2026)

- DOI metadata confirmed through Crossref: 10.2196/81070, 10.2196/38243, 10.2196/29088, 10.7326/M13-3005, 10.2196/17842, 10.2196/18237, 10.2196/mhealth.9838, 10.2196/82276, 10.1177/02601060251329070, 10.1159/000528083, 10.3390/medicina61111913, 10.2196/18035.
- Abstract figures checked: SMARTER (Europe PMC), Noom DPP RCT (JMIR page), eNutri (PubMed / repository abstracts).
- Pages checked: WHO fact sheet; World Obesity ranking table (Kazakhstan value changed to 24.63% in the 9 Dec 2026 update; the repository still says 21.8%); App Store KZ listings of MyFitnessPal, Noom, TayQazan Tracker; O'Reilly page of Richards & Ford (chapter titles); Flutter, pub.dev `health`, FastAPI, Firestore locations, PostgreSQL, MongoDB SSPL FAQ, Drools documentation.
- Could not be verified: adilet.zan.kz page of the Law on Personal Data (page needs JavaScript). It was not cited; the report refers to requirement NFR-06 instead.

---

## Entry 2 — PA2 "Project Plan, Requirements and Design"

| | |
|---|---|
| **Date** | 26 December 2026 |
| **Tool** | Claude (Anthropic), Claude app |
| **Inputs given to the tool** | Assignment 2 text; PA1 report; this repository; Figma plugin file of the team design |
| **Output** | Draft of the PA2 report; PoC code in `poc/`; C4 diagrams; presentation draft (Canva); defence speech |

### Key prompts (original language, shortened)

> Нужно сделать этот ассайнмент, давай обсудим этот предмет и ассайнмент, что нужно делать [...] Я делаю соло [...] нужно делать единую презентацию для 1, 2 ассайнментов [...] Задай сперва несколько вопросов чтобы уточнить все моменты ассайнмента.

> Дай спич для презентации на русском. Хочу понять что я хочу сказать и хочу понять каждый слайд моей презентации.

> У нас же репорт двух ассайнментов прям 100% соответствуют требованиям да? [...] Если нет, есть шанс изменить репорт 2 ассайнмента.

### What the AI output was used for

| Part | AI contribution | My contribution |
|---|---|---|
| Report | Draft text, tables, estimates and risk ratings | Confirmed scope; answered clarifying questions; review |
| PoC v1.0.0 (commit 2ef47f3) | Rules, engine, checker, tests, runner | Committed to the repository |
| PoC v1.1.0 | Review against the SRS; added reason, ranking order, blocking of violating plans, referral message, demo, 6 tests; corrected rule sources | Committed to the repository |
| Presentation and speech | Draft | Edited the slides; presented and defended |

## Planned entries

- Course MVP code (W1–W5): one entry per work session with the prompt, the files changed and the tests that verify them.
