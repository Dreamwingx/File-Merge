import os
import json
import re
import logging

from tqdm import tqdm

def load_json_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
    

def extract_and_format_content(file_path):
    data = load_json_file(file_path)
    result_lines = []

    #【新增】提取source_txt路径
    source_path = data.get("source_txt")
    if source_path:  # 仅判断是否存在路径
        # 标准化路径并分割为各部分
        path_parts = os.path.normpath(source_path).split(os.sep)
        # 直接取倒数第二部分（假设路径结构符合预期）
        title_name = path_parts[-2]
        logging.info(f"提取到的标题: {title_name}")
    else:
        title_name = ""
        logging.info("未找到source_txt字段")
    result_lines.append(f"文章标题：{title_name}")
    #【新增结束】

    # 遍历二级标题
    for second_level_title, second_level_content in data.items():
        # 过滤确保second_level_content是字典
        if not isinstance(second_level_content, dict):
            # 不符合预期，跳过或打印警告，也可以continue
            continue

        second_summary = second_level_content.get("summary", "")
        line = f"##{second_level_title}：'{second_summary}'"
        result_lines.append(line)
        
        subsections = second_level_content.get("subsections", {})
        if isinstance(subsections, dict):
            for third_level_title, third_level_content in subsections.items():
                # 三级标题内容也应是dict
                if not isinstance(third_level_content, dict):
                    continue
                third_summary = third_level_content.get("summary", "")
                line = f"###{third_level_title}：'{third_summary}'"
                result_lines.append(line)
    
    return "\n".join(result_lines)

def clean_summary(text: str) -> str:
    """
    对文本做格式化处理：
    1. 去除开头直到第一个换行符（包含换行符）之前的内容。
    2. 去除开头的“摘要：”或“摘要”字样。
    """
    if not isinstance(text, str):
        return text
    parts = text.split('\n', 1)
    if len(parts) == 2:
        text = parts[1].lstrip()
    else:
        text = text.lstrip()
    text = re.sub(r'^(摘要：|摘要)', '', text).lstrip()
    return text

def process_json_file(file_path):
    """
    处理单个JSON文件：读取文件数据，清洗其中的summary和overall_summary字段内容，
    若内容有修改则重新保存文件，无修改则不操作。
    核心目标是统一摘要字段的格式，去除冗余内容或格式问题。

    Args:
        file_path (str): 待处理的JSON文件完整路径
    """
    try:
        data = load_json_file(file_path)
    except Exception as e:
        logging.error(f"读取JSON文件失败: {file_path}，错误: {e}")
        return

    changed = False

    for key, val in data.items():
        if isinstance(val, dict):
            # 处理summary字段，（通常是章节/子章节的摘要）
            if 'summary' in val and isinstance(val['summary'], str):
                original = val['summary']
                cleaned = clean_summary(original)
                if cleaned != original:
                    val['summary'] = cleaned
                    changed = True
            # 处理overall_summary字段（通常是文档的整体摘要）
            if 'overall_summary' in val and isinstance(val['overall_summary'], str):
                original = val['overall_summary']
                cleaned = clean_summary(original)
                if cleaned != original:
                    val['overall_summary'] = cleaned
                    changed = True

    if changed:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logging.info(f"已处理并保存文件: {file_path}")
        except Exception as e:
            logging.error(f"保存JSON文件失败: {file_path}，错误: {e}")


def recursive_process_folder(folder_path):
    """
    递归处理指定目录下Summary文件夹中的所有JSON文件
    功能：收集Summary及其子目录中所有JSON文件，调用处理函数进行格式化

    Args:
        folder_path (str): 根目录路径，函数将从该目录查找Summary子目录
    """
    # 1. 定义目标文件夹路径：根目录下的Summary文件夹
    # 拼接路径确保跨操作系统兼容性（自动处理/或\分隔符）
    summary_folder = os.path.join(folder_path, 'Summary')

    # 2. 初始化列表用于存储找到的JSON文件路径
    json_files = []

    # 3. 检查Summary文件夹是否存在，不存在则提示并退出
    if not os.path.exists(summary_folder):
        print(f"路径不存在: {summary_folder}")
        return

    # 4. 递归遍历Summary文件夹及其所有子目录
    # os.walk返回三元组：当前目录路径、当前目录下的子目录列表、当前目录下的文件列表
    for root, dirs, files in os.walk(summary_folder):
        # 遍历当前目录下的所有文件
        for file in files:
            # 筛选出JSON文件（不区分大小写，如.JSON也会被识别）
            if file.lower().endswith('.json'):
                # 拼接JSON文件的完整路径（当前目录路径+文件名）
                full_path = os.path.join(root, file)
                # 将完整路径添加到列表中
                json_files.append(full_path)

    # 5. 批量处理所有收集到的JSON文件
    # 使用tqdm显示进度条，desc设置进度条描述文字
    for file_path in tqdm(json_files, desc="JSON文件格式化"):
        # 调用具体的JSON文件处理函数（需单独实现）
        # 该函数负责对单个JSON文件进行格式化、校验或内容处理
        process_json_file(file_path)