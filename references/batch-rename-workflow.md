# 全局角色改名工作流

## 适用场景

用户确认接受角色改名建议后，将改名落地到全项目（`~/novels/<书名>/` 下的所有文件）。

## 选择方法的原则

| 用户表述 | 用哪个方法 | 理由 |
|:---------|:----------|:-----|
| 「都有」「全部改成」「全改」 | **方法C** | 用户不想区分上下文，全部替换 |
| 「对话中的改」「称呼主角的改」 | **方法B** | 需要保留名字概念/对仗句 |
| 用户先看了旧名分布列表 | 听用户指示 | 用户看到了具体位置再决定 |

> **教训：** 如果用户说「全部改成」，**直接使用方法C**。先做方法B的智能保留再问用户是否改剩下的，多花一轮时间。用户通常要的就是全改。

---

## 方法A：全名替换（sed）

**适用场景：** 改全名（姓+名），如 江美兰→张美静。全文统一替换，无需区分上下文。

### 1. 备份

```bash
cd ~/novels/<书名>
tar czf /tmp/novel_backup_$(date +%s).tar.gz .
```

### 2. 批量替换（sed）

```bash
# ⚠️ 顺序规则：先长后短，避免部分匹配
# 同名前缀的两组，先改长的再改短的

# 示例：江美兰(3字) → 必须在江美舒(3字共同前缀) 之前
find . -name "*.md" -type f -exec sed -i 's/OLD_LONG/新名/g' {} +
find . -name "*.md" -type f -exec sed -i 's/OLD_SHORT/新名/g' {} +

# 独立名，顺序无关
find . -name "*.md" -type f -exec sed -i 's/OLD/新名/g' {} +
```

### 3. 验证零残留

```bash
echo "=== 新名统计 ==="
grep -c "新名1\|新名2" foundation/*.md
echo "=== 旧名残留 ==="
grep -rn "旧名1\|旧名2" --include="*.md" . || echo "✅ 零残留"
```

### 4. 非 md 文件检查

`state.json` 中的角色名如果包含在文件引用路径或 metadata 中，需要额外处理：

```bash
grep "旧名" state.json runtime/* 2>/dev/null || echo "✅ 非 md 文件无残留"
```

---

## 方法B：裸称替换（Python 批处理脚本，智能保留）

**适用场景：** 全名已改完（方法A），但对话/叙述中仍用裸称（无姓）称呼角色。例如「江美舒→张美欣」全名替换后，对话中的「美舒」→「美欣」。

**为什么不能用 sed：** 裸称可能与其他角色名重复（如「美舒」也是妹妹的原名），某些上下文需要保留（如「美舒就是美舒，美兰就是美兰」是对仗句式）。sed 无上下文判断能力。

### 1. 分析旧名在文件中的分布

```bash
grep -rn "旧名" --include="*.md" . | grep -v "revision/"
```

确定哪些是对话称呼主角（须改）、哪些是提到角色本人/名字概念（须保留）。

### 2. 编写 Python 脚本

```python
#!/usr/bin/env python3
"""
批量替换"旧名裸称"→"新名裸称"，智能保留名字概念上下文。
"""
import os, re

BASE = os.path.expanduser("~/novels/<书名>")

files = [
    "chapters/ch_01.md", "chapters/ch_02.md",  # 实际从 grep 结果列出
]

# 保留规则——这些上下文中的旧名不应替换
KEEP_PATTERNS = [
    r'旧名就是旧名',          # 身份对仗句
    r'旧名是旧名',
    r'另一个旧名和旧名',      # 双胞胎名字概念对（如「美舒和美兰」）
    r'旧名和另一个旧名',
    r'说的是旧名',            # 引述旧名字
    r'说我是旧名',
    r'「旧名」',              # 带引号的名字引用
    r'旧名的照片',
]

def should_keep(line, match_pos, match_end):
    """精准判断这个位置的旧名是否该保留。用位置周围 snippet，而非整行判断。"""
    start = max(0, match_pos - 5)
    end = min(len(line), match_end + 5)
    snippet = line[start:end]
    for pat in KEEP_PATTERNS:
        if re.search(pat, snippet):
            return True
    return False

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    changes = 0
    kept = 0
    new_lines = []
    for line in lines:
        new_line = line
        matches = list(re.finditer(r'旧名', new_line))
        for m in reversed(matches):
            if should_keep(new_line, m.start(), m.end()):
                kept += 1
            else:
                new_line = new_line[:m.start()] + '新名' + new_line[m.end():]
                changes += 1
        new_lines.append(new_line)
    if changes > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
    return changes, kept

total_c, total_k = 0, 0
for fname in files:
    fp = os.path.join(BASE, fname)
    if not os.path.exists(fp):
        continue
    c, k = process_file(fp)
    total_c += c; total_k += k
    if c or k:
        print(f"  {fname}: 改{c}处, 保留{k}处")
print(f"\n总计: 改{total_c}处, 保留{total_k}处")
```

