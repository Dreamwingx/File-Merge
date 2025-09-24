import logging
import json
import os
import re
from SummaryExtract.api_call import chat
from tqdm import tqdm

def extract_main_title(title):
    return re.sub(r'（.*?）', '', title).strip()

def find_first_level_key(source_name, json_dict):
    source_main = extract_main_title(source_name)
    for key in json_dict.keys():
        key_main = extract_main_title(key)
        if key_main == source_main:
            return key
    for key in json_dict.keys():
        key_main = extract_main_title(key)
        if source_main in key_main or key_main in source_main:
            return key
    return None

def read_text_segment(file_path, start_line, end_line):
    lines = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for current_line_num, line in enumerate(f, start=1):
            if current_line_num > end_line:
                break
            if current_line_num >= start_line:
                lines.append(line.rstrip('\n'))
    return '\n'.join(lines)

def generate_merge_prompt(title, source_text):
    prompt = (
        f"请根据以下标题和相关原文内容，重新组合成一段符合标题的文本，文本要有多级标题，请尽量保留原文内容和保持原文表述风格。\n\n"
        f"标题：'{title}'\n\n"
        "原文内容：\n'" + source_text + "'\n\n"
    )
    prompt += "\n请将上述内容融合, 不要添加任何额外的内容或解释且按照markdown格式输出"
    return prompt

def process_section(section_key, section_data):
    title = section_data['title']
    source_infos = section_data.get('source_info', [])

    all_source_texts = []
    for src in source_infos:
        txt_path = src.get('source_txt')
        start = src.get('start_line')
        end = src.get('end_line')
        if not txt_path:
            logging.warning(f"source_txt 字段为空，source_info: {src}")
            continue
        segment_text = read_text_segment(txt_path, start, end)
        all_source_texts.append(segment_text)

    full_source_text = "\n".join(all_source_texts)
    prompt = generate_merge_prompt(title, full_source_text)
    logging.info(f"生成的prompt内容（section_key={section_key}，title={title}）：\n{prompt}")

    merged_result = chat(prompt, "merging")
    print(f"已处理{section_key} {title}")
    return merged_result

def process_first_level_section(first_level_key, first_level_val):
    title = first_level_val.get('title', '无标题')
    source_infos = first_level_val.get('source_info', [])

    if not source_infos:
        logging.warning(f"一级标题 {title} 下无可用source_info，跳过处理。")
        return ""

    all_source_texts = []
    for src in source_infos:
        txt_path = src.get('source_txt')
        start = src.get('start_line')
        end = src.get('end_line')
        if not txt_path:
            logging.warning(f"source_txt 字段为空，source_info: {src}")
            continue
        segment_text = read_text_segment(txt_path, start, end)
        all_source_texts.append(segment_text)

    full_source_text = "\n".join(all_source_texts)
    prompt = generate_merge_prompt(title, full_source_text)
    logging.info(f"生成的prompt内容（一级标题Key={first_level_key}，title={title}）：\n{prompt}")
    print(f"已处理{first_level_key} {title}")

    merged_result = chat(prompt, "merging")
    return merged_result

def process_third_level_section(third_level_key, third_level_val):
    """
    处理三级标题（如 sub_sections 下还有 sub_sections）。
    """
    title = third_level_val.get('title', '无标题')
    source_infos = third_level_val.get('source_info', [])

    if not source_infos:
        # 没有原文片段，返回空
        logging.warning(f"三级标题 {title} 下无可用source_info，跳过处理。")
        return ""

    all_source_texts = []
    for src in source_infos:
        txt_path = src.get('source_txt')
        start = src.get('start_line')
        end = src.get('end_line')
        if not txt_path:
            logging.warning(f"source_txt 字段为空，source_info: {src}")
            continue
        segment_text = read_text_segment(txt_path, start, end)
        all_source_texts.append(segment_text)

    full_source_text = "\n".join(all_source_texts)
    prompt = generate_merge_prompt(title, full_source_text)
    logging.info(f"生成的prompt内容（三级标题={third_level_key}，title={title}）：\n{prompt}")

    merged_result = chat(prompt, "merging")
    print(f"已处理{third_level_key} {title}")
    return merged_result


