# Silver Academy Emma Codex Pet Progress Report

更新时间：2026-07-22

## 当前结论

`Silver Academy Emma` 的正式 Codex Pet 制作已经完成主要视觉生成和 v2 spritesheet 组装。

当前状态：
- 角色主参考图已确定。
- 标准 9 行动作已生成、修复并通过结构检查。
- 16 方向视线行已生成并组装进 v2 spritesheet。
- `spritesheet-extended.webp` 已通过 v2 atlas 结构验证。
- 透明边缘清理已通过。
- 方向盲测图已生成，但盲测分类、语义 JSON、最终 QA 和安装打包尚未完成。

## 角色最终设定

角色名：`Silver Academy Emma`

角色方向：
- 半写实 Q 版学院风 Codex Pet。
- 约 3 头身，小尺寸可读。
- 保留 Emma Myers / Enid 气质参考，但作为原创桌面宠物角色处理。

保留的识别特征：
- 银金色短卷 bob 发型。
- 粉色和蓝色发尾色块。
- 明亮蓝色眼睛。
- 紫黑条纹学院制服。
- 白色衬衫领。
- 黑色蝴蝶结。
- 紫色内搭/裙装。
- 不可读金色盾形徽章。
- 手持蓝色书本。
- 纤细但稳定的腿部比例。

为小尺寸精灵动画做的简化：
- 发丝细节简化为大块稳定发束。
- 制服条纹减少为较粗的深紫/黑色块。
- 徽章只保留金色盾形，不保留文字或可读标识。
- 书本保持简单蓝色块状，固定在手臂附近。
- 动作尽量依赖重心、眼神、头部和手臂变化，不使用复杂特效。

## 已完成内容

### 1. 参考图与运行目录

已完成：
- 已将用户确认的参考图复制到工作区：
  - `D:\Project\emma\codex-pet-runs\silver-academy-emma\approved-reference.png`
- 已创建正式运行目录：
  - `D:\Project\emma\codex-pet-runs\silver-academy-emma\run`
- 已生成 hatch-pet 运行清单：
  - `run\imagegen-jobs.json`
  - `run\pet_request.json`
  - `run\prompts\...`
  - `run\references\layout-guides\...`

### 2. 主角色 Base

已完成：
- 已生成正式 base 图。
- 已写入：
  - `run\decoded\base.png`
  - `run\references\canonical-base.png`
- `base` job 已标记为 `complete`。

### 3. 标准动作行

已完成 9 个标准动作行：
- `idle`
- `running-right`
- `running-left`
- `waving`
- `jumping`
- `failed`
- `waiting`
- `running`
- `review`

对应用户语义映射：
- `idle`：待机，轻微呼吸和眨眼。
- `running-right` / `running-left`：行动中，左右方向移动。
- `running`：Thinking / 输入中 / 处理中。
- `jumping`：Success / 完成任务。
- `failed`：Blocked / 卡住 / 失败。
- `waiting`：等待用户输入或确认。
- `review`：查看、检查结果。
- `waving`：友好问候动作。

已修复的问题：
- `failed` 最初按 6 帧生成，但正式规格需要 8 帧，导致抽帧时出现空槽。已重做为 8 帧。
- `waving`、`jumping`、`running` 初版在部分槽位里出现两个角色。已重做，修复为每槽一个角色。

标准动作验证：
- 抽帧通过。
- `inspect_frames.py` 结构检查通过。
- 已生成中间 spritesheet：
  - `run\final\spritesheet.png`
  - `run\final\spritesheet.webp`
- 已生成标准动作 contact sheet：
  - `run\qa\contact-sheet.png`
- 已生成标准动作 GIF 预览：
  - `run\qa\previews\*.gif`

### 4. Look Mechanics

已完成：
- 已写入方向视线机制说明：
  - `run\qa\look-mechanics.md`

核心设定：
- 眼睛先动。
- 眼睑和眉毛跟随。
- 头颈小幅转动。
- 身体、脚、书本保持稳定。
- 不使用整个人旋转、脸部拉伸或替换眼睛来制造方向。

### 5. 四方向锚点

已完成：
- 已生成 `look-cardinals`：
  - `000 up`
  - `090 screen-right`
  - `180 down`
  - `270 screen-left`
- 已抽取四方向锚点：
  - `run\decoded\look-anchors\000.png`
  - `run\decoded\look-anchors\090.png`
  - `run\decoded\look-anchors\180.png`
  - `run\decoded\look-anchors\270.png`
- 已组合 approved anchor strip：
  - `run\decoded\look-anchors-approved.png`
- 锚点结构检查通过：
  - `run\qa\cardinal-anchors.json`

### 6. 16 方向视线行

已完成：
- `look-row-9` 已生成并注册：
  - 方向：`000` 到 `157.5`
  - 文件：
    - `run\decoded\look-row-9.png`
    - `run\qa\look-row-9-registered.png`
    - `run\qa\look-row-9-registration.json`
- `look-row-10` 已生成并修复：
  - 方向：`180` 到 `337.5`
  - 文件：
    - `run\decoded\look-row-10.png`

已修复的问题：
- `look-row-10` 前几版把 `left` 半圆生成成了朝画面右侧。
- 已多次重做并最终修正为左半圆：
  - `270 left` 现在是鼻尖朝画面左侧的侧脸。
  - `202.5` 到 `337.5` 形成左半圆过渡。

### 7. v2 Extended Spritesheet

