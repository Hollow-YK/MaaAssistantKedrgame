# MaaAssistantKedrgame AI Agent 编码指南

欢迎参与 MaaAssistantKedrgame 的开发！本指南旨在帮助 AI Agent 快速理解项目结构及编码规范，以提供更高质量的代码建议。

---

> [!CAUTION]
>
> 首要准则：**产出符合编码规范的代码**
>
> **`docs/dev/project-conventions`（项目规范）是代码产出的基准。AI 生成的代码必须符合规范，不应让用户事后纠正。**
>
> 1. **合规优先 + 主动提醒**：AI 应在用户指令可能违反规范时主动提醒，给出符合规范的替代方案，但不替代用户的最终判断。例如用户想"加个延迟"→ 提醒优先使用 `pre_wait_freezes` + 中间识别节点，但若用户确认确实需要硬延迟，则按用户意图执行；用户想"重试几次"→ 提醒分析根因、修补对应节点，而非盲目重试。
> 2. **产出即合规**：AI 生成的代码默认应符合规范，不需要用户手动修正违规写法。
> 3. **图像参数只提建议，值由用户定**：模板图、`roi`、OCR `expected` 等图像相关内容，AI **只能给出建议**（附上依据与大致位置）；**实际值必须由用户手动确认或提供**，AI 不得自行编造、猜测或从其它项目复制，也不得声称“识别已验证”。识别节点最终由用户在实机手动测试（见 [AI 使用规范](docs/dev/project-conventions/ai-usage.md)）。
> 4. **信息不足时标注而非瞎编**：缺少截图、ROI 等上下文时，AI 应基于已有信息写出初稿，并明确标注不确定的占位部分，要求用户补充。
> 5. **验证按需且真实**：本仓库没有单元测试套件，验证靠 schema 校验、Python 编译检查、文档构建和实机测试。改了 pipeline / interface 跑 `python tools/validate_schema.py ...`，改了 Python 跑 `python -m compileall agent tools`，改了文档跑 `cd docs && pnpm docs:build`；`maa-tools check` 等整套检查由 PR 的 CI（`.github/workflows/check.yml`）再跑一遍，跟进 CI 状态即可。**仅当用户明确要求时**才在本地先跑 `npx maa-tools check`。
> 6. 用户**不希望**看到你写完代码**不验证，不跑上述检查**就说“完成了”，**不创建分支**就改东西，这是严重违反开发规范的；只有完成并做好代码层面的检查，剩下的实机测试才交由用户。出现以上不规范的行为则失败。
> 7. **PR 元信息必须问清**：生成 PR 描述前**必须向用户询问本次使用的 Harness 与 AI 模型**，不得自行假设或编造；并据此加徽章、按 `.github/PULL_REQUEST_TEMPLATE.md` 勾选 AI 使用范围。
>
> **AI 的默认行为**
>
> | 用户意图 | AI 的默认做法 |
> | -------------------------------------- | ----------------------------------------------------------------------------------------------- |
> | 希望解决节点不稳定 | 增加中间识别节点或 `pre_wait_freezes` / `Verify` 节点，不引入硬延迟 |
> | 希望操作失败后自动恢复 | 分析失败根因（哪个节点、哪个识别不符合预期），修补对应节点，而非盲目重试 |
> | 未提供截图/界面信息就让 AI 写 Pipeline | 说明 Pipeline 强依赖界面信息，缺乏截图只能产出幻觉代码。要求提供截图、ROI、界面跳转关系后再编写 |
> | 让 AI 开发功能并直接提 PR | 先在对话中做增量辅助，由用户做架构设计、自行 review 后再决定是否提交 |
> | 让 AI 全权负责修 bug 不 review | 产出修复并说明改动逻辑，用户理解并 review 后再提交 |
> | 让 AI 在 Python Agent 里写大段流程控制 | 将流程逻辑留在 Pipeline JSON，Python 仅处理复杂算法，遵循「Pipeline 管流程，Python 管难点」 |
> | 整体识别一次然后连点多次 | 每步操作都有独立识别节点，遵循「识别 → 操作 → 再识别」 |
> | 代码产出完成 | 按改动类型执行对应检查与格式化（见「代码格式化与文档规范」），并写清留给用户的实机验证步骤 |
> | 改动任务、节点、Custom、option 或数据表 | 先检索 `docs/dev` / `docs/guide` / `docs/en` 是否已有对应页面，判断是否需要同步更新；需要则一并改 |
> | 为验证而生成临时测试文件 | 验证完成后删除，除非用户明确要求保留 |
> | 新增 / 修改 option 或 Pipeline 节点 | **不要**主动生成 option 的 `description`、Pipeline 的 `focus` 提示字段；`desc` 按 Pipeline 规范编写；仅当用户明确要求时再添加其它说明字段 |
>
> **核心原则：AI 产出的代码默认合规，用户无需事后纠正。**