### 3. 运行脚本

```bash
python3 ~/novels/<书名>/revision/rename-v2.py
```

### 4. 验证关键位置

用 `read_file` 检查以下典型上下文：

| 上下文模板 | 期望结果 | 说明 |
|:-----------|:---------|:-----|
| 「旧名你醒了？」 | 改为「新名」 | 对话称呼主角 |
| 「旧名和另一个旧名是双胞胎」 | 保留 | 双胞胎名字概念 |
| 「旧名就是旧名，另一个旧名就是另一个旧名」 | 保留 | 身份对仗句 |
| 「梁家又没见过旧名」 | 改为「新名」 | 提到姐姐/妹妹本人 |
| 「他叫的是「旧名」」 | 保留 | 引述旧名字 |

### 5. 记录到 fix-log.md

在 `revision/fix-log.md` 增加裸称改名记录：

```markdown
### ✅ 裸称「旧名→新名」
**操作**：对话/叙述中裸称旧名替换为新名
**文件**：ch_01.md, ch_02.md, ...（具体改了哪些文件）
**工具**：Python 批处理脚本（revision/rename-v2.py）
**结果**：改N处，保留M处（名字概念/对仗句）
```

---

## 方法C：全局无例外替换（用户偏好模式）

**适用场景：** 用户明确要求「全部改完，不留任何例外」。之前的 KEEP_PATTERNS 策略可能过于保守。

### 什么时候用

- 用户说「全部改成」「全部改完无例外」「保留错了要改的」
- 用户上次被问「哪里保留」时选择了把保留的也改掉
- 不确定时，**先用 `grep -rn` 列出所有旧名位置让用户看一眼**，用户确认「全改」即用方法C
- 作为**默认首选**——大多数用户要的就是全改，无需先做智能保留再补改

### 脚本模板

```python
#!/usr/bin/env python3
"""全局替换所有"旧名"→"新名"，无例外。"""
import os

BASE = os.path.expanduser("~/novels/<书名>")

files = [
    # 从 grep -rln "旧名" chapters/ 复制完整列表
]

total = 0
for fname in files:
    fp = os.path.join(BASE, fname)
    if not os.path.exists(fp):
        continue
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()
    count = content.count('旧名')
    if count > 0:
        content = content.replace('旧名', '新名')
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(content)
        total += count
        print(f"  {fname}: 改{count}处")
print(f"\n总计: 改{total}处")
```

### 验证

```bash
grep -rn '旧名' chapters/ revision/ foundation/ 2>/dev/null | grep -v '.py:'
# 如果只剩 rename 脚本自身的引用（.py 文件里有旧名）→ ✅ 零残留
```

### 脚本存放

改完后保留脚本到 `revision/rename-<from>-<to>.py`，方便下次复用。

---

## 改名后必做的更新

| 文件 | 需检查的内容 |
|:-----|:-------------|
| `revision/fix-log.md` | 增加全局改名记录 |
| `revision/name-review.md` | sed 通常已改好，但确认旧名在定性描述中无残留 |
| `foundation/characters.md` | 人物关系描述中的旧名引用 |
| `foundation/outline.md` | 章节标题和剧情描述中的旧名 |
| `foundation/canon.md` | 硬设中的角色名引用 |
| `foundation/world.md` | 世界观中涉及角色名的部分 |

## 常见坑（通用）

- **姓变更：** 如果用户改姓（如「江→张」），outline.md 中所有带姓的章节标题引用都会变，检查是否合理
- **角色名含敏感子串：** 如「秋润」→「秋实」，要确保 sed 不会误匹配到「秋润的毛衣」中的「秋润」——但中文 sed 是精确匹配，不会拆散词语，所以通常安全
- **双字符名风险：** 如「梁锐→梁睿」只有一字之差，如果项目中有其他含「锐」的词（如「尖锐」「锐利」），不会被误匹配因为 sed 匹配的是完整字符串「梁锐」，不会分解
- **一定要先备份：** Python 脚本也可能引入意料之外的替换，备份可回滚