def merge_by_folder(root_folder):
    """
    函数功能：遍历指定目录下的所有子文件夹，找到所有已增强的主JSON文件（main_enriched.json），
    将每个JSON中的结构化数据转换为合并后的文本文件（merged.txt），并处理不同层级的标题内容
    """
    json_paths = []
    root_folder = os.path.join(root_folder, 'merging_files')

    # 遍历根目录下所有子目录，收集所有main_enriched.json文件的路径
    for dirpath, _, filenames in os.walk(root_folder):
        if 'main_enriched.json' in filenames:
            json_paths.append(os.path.join(dirpath, 'main_enriched.json'))
            logging.info(f"找到的json路径为：{os.path.join(dirpath, 'main_enriched.json')}")

    if not json_paths:
        logging.warning(f"在路径 {root_folder} 下未发现任何 main_enriched.json 文件。")
        return

    # 使用tqdm显示处理进度条，遍历每个找到的JSON文件
    for json_file_path in tqdm(json_paths, desc="模块文件合并", unit="个"):
        dirpath = os.path.dirname(json_file_path)
        output_path = os.path.join(dirpath, 'merged.txt')

        # # 如果合并文件已存在，则跳过当前处理
        # if os.path.exists(output_path):
        #     logging.info(f"已存在合并文件 {output_path}，跳过该模块。")
        #     continue
        # 如果合并文件已存在，则删除已有的合并文件
        if os.path.exists(output_path):
            logging.info(f"已存在合并文件 {output_path}，将删除该文件。")
            os.remove(output_path)

        logging.info(f"处理文件: {json_file_path}")

        # 读取JSON文件内容
        with open(json_file_path, 'r', encoding='utf-8') as f_json:
            json_data = json.load(f_json)

        # 存储合并后的文本段落列表
        merged_texts = []

        # 遍历JSON中的一级标题（如"1"、"2"等键对应的内容）
        for first_level_key, first_level_val in json_data.items():
            sub_sections = first_level_val.get('sub_sections', {})
            all_sub_empty = True

            # 遍历二级标题（如"1.1"、"1.2"等键对应的内容）
            for second_level_key, second_level_val in sub_sections.items():
                third_sub_sections = second_level_val.get('sub_sections', {})
                if third_sub_sections:
                    all_sub_empty = False
                    # 优先处理三级标题
                    for third_level_key, third_level_val in third_sub_sections.items():
                        if third_level_val.get('source_info'):
                            merged_result = process_third_level_section(third_level_key, third_level_val)
                            if merged_result:
                                merged_texts.append(merged_result)
                        else:
                            logging.info(f"跳过三级标题 {third_level_key} 因为 source_info 为空。")
                else:
                    # 没有三级标题，直接处理二级标题
                    if second_level_val.get('source_info'):
                        all_sub_empty = False
                        merged_result = process_section(second_level_key, second_level_val)
                        if merged_result:
                            merged_texts.append(merged_result)
                    else:
                        logging.info(f"跳过二级标题 {second_level_key} 因为 source_info 为空。")

            # 如果所有二级标题都为空，则直接处理一级标题
            if all_sub_empty:
                merged_result = process_first_level_section(first_level_key, first_level_val)
                if merged_result:
                    merged_texts.append(merged_result)

        # 将所有段落用两个换行符连接，形成最终合并文本
        final_merged_text = "\n\n".join(merged_texts)

        # 将合并结果写入输出文件
        with open(output_path, 'w', encoding='utf-8') as f_out:
            f_out.write(final_merged_text)
        logging.info(f"合并内容: {final_merged_text}")
        logging.info(f"已生成合并文件：{output_path}")