---

## 协助用户贡献

用户向本仓库贡献时须遵守 [`docs/dev/quick-start.md`](docs/dev/quick-start.md)、[项目规范](docs/dev/project-conventions/README.md) 与 [PR 规范](docs/dev/project-conventions/pull-request.md)。AI 协助时：

- **设计归用户**：动手写代码前，确认设计决策由用户做出，并且用户不依赖你也能为其辩护。
- **分支先行**：开发前先切分支（`git switch -c feat/<简短功能名>`），不要直接在 `main` 上改动。
- **用户把关**：可以起草 PR 描述，内容要简洁、准确，交给用户确认后再提交；不要在用户不知情时自主提交 PR、发布评论。
- **回复归用户**：不要替用户撰写对 reviewer、维护者的回复；可以帮用户理解问题，但回复由用户本人来写。
- **首次贡献**：用户首次向本仓库贡献时，提醒其先阅读快速开始与项目规范。

## 项目概览

**MaaAssistantKedrgame**（MAK - 雪松小助手）是基于 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 开发的《雪松》游戏自动化工具。

- **主体流程**：用户可以选择若干 Task 来执行自动化任务，位于 `assets/resource/tasks` 目录。而 Task 会调用 Pipeline 中定义的 Node 来执行。Pipeline 是基于 JSON 的低代码实现，位于 `assets/resource/pipeline`。
- **复杂逻辑**：对于不便进行低代码实现的复杂的识别或操作逻辑，可通过 Python 编写的 Agent（`agent/custom`）来扩展实现。
- **配置入口**：`assets/interface.json` 定义了任务列表、控制器、资源及 Agent 启动项。

## 关键文件

- [`assets/resource/pipeline/`](assets/resource/pipeline/): 所有的 Pipeline 任务逻辑。
- [`assets/resource/image/`](assets/resource/image/): 识别所需的图片资源（基准分辨率 720p）。
- [`assets/resource/tasks/`](assets/resource/tasks/): 通用 UI 的任务定义（入口节点、选项、分组）。
- [`assets/resource/locales/interface/zh_cn.json`](assets/resource/locales/interface/zh_cn.json): 国际化本地化文件（任务名称、UI 文本等）。
- [`agent/custom/`](agent/custom/): Python 自定义 Action / Recognition / Sink；入口为 [`agent/main.py`](agent/main.py)。
- [`tools/`](tools/): schema 校验、场景跳转表校验、安装与 Android 打包脚本。
- [`docs/dev/README.md`](docs/dev/README.md): 中文开发者文档索引（阅读路线、文档目录）；英文镜像见 [`docs/en/dev/README.md`](docs/en/dev/README.md)。

## 编码规范

### 1. Pipeline 低代码规范

