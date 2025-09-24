import shutil
import os
import logging
import docx
import json
import traceback
from pathlib import Path
from SummaryExtract.api_call import chat
from tqdm import tqdm

def build_heading_extracting_prompt(doc):
    prompt = f"""
                为我提取这段前半段文章中的目录的一级标题部分，要求有：
                1.不包含题目、摘要、前言部分
                3.每个一级标题一行，不需要标号：
                {doc}
                """
    return prompt.strip()


def save_headings_to_json(input_dir, heading_output):
    """
    将heading_output中的内容逐行保存到JSON文件中

    Args:
        input_dir: 工作目录路径
        heading_output: 包含标题的字符串，每行一个标题
    """
    try:
        # 提取每行标题，过滤空行
        titles = [line.strip() for line in heading_output.split('\n') if line.strip()]

        # 构建要保存的数据
        data = {
            "module_titles": titles
        }

        # 确保目录存在
        os.makedirs(input_dir, exist_ok=True)

        # 构建文件路径
        file_path = os.path.join(input_dir, "module_config.json")

        # 保存为JSON文件
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logging.info(f"标题已成功保存到: {file_path}")
        logging.info(f"共保存了 {len(titles)} 个标题")

    except Exception as e:
        logging.error(f"保存JSON文件失败: {e}")


def extract_first_level_headings_with_ai(input_dir):
    """
    在指定目录下直接查找第一个docx文件并进行读取
    读取成功则调用子函数，读取失败则返回0

    """
    # 进入word文件所在文件夹
    work_dir = os.path.join(input_dir, "uploaded_input")
    try:
        # 确保目录存在
        if not os.path.exists(work_dir):
            print(f"目录不存在: {work_dir}")
            return 0

        # 在当前目录下直接查找docx文件
        files = [f for f in os.listdir(work_dir) if f.lower().endswith('.docx')]
        logging.info(f"检测到的Word文件数量: {len(files)}, 文件列表: {files}")

        if not files:
            logging.info(f"在目录 {work_dir} 下未找到任何docx文件")
            return 0

        # 获取第一个文件的完整路径
        first_file = files[0]
        target_file = os.path.join(work_dir, first_file)  # 添加这行，构建完整路径
        logging.info(f"找到docx文件: {target_file}")

        # 读取docx文件内容
        doc = docx.Document(target_file)  # 添加 str() 转换
        content = "\n".join([paragraph.text for paragraph in doc.paragraphs])

        # 按字符数只给大模型部分内容，如果字数过多大模型反应不过来用这些代码，不弱需要修改prompt内容让他认识
        # doc = docx.Document(target_file)
        # content, total_chars = [], 0
        # for paragraph in doc.paragraphs:
        #     if total_chars >= 2000: break
        #     if paragraph.text.strip():
        #         content.append(paragraph.text)
        #         total_chars += len(paragraph.text)
        # content = "\n".join(content)
        # logging.info(f"给大模型的内容：{content}")

        # 读取成功
        prompt = build_heading_extracting_prompt(content)
        logging.info(f"开始请求大模型提取一级标题：")
        with tqdm(total=100, desc="大模型处理目录中", unit="%", ncols=80) as pbar:
            pbar.update(10)
            # 调用大模型
            heading_output = chat(prompt, "summarization")
            pbar.update(90)
        logging.info(f"大模型输出：\n{heading_output}")

        save_headings_to_json(input_dir, heading_output)

        return 1

    except Exception as e:
        print(f"文件读取失败: {e}")
        traceback.print_exc()
        return 0


def generate_first_level_titles_json(input_dir):
    try:
        # 调用function函数并获取返回值
        result = extract_first_level_headings_with_ai(os.path.dirname(input_dir))

        if result:
            logging.info("function函数调用成功")
        else:
            logging.info("function函数返回false，将执行文件复制操作")
            # 定义源文件和目标路径
            source_file = os.path.join(input_dir, "module_config.json")
            target_file = os.path.join(os.path.dirname(input_dir), "module_config.json")

            try:
                # 复制文件到当前目录
                shutil.copy2(source_file, target_file)
                logging.info(f"已成功将{source_file}复制到{target_file}")
            except Exception as copy_err:
                logging.info(f"复制文件失败: {copy_err}")

    except Exception as e:
        logging.info(f"调用function函数时发生异常: {e}")

    input("⚠️请处理目录json文件，完成后按 Enter 键继续...")


if __name__ == "__main__":
    generate_first_level_titles_json()
