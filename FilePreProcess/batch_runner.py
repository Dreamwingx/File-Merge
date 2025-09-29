import os
import logging
from tqdm import tqdm
from .file_processor import process_word_file
import json

def batch_process_word_files(input_dir: str, output_root: str, module_config_file: str):
    '''
    该函数用于批量处理指定目录下的 Word 文档（.docx），通过调用process_word_file函数对每个文件进行处理，并将结果输出到指定的根目录
    '''
    if not os.path.isdir(input_dir):
        logging.error(f"输入目录不存在: {input_dir}")
        return

    files = [f for f in os.listdir(input_dir) if f.lower().endswith('.docx')]
    logging.info(f"检测到的Word文件数量: {len(files)}, 文件列表: {files}")

    #【新增】标题名定义
    docx_title = []
    for file in tqdm(files, desc="预处理文件", unit="个"):
        word_path = os.path.join(input_dir, file)
        logging.info(f"准备处理文件: {word_path}")
        try:
            process_word_file(word_path, output_root, module_config_file, docx_title)
        except Exception as e:
            logging.error(f"处理文件出错: {word_path}，错误: {e}")
    # # 【新增】标题名保存（加import json）
    # target_dir = os.path.join(os.getcwd(), 'projects_txt_modules')  # 根目录下的子目录
    # file_path = os.path.join(target_dir, 'all_docx_titles.json')
    # os.makedirs(target_dir, exist_ok=True)
    # data = {
    #     "docx_titles": docx_title
    # }
    # with open(file_path, "w", encoding="utf-8") as f:
    #     json.dump(data, f, ensure_ascii=False, indent=2)
    # print(f"已保存到: {file_path}")
    # print("JSON内容：")
    # print(json.dumps(data, ensure_ascii=False, indent=2))