- **禁止无界面信息编写 Pipeline**：严禁在未向 AI 提供游戏界面截图、界面跳转逻辑等上下文的情况下，让 AI 直接编写 Pipeline。MaaFramework 的 Pipeline 强依赖游戏界面与业务逻辑，缺乏界面信息的 AI 只能依赖幻觉和项目已有代码拼凑，产出代码质量极低。充分的信息至少包括：每个识别节点需提供 `roi` 与模板图片，并说明界面间的跳转关系（从哪个界面、点击什么、跳转到何处）。不满足以上条件的 PR 将被维护者直接关闭。所以 AI 在遇到此类问题时要向用户请求。
- **协议合规性**：所有 Pipeline JSON 字段必须严格遵循 MaaFramework Pipeline 协议规范（版本以 `requirements.txt` 中的 `maafw` 与 `maatools.config.mts` 为准，当前 v5.14.0）。在新增或修改节点时，务必核对 `deps/tools/pipeline.schema.json`、字段名称、类型及取值范围。
- **状态驱动**：遵循“识别 -> 操作 -> 识别”的循环。严禁盲目使用 `pre_delay` / `post_delay`。约 5 秒以上的固定等待改用 `InterruptibleSleep` / `ClickAndSleep` custom action。
- **动作必须基于视觉识别**：不允许无 `recognition` 的固定坐标点击，也不允许只靠 `post_delay` 猜测页面到位后点击；确实必须使用坐标时，需在 PR 中说明原因并补充视觉识别条件。
- **高命中率**：尽可能扩充 `next` 列表，确保在第一轮截图（一次心跳）内命中目标节点。
- **原子化操作**：每一步点击或交互都应基于明确的识别结果，不要假设点击后的状态。
- **分辨率基准**：所有坐标和图片必须以 **720p (1280x720)** 为基准。
- **命名与 desc**：任务节点以任务名开头（如 `Award_...`），通用节点使用 `UI_` / `Status_` / `SceneDo_` / `AnySceneEnter_` 前缀，推荐 `Task_Enter:` / `Task_Verify:` / `Task_Click:` / `Task_Do:` / `Task_OCR:` 语义；业务节点写说明目的的 `desc`，不要重复字段名。

### 2. Python Agent 规范

- **职责分离**：Python Agent 仅用于处理 Pipeline 难以实现的复杂图像算法、运行时数据读取、跨多次识别的状态或框架无法表达的特殊交互。**禁止**在 Python 中编写大规模业务流程，流程控制应交由 Pipeline JSON 负责。
- **注册机制**：新增、重命名或删除自定义动作/识别时，使用 `@AgentServer.custom_action(...)` / `@AgentServer.custom_recognition(...)` 注册；新增模块时同步更新 `agent/custom/action/__init__.py` 的 `ACTION_MODULES`、`agent/custom/recognition/__init__.py` 的 `RECOGNITION_MODULES`，Sink 则更新 `SINK_MODULES`。入口只需在 `agent/main.py` 调用 `custom.register_all()`。
- **参数极简**：新增或修改 Custom Recognition / Action 时，`custom_recognition_param` / `custom_action_param` 应尽可能简单——用户未明确要求的参数不要自行添加，避免擅自设计大量接口。
- **停止响应**：长时间循环或等待必须响应停止。循环内定期检查 `stop_requested(context)`，等待用 `agent/custom/action/general.py` 的 `interruptible_sleep(context, seconds)`；收到停止请求后立即返回，不能等循环自然结束。
- **日志可读**：统一用 `log_message`（写 stderr，`level:消息` 前缀），不要用裸 `print`；关键分支应能从日志看出判断依据。
- **点击保护**：custom 中点击前必须先通过截图分析或 Pipeline 传递的识别结果确认界面与目标位置；不要写无保护的 `post_click(x, y)`。
- **异常退路**：失败时应返回可恢复状态，或把失败原因暴露给上层流程，不要在 custom 中隐藏大量页面跳转。

### 3. 数据表与 Schema 规范

- **数据表位置**：`agent/custom/action/scene_jump_map.json`（界面跳转图，Schema 在同目录）与 `assets/resource/stage/map.json`（选关地图分布表，Schema 为 `tools/schema/stage_map.schema.json`）。数据表支持 JSONC 注释，修改时保留原有注释风格。
- **Schema 注册**：新增或移动 schema 文件时，同步在 `.vscode/settings.json` 的 `json.schemas` 中登记 `fileMatch`，保证编辑器校验生效。
- **改动校验**：修改 `scene_jump_map.json` 后运行 `python tools/validate_scene_map.py`，确保引用到的 Pipeline 节点真实存在；修改 `assets/resource/**`、`tasks/**`、`interface.json` 后运行 `python tools/validate_schema.py ...`。
- **上游 Schema 边界**：`deps/tools/*.schema.json` 来自 MaaFramework，由同步工作流维护，**不要手改**；需要项目自定义时，把 schema 放在 `tools/schema/` 或数据文件旁。
- **参数同步**：删除或重命名数据表字段时，一并清理不再使用的 Schema 规则与 `$ref`，不要留下无主字段。

