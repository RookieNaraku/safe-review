#!/usr/bin/env python3
"""check_report_format.py — 校验 /safe_review 最终报告是否严格遵守标题骨架。

用法：
    python check_report_format.py <report.md>
    cat report.md | python check_report_format.py -

做的事（只读，不修改任何文件）：
  1. 读取 assets/report-skeleton.md 作为"标准答案"，抽取里面的 1 个 H1 + 10 个 H2 标题
  2. 抽取待检报告里的 H1/H2 标题
  3. 逐字符比对数量、文字、顺序是否完全一致
  4. 扫描待检报告是否含常见繁体中文字符（提示可能没有用简体中文）

退出码：0 = 通过；1 = 格式不合规（会打印具体哪里不对）。
不依赖任何第三方库，纯标准库实现，Windows/Unix 通用。
"""
import sys
import re
import pathlib

# Windows 默认控制台常是 cp950/gbk 等非 UTF-8 编码，打印简体/繁体中文时会抛
# UnicodeEncodeError 直接崩掉。强制标准输出/错误流用 UTF-8，编码失败的字符用
# 占位符替换而不是让脚本整个报错。
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKELETON_PATH = pathlib.Path(__file__).resolve().parent.parent / "assets" / "report-skeleton.md"

# 常见简繁一对一映射，用于提示"是否疑似用了繁体"；不追求穷尽，覆盖本 Skill 常见词汇即可
TRAD_CHARS = {
    '這', '裡', '邊', '來', '時', '關', '後', '說', '嗎', '內', '語', '體', '為', '該', '問',
    '請', '執', '單', '沒', '錯', '變', '數', '類', '發', '現', '處', '選', '項', '討', '論',
    '記', '準', '確', '實', '舊', '輸', '廢', '築', '構', '結', '檔', '軟', '驗', '審', '風',
    '總', '覽', '議', '險', '測', '動', '試', '繫', '務', '劃', '級', '標', '檢', '製', '傳',
    '轉', '導', '設', '讓', '點', '終', '種', '屬', '經', '齊', '號', '線', '網', '則', '斷',
    '應', '啟', '態', '邏', '輯', '無', '雖', '兩', '個', '們', '國', '會', '學', '習', '質',
}


def extract_headings(text):
    """按行抽取 Markdown 标题（# / ##），返回 (level, text) 列表，忽略代码块内的 # 号"""
    headings = []
    in_code_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        m = re.match(r'^(#{1,2})\s+(.+?)\s*$', line)
        if m:
            level = len(m.group(1))
            headings.append((level, m.group(2)))
    return headings


def main():
    if len(sys.argv) != 2:
        print("用法: python check_report_format.py <report.md 路径或 ->", file=sys.stderr)
        return 2

    if not SKELETON_PATH.exists():
        print(f"错误: 找不到标准骨架文件 {SKELETON_PATH}", file=sys.stderr)
        return 2

    expected = extract_headings(SKELETON_PATH.read_text(encoding="utf-8"))

    if sys.argv[1] == "-":
        actual_text = sys.stdin.read()
        source_name = "<stdin>"
    else:
        report_path = pathlib.Path(sys.argv[1])
        if not report_path.exists():
            print(f"错误: 找不到待检报告文件 {report_path}", file=sys.stderr)
            return 2
        actual_text = report_path.read_text(encoding="utf-8")
        source_name = str(report_path)

    actual = extract_headings(actual_text)

    ok = True

    if len(expected) != len(actual):
        ok = False
        print(f"[FAIL] 标题数量不一致：期望 {len(expected)} 个（1 个 H1 + 10 个 H2），实际 {len(actual)} 个")

    max_len = max(len(expected), len(actual))
    for i in range(max_len):
        exp = expected[i] if i < len(expected) else None
        act = actual[i] if i < len(actual) else None
        if exp != act:
            ok = False
            exp_str = f"{'#' * exp[0]} {exp[1]}" if exp else "(缺失)"
            act_str = f"{'#' * act[0]} {act[1]}" if act else "(缺失)"
            print(f"[FAIL] 第 {i + 1} 个标题不一致：\n  期望: {exp_str}\n  实际: {act_str}")

    trad_found = sorted(set(ch for ch in actual_text if ch in TRAD_CHARS))
    if trad_found:
        ok = False
        print(f"[FAIL] 检测到疑似繁体中文字符：{', '.join(trad_found)}（报告要求固定使用简体中文）")

    if ok:
        print(f"[PASS] {source_name} 的标题结构与语言字形均符合 report-skeleton.md 标准")
        return 0
    else:
        print(f"\n请对照 {SKELETON_PATH} 重写标题后再提交报告。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
