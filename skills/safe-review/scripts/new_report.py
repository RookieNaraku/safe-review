#!/usr/bin/env python3
"""new_report.py — 从 assets/report-skeleton.md 生成一份可编辑的报告草稿文件。

设计目的：不再依赖 AI"记得要把标题复制对"，而是用脚本把标题骨架**原样写进一个真实文件**，
AI 只需要用 Edit 工具在标题下面填内容——不涉及标题的字符，天然没有翻译/繁体化/意译的机会。

用法：
    python new_report.py <目标路径>

示例：
    python new_report.py /tmp/safe_review_draft.md
    python new_report.py .safe_review/draft.md

行为：
  - 如果目标路径的父目录不存在，会自动创建
  - 如果目标文件已存在，默认拒绝覆盖（避免误删正在编辑的草稿），可加 --force 覆盖
  - 写完之后会打印路径，方便后续 Edit/Read 工具直接使用
  - 只做"复制骨架"这一件事，不猜测、不填充任何占位内容之外的文字

退出码：0 = 成功；1 = 失败（目标已存在且未加 --force，或骨架文件缺失等）。
不依赖任何第三方库，纯标准库实现，Windows/Unix 通用。
"""
import sys
import pathlib

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKELETON_PATH = pathlib.Path(__file__).resolve().parent.parent / "assets" / "report-skeleton.md"


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv[1:]

    if len(args) != 1:
        print("用法: python new_report.py <目标路径> [--force]", file=sys.stderr)
        return 1

    if not SKELETON_PATH.exists():
        print(f"错误: 找不到标准骨架文件 {SKELETON_PATH}", file=sys.stderr)
        return 1

    target = pathlib.Path(args[0])

    if target.exists() and not force:
        print(f"错误: {target} 已存在，如果确认要覆盖请加 --force。", file=sys.stderr)
        return 1

    target.parent.mkdir(parents=True, exist_ok=True)
    skeleton_text = SKELETON_PATH.read_text(encoding="utf-8")
    target.write_text(skeleton_text, encoding="utf-8")

    print(f"[OK] 已生成报告草稿: {target}")
    print("下一步：只在每个标题下面填内容，不要修改任何 # / ## 标题行本身；")
    print(f"填完后运行 check_report_format.py 校验，通过后再把文件内容作为最终回答发出。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