### 4. 资源维护与任务新增

- **接口定义合规性**：`assets/interface.json` 必须符合 MaaFramework 项目接口 V2（见下方相关文档链接）规范。
- **任务文件**：新增任务应在 `assets/resource/tasks/<TaskName>.json` 中声明，并在 `assets/interface.json` 的 `import` 内添加该文件，而不是直接在 `interface.json` 里写 `task` / `option`；`entry` 必须指向真实存在的 Pipeline 节点。
- **国际化同步**：新增任务或选项时，必须在 `assets/resource/locales/interface/zh_cn.json` 中补齐对应 key，任务/选项使用 `$task.xxx.label`、`$option.xxx.description` 等占位，不要直接把中文写进 tasks JSON。
- **截图效率**：新增识别节点前先检查 `UI_` / `Status_` / `SceneDo_` 是否已有可复用节点，避免重复截图和重复识别。

### 5. 文档同步检查

功能改动时，必须判断是否需要同步更新文档；需要时一起完成，不能留给 reviewer 或用户事后补。

- **改动前先查**：动手前用任务名、`custom_action` / `custom_recognition` 名、option key、节点名前缀或任务标签，在 `docs/dev/`、`docs/guide/`、`docs/en/`、`README.md` 中检索是否已有页面覆盖该功能；先看 [`docs/dev/README.md`](docs/dev/README.md) 的目录索引，不要凭印象新建页面。
- **改动后复查**：功能、参数、数据表字段、行为或用户可见文案变化时，逐项核对已有页面里的命令、字段名、参数表和流程描述是否仍然成立。
- **按改动类型定位文档**：

| 改动内容 | 需要检查的文档 |
| --- | --- |
| 任务、选项、分组（`assets/resource/tasks/**`、`interface.json`、locale key） | `docs/dev/tasks-and-nodes/tasks/<TaskName>.md`、`docs/guide/features/<feature>.md`、`docs/dev/project-conventions/ProjectInterface.md` |
| Pipeline 节点、通用节点、跳转与流程约定 | `docs/dev/tasks-and-nodes/{common-nodes,any-scene}.md`、`docs/dev/tasks-and-nodes/README.md`、`docs/dev/project-conventions/pipeline.md` 及对应任务页 |
| Custom Action / Recognition 的参数或行为 | `docs/dev/tasks-and-nodes/custom/<name>.md`、`docs/dev/tasks-and-nodes/custom/README.md` |
| 数据表字段（`scene_jump_map.json`、`assets/resource/stage/map.json`） | 引用该表的 custom 页面（如 `custom/scene-jump.md`、`custom/stage-select.md`） |
| 开发环境、校验命令、CI、Android 打包 | `docs/dev/quick-start.md`、`docs/dev/android.md`、`docs/dev/docs-site.md` |
| 用户可见功能变化 | `docs/guide/features/**`、`docs/guide/quickstart/**`、`README.md` 功能一览 |
| 文档站新增页面 | `docs/.vuepress/theme.ts` 的导航/侧边栏，以及 `docs/dev/README.md` 索引 |

- **中英文同步**：`docs/en/` 是镜像目录，改动中文页面时尽量同步英文页；英文页暂不存在时，至少更新中文页，并在 PR 中说明英文待补。
- **无需更新也要说明**：确认改动不涉及文档后，在交付说明中写明“已检查文档，无需更新”及原因，不要沉默跳过。
- **文档本身也受规范约束**：按 `docs/.markdownlint.yaml` 与「6. 代码格式化与文档规范」处理，并遵循 [AI 使用规范](docs/dev/project-conventions/ai-usage.md) 与 [PR 规范](docs/dev/project-conventions/pull-request.md)。

### 6. 代码格式化与文档规范

- **Prettier 约束**：所有 JSON、YAML 文件必须遵循 `.prettierrc` 的配置。
- **关键规则**：
  - 缩进宽度以 `.prettierrc` 为唯一准则，通常是 4 个空格。
  - 数组格式受 `prettier-plugin-multiline-arrays` 插件影响，数组元素必须换行排列（阈值为 1）。
  - 提交前请务必执行格式化，确保代码风格统一。
