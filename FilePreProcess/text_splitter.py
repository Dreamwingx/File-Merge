import logging
import re
from typing import Dict, List
from collections import defaultdict


def add_numbering_to_titles(module_titles: List[str]) -> List[str]:
    """
    给模块标题加编号，形式支持多种编号样式，这里默认用“数字.”格式。
    """
    numbered_titles = []
    for idx, title in enumerate(module_titles, start=1):
        numbered_title = f"{idx}. {title}"
        numbered_titles.append(numbered_title)
    return numbered_titles


def clean_text(text):
    # 移除零宽空格和其他不可见字符
    return text.replace('\u200b', '').replace('\u200c', '').replace('\u200d', '').strip()


def split_text_by_modules(text: str, module_titles: List[str]) -> Dict[str, str]:
    """
    按模块标题拆分文本，返回字典{模块标题:对应内容}。
    模块标题匹配更灵活：只要单独一行以模块名称结尾（前可有序号、括号等）即可。
    模块标题默认带编号（如 “1. 标题”），若无编号则调用add_numbering_to_titles自动编号。
    """

    if not text:
        return {}

    if not module_titles:
        return {"全文": text.strip()}

    # 把module_titles中的类似“引言”变为“1. 引言”
    if not re.match(r"^\s*\d+[\.\、\)]?\s+", module_titles[0]):
        module_titles = add_numbering_to_titles(module_titles)
    logging.info(f"module_titles:{module_titles}")

    # 合并匹配范围：以module_titles中的关键词结尾
    pattern_parts = []
    for title in module_titles:
        m = re.match(r"^(\d+)([\.\、\)]?)\s*(.+)$", title)
        if m:
            num, sep, mod_name = m.groups()
            title_pattern = rf"^(?:.*){re.escape(mod_name)}\s*$"
        else:
            title_pattern = rf"^(?:.*){re.escape(title)}\s*$"
        pattern_parts.append(title_pattern)

    titles_pattern = "|".join(pattern_parts)
    logging.info(f"titles_pattern:{titles_pattern}")

    # 将文本按行拆分，便于逐行查找模块标题
    lines = text.splitlines()
    cleaned_lines = [clean_text(line) for line in text.splitlines()]
    # logging.info(f"逐行拆分后txt文件内容: {cleaned_lines}")

    title_counts = defaultdict(int)
    module_positions = []
    # for idx, line in enumerate(cleaned_lines):
    #     # 检查当前行是否匹配任何一个模块标题模式
    #     if re.match(titles_pattern, line):
    #         logging.info(f"found_module_positions:{idx},{line}")
    #         # 确定具体匹配的是哪个模块标题
    #         for title in module_titles:
    #             m = re.match(r"^(\d+)[\.\、\)]?\s*(.+)$", title)
    #             if m:
    #                 _, mod_name = m.groups()
    #                 # 验证是否匹配模块名（忽略前面的编号等内容）
    #                 if re.match(rf"^(?:.*){re.escape(mod_name)}\s*$", line):
    #                     module_positions.append((idx, title))
    #                     break  # 找到匹配的标题后跳出循环
    for idx, line in enumerate(cleaned_lines):
        # 检查当前行是否匹配任何一个模块标题模式
        if re.match(titles_pattern, line):
            logging.info(f"found_module_positions:{idx},{line}")
            # 确定具体匹配的是哪个模块标题
            for title in module_titles:
                m = re.match(r"^(\d+)[\.\、\)]?\s*(.+)$", title)
                if m:
                    _, mod_name = m.groups()
                    if re.match(rf"^(?:.*){re.escape(mod_name)}\s*$", line):
                        # 【移除】title_counts[title] += 1
                        # 【移除】# 只保留第二次出现的匹配项，首先跳过目录，其次跳过小标题干扰
                        # 【移除】if title_counts[title] == 2:

                        # 【新增】检查该标题是否已在列表中
                        found_index = next((i for i, (_, t) in enumerate(module_positions) if t == title), -1)

                        if found_index != -1:
                            # 【新增】如果已存在，更新位置为当前索引（最后一次出现）
                            module_positions[found_index] = (idx, title)
                        else:
                            # 【修改】从原有的append操作调整为仅在不存在时添加，存在时则更新
                            module_positions.append((idx, title))
                        break

    logging.info(f"module_positions:{module_positions}")


    # 若未找到任何模块标题，返回包含"全文"键的字典
    if not module_positions:
        return {"全文": text.strip()}

    # 按模块标题位置拆分文本内容，构建结果字典
    modules_content = {}
    for i, (start_idx, title) in enumerate(module_positions):
        content_start = start_idx + 1
        content_end = module_positions[i + 1][0] if i + 1 < len(module_positions) else len(lines)
        content_lines = lines[content_start:content_end]
        content = "\n".join(content_lines).strip()
        modules_content[title] = content

    return modules_content