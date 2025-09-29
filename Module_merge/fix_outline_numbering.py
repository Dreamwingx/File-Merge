import os
import re
import logging


def fix_outline_numbering(file_path):
    """
    修正Markdown标题编号格式：
    - ## 后应为 "数字. 标题内容" 格式（如：## 1. 研究背景）
    - ### 后应为 "数字.数字 标题内容" 格式（如：### 1.1 研究背景）
    - 无标号则添加，标号错误则替换
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 跟踪标题编号状态
        level1 = 0  # ## 级标题的主编号
        level2 = 0  # ### 级标题的子编号
        current_level1 = 0  # 当前活跃的一级编号

        fixed_lines = []
        changes_made = False

        # 用于匹配标题后可能存在的各种错误编号格式
        # 匹配数字、点号、空格的任意组合
        numbering_pattern = r'[\d\.\s]+'

        for line in lines:
            original_line = line
            stripped_line = line.strip()

            # 处理三级标题 ###
            if stripped_line.startswith('###'):
                # 如果还没有一级标题，自动创建一个一级标题编号起点
                if current_level1 == 0:
                    current_level1 = 1
                    level1 = 1
                    logging.warning(f"文件 {file_path} 中三级标题在一级标题前出现，自动从1.1开始编号")

                level2 += 1  # 增加当前一级标题下的二级编号

                # 提取###后的内容（清除###和可能的空格）
                content_after_hashes = re.sub(r'^###\s*', '', line)
                # 清除所有可能的错误编号
                cleaned_content = re.sub(r'^' + numbering_pattern, '', content_after_hashes).lstrip()
                # 构建正确格式的标题
                fixed_line = f'### {current_level1}.{level2} {cleaned_content}'

                if fixed_line != original_line:
                    changes_made = True
                fixed_lines.append(fixed_line)

            # 处理二级标题 ##（确保不是###）
            elif stripped_line.startswith('##') and not stripped_line.startswith('###'):
                level1 += 1  # 增加一级标题编号
                current_level1 = level1  # 更新当前活跃的一级编号
                level2 = 0  # 重置二级编号

                # 提取##后的内容（清除##和可能的空格）
                content_after_hashes = re.sub(r'^##\s*', '', line)
                # 清除所有可能的错误编号
                cleaned_content = re.sub(r'^' + numbering_pattern, '', content_after_hashes).lstrip()
                # 构建正确格式的标题
                fixed_line = f'## {level1}. {cleaned_content}'

                if fixed_line != original_line:
                    changes_made = True
                fixed_lines.append(fixed_line)

            # 非标题行保持不变
            else:
                fixed_lines.append(line)

        # 只有有修改时才写回文件
        if changes_made:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.writelines(fixed_lines)
            logging.info(f"已修正标题格式: {file_path}")
        else:
            logging.info(f"标题格式正确，无需修正: {file_path}")

        # #【增加】重要改动！无论如何都写为merged.txt
        # folder_path = os.path.dirname(file_path)
        # merged_file_path = os.path.join(folder_path, "merged.txt")
        # with open(merged_file_path, 'w', encoding='utf-8') as f:
        #     f.writelines(lines)
        # #【结束】

        return True

    except Exception as e:
        logging.error(f"处理文件 {file_path} 时出错: {str(e)}")
        return False


def replace_chinese_quotes(file_path):
    """
    将文件中所有的中文双引号（包括前后引号）替换为英文引号

    参数:
        file_path: 文本文件的完整路径
    """
    try:
        # 读取文件内容
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # 替换中文双引号为英文引号
        # 中文双引号通常有两种：“” 和 ″″，这里都进行替换
        replaced_content = content.replace('“', '"').replace('”', '"').replace('″', '"')

        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(replaced_content)

        logging.info(f"成功替换文件 {file_path} 中的中文双引号")

    except FileNotFoundError:
        logging.info(f"错误：替换文件双引号时找不到文件 {file_path}")
    except Exception as e:
        logging.info(f"替换文件双引号时发生错误：{str(e)}")

def process_all_outline_files(root_dir):
    """处理根目录下所有子文件夹中的restructured_outline.txt文件"""
    count = 0
    processed_files = []
    target_dir = os.path.join(root_dir, 'merging_files')

    for dirpath, _, filenames in os.walk(target_dir):
        if 'restructured_outline.txt' in filenames:
            file_path = os.path.join(dirpath, 'restructured_outline.txt')
            processed_files.append(file_path)
            if fix_outline_numbering(file_path):
                count += 1
            replace_chinese_quotes(file_path)

    logging.info(f"处理完成，共检查 {len(processed_files)} 个文件，其中 {count} 个文件被修正")
    return count


if __name__ == "__main__":
    # 根目录路径
    root_directory = "D:\compile\projects_word_files"

    if not os.path.exists(root_directory):
        logging.error(f"错误: 文件夹 '{root_directory}' 不存在")
    else:
        logging.info(f"开始处理文件夹 '{root_directory}' 下的所有restructured_outline.txt文件...")
        process_all_outline_files(root_directory)
        logging.info("所有文件处理完毕")