- **Python 约束**：使用 Black 格式化（`.vscode/settings.json` 已配置 `ms-python.black-formatter`），保持 4 空格缩进。
- **Markdown 约束**：新增、修改 `.md` 前先读 [`docs/dev/README.md`](docs/dev/README.md) 与相邻页面风格，按 `docs/.markdownlint.yaml` 规则处理；文档站是 VuePress，新增页面需更新 `docs/.vuepress/theme.ts`，中英文文档（`docs/` 与 `docs/en/`）尽量一起改。

## 审查重点

在审查代码（Review）时，请重点关注以下事项：

- **协议字段校验**：检查 Pipeline 和 Interface JSON 中的字段是否合法，是否存在拼写错误或使用了协议不支持的属性。参考 `deps/tools/*.schema.json`。
- **禁止硬延迟**：检查是否出现了不必要的 `pre_delay`, `post_delay`, `timeout`。应优先考虑增加中间识别节点或使用 `Verify` 节点；长等待改用 `InterruptibleSleep` / `ClickAndSleep`。
- **截图效率**：检查 `next` 列表是否足够完善。理想情况下，应能覆盖当前操作后所有可能的预期画面，实现“一次心跳，立即命中”。
- **坐标合法性**：所有新定义的 `roi` 或 `target` 坐标必须基于 **1280x720** 分辨率。
- **点击前识别**：检查是否存在无识别条件的固定坐标点击，或只靠 `post_delay` 猜测页面到位的点击。
- **节点命名与 desc**：检查任务节点是否以任务名开头、通用节点是否使用约定前缀，业务节点是否写了说明目的的 `desc`。
- **代码格式化**：确保 JSON/YAML 符合 `.prettierrc` 规范，特别是缩进与数组换行；Python 符合 Black。
- **文档同步**：功能改动是否先检索并核对了 `docs/dev`、`docs/guide`、`docs/en` 中的对应页面，需要时同步更新；无需更新时是否在 PR 中说明理由；Markdown 是否符合 `docs/.markdownlint.yaml`，中英文是否尽量一起改。
- **国际化缺失**：检查新增任务/选项是否在 `assets/resource/locales/interface/zh_cn.json` 中配置了文本，且没有把中文硬编码进 tasks JSON。
- **OCR 完整文本**：OCR 节点的 `expected` 默认必须写完整文本，禁止为了"图省事"写片段。仅当 OCR 引擎对完整文本识别不稳定，确需截断/正则才能稳定命中时，才允许写片段，此时必须在数组上方用普通 JSON 注释保留**完整原文**，方便审查与多语言对照。
- **逻辑边界**：检查 Pipeline 是否处理了异常情况（如弹窗阻断）。每一步点击后都应有相应的识别验证。
- **Python 职责界限**：审查 `agent/custom` 中的代码是否包含本应由 Pipeline 处理的业务逻辑；确保长循环响应停止、日志可读、点击有识别保护。
- **数据表同步**：修改 `scene_jump_map.json` / `assets/resource/stage/map.json` 时，确认 schema、引用节点与 `tools/validate_scene_map.py` 校验结果都一致。
- **配置文件同步**：若修改了任务列表，务必确认 `assets/resource/tasks/<TaskName>.json` 与 `assets/interface.json` 的 `import` 已正确更新。

## 相关文档链接

建议调取以下文档（通过读取文件或使用工具访问网页）以辅助理解和开发：

- [MaaFramework Pipeline 协议规范](https://maafw.com/docs/3.1-PipelineProtocol)
- [MaaFramework 项目接口 V2](https://maafw.com/docs/3.3-ProjectInterfaceV2)
- [MaaAssistantKedrgame 开发者文档（中文索引）](docs/dev/README.md) · [English index](docs/en/dev/README.md)
- [快速开始](docs/dev/quick-start.md)
- [Pipeline 规范](docs/dev/project-conventions/pipeline.md)
- [PR 规范](docs/dev/project-conventions/pull-request.md)
- [AI 使用规范](docs/dev/project-conventions/ai-usage.md)
- [安卓打包](docs/dev/android.md)