已完成：
- 已组装 v2 extended atlas：
  - `run\final\spritesheet-extended.png`
  - `run\final\spritesheet-extended.webp`
  - `run\final\spritesheet-extended.json`

验证结果：
- `validate_atlas.py --require-v2` 通过。
- 输出尺寸正确：
  - `1536 x 2288`
  - 8 列 x 11 行
  - `spriteVersionNumber: 2`
- 无结构错误。
- 无透明 RGB residue。

透明边缘处理：
- 已运行 chroma despill。
- 结果通过：
  - `run\qa\chroma-despill-extended.json`

### 8. QA 产物

已生成：
- 标准动作 contact sheet：
  - `run\qa\contact-sheet.png`
- v2 extended contact sheet：
  - `run\qa\contact-sheet-extended.png`
- 方向 QA 图：
  - `run\qa\look-directions.png`
- 方向连续性报告：
  - `run\qa\look-continuity.json`
- 方向盲测图：
  - `run\qa\direction-blind-pairs.png`
- 方向盲测答案键：
  - `run\qa\direction-blind-answer-key.json`

当前 QA 观察：
- 标准动作行已经没有多角色重影。
- 方向图中 `000 up`、`090 right`、`180 down`、`270 left` 可读。
- `337.5 -> 000` 存在连续性 warning，但目检更像左上侧脸回到正面向上的自然过渡，不是反转或错象限。

## 后续待完成

### 1. 盲测方向分类

待完成：
- 让 3 个独立盲测检查者只查看：
  - `run\qa\direction-blind-pairs.png`
- 每个检查者输出分类 JSON。
- 保存为：
  - `run\qa\direction-blind-verdicts-1.json`
  - `run\qa\direction-blind-verdicts-2.json`
  - `run\qa\direction-blind-verdicts-3.json`

### 2. 合并并验证盲测结果

待完成：
- 运行：
  - `combine_direction_blind_verdicts.py`
  - `validate_direction_blind_verdicts.py`
- 生成：
  - `run\qa\direction-blind-verdicts.json`
  - `run\qa\direction-blind-validation.json`

如果盲测只有中间方向 warning，且标签方向图目检确认没有错象限，可以记录为可接受 warning。

### 3. 写方向语义 JSON

待完成：
- 写入完整 16 方向语义检查：
  - `run\qa\direction-semantics.json`

需要覆盖：
- `000 up`
- `022.5 up-right`
- `045 up-right`
- `067.5 up-right`
- `090 right`
- `112.5 down-right`
- `135 down-right`
- `157.5 down-right`
- `180 down`
- `202.5 down-left`
- `225 down-left`
- `247.5 down-left`
- `270 left`
- `292.5 up-left`
- `315 up-left`
- `337.5 up-left`

### 4. 最终视觉 QA

待完成：
- 检查以下文件：
  - `run\qa\contact-sheet.png`
  - `run\qa\contact-sheet-extended.png`
  - `run\qa\look-directions.png`
  - `run\qa\previews\*.gif`
  - `run\qa\look-continuity.json`
  - `run\final\validation-extended.json`
  - `run\qa\chroma-despill-extended.json`
- 确认：
  - 同一角色身份一致。
  - 无错帧、空帧、裁切。
  - 无多角色重影。
  - 无错误方向。
  - 无不允许的漂浮特效。
  - 动作语义符合 Codex Pet 标准。

### 5. 如有 warning，记录接受或返修

待完成：
- 如果盲测或连续性报告只出现轻微 warning，可写：
  - `run\qa\blind-review-resolution.json`
- 如果出现硬失败，例如 cardinal 方向错误、错象限、明显反转，则需要重新生成对应整行。

当前已知需要重点关注：
- `337.5 -> 000` 的连续性 warning。
- 需要最终确认它是否只是可接受的从左上侧脸回到正面向上的变化。

### 6. 打包安装为 Codex Pet

待完成：
- 将最终通过 QA 的 spritesheet 复制到 Codex pet 目录：
  - `%CODEX_HOME%\pets\silver-academy-emma\spritesheet.webp`
- 写入：
  - `%CODEX_HOME%\pets\silver-academy-emma\pet.json`
- `pet.json` 必须包含：
  - `spriteVersionNumber: 2`
  - `spritesheetPath: "spritesheet.webp"`

### 7. 生成 run summary

待完成：
- 写入：
  - `run\qa\run-summary.json`

应记录：
- 最终 spritesheet 路径。
- validation 文件。
- chroma despill 文件。
- contact sheet。
- direction sheet。
- blind validation。
- continuity report。
- package 路径。

## 重要文件索引

运行目录：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run`

最终 spritesheet 当前候选：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\final\spritesheet-extended.webp`

v2 验证：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\final\validation-extended.json`

透明边缘清理：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\chroma-despill-extended.json`

标准动作预览：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\contact-sheet.png`
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\previews`

v2 总览：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\contact-sheet-extended.png`

方向 QA：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\look-directions.png`
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\look-continuity.json`

盲测材料：
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\direction-blind-pairs.png`
- `D:\Project\emma\codex-pet-runs\silver-academy-emma\run\qa\direction-blind-answer-key.json`

## 下一步建议

建议下一步从盲测方向分类开始。

执行顺序：
1. 生成 3 份独立盲测 verdict JSON。
2. 合并并验证盲测结果。
3. 写 `direction-semantics.json`。
4. 处理或接受轻微 warning。
5. 打包到 Codex pet 目录。
6. 写 `run-summary.json`。
