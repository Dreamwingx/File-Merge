import json
import os
import shutil
import logging
from collections import defaultdict

def get_unique_file_path(folder, filename):
    """
    生成文件夹folder内唯一的文件路径，避免名称冲突。
    """
    base_name, ext = os.path.splitext(filename)
    candidate = filename
    count = 1
    while os.path.exists(os.path.join(folder, candidate)):
        candidate = f"{base_name}_{count}{ext}"
        count += 1
    return os.path.join(folder, candidate)

def merge_json_files_with_suffix(base_root):
    src_root = os.path.join(base_root, 'Summary')
    parent_dir = os.path.dirname(src_root.rstrip(os.sep))
    merging_dir = os.path.join(parent_dir, 'merging_files')

    # 新增部分：删除merging_files下的reformat_title和word_files文件夹，防止存在旧档
    for subfolder in ['reformat_title', 'word_files']:
        folder_to_delete = os.path.join(merging_dir, subfolder)
        if os.path.exists(folder_to_delete) and os.path.isdir(folder_to_delete):
            try:
                shutil.rmtree(folder_to_delete)
                logging.info(f"已删除旧文件夹：{folder_to_delete}")
            except Exception as e:
                logging.error(f"删除文件夹 {folder_to_delete} 失败：{e}")

    # 获取Summary文件夹下的所有子文件夹列表
    subfolders = [f for f in os.listdir(src_root) if os.path.isdir(os.path.join(src_root, f))]
    if not subfolders:
        logging.info("A下面没有子文件夹，程序退出")
        return

    # 获取第一个子文件夹的路径、文件名
    first_folder_path = os.path.join(src_root, subfolders[0])
    json_filenames = [f for f in os.listdir(first_folder_path) if f.endswith('.json')]

    if not json_filenames:
        logging.info(f"第一个子文件夹 {subfolders[0]} 中没有json文件，程序退出")
        return

    # 新增：记录已经存在的目标文件夹，后续跳过
    existing_folders = set()
    for json_name in json_filenames:
        folder_name = os.path.splitext(json_name)[0]
        folder_path = os.path.join(merging_dir, folder_name)
        if os.path.exists(folder_path):
            logging.info(f"目标文件夹 {folder_path} 已存在，跳过该文件夹的复制。")
            existing_folders.add(folder_name)
            continue
        os.makedirs(folder_path, exist_ok=True)

    # 遍历所有子文件夹，将对应json文件复制到对应文件夹，避免同名覆盖
    for folder_name in subfolders:
        folder_path = os.path.join(src_root, folder_name)
        for json_name in json_filenames:
            folder_short_name = os.path.splitext(json_name)[0]
            if folder_short_name in existing_folders:
                # 如果已存在，则跳过
                continue
            src_json_path = os.path.join(folder_path, json_name)
            if os.path.exists(src_json_path):
                target_folder = os.path.join(merging_dir, folder_short_name)  # 目标文件夹
                unique_dst_path = get_unique_file_path(target_folder, json_name)  # 文件名带后缀
                shutil.copy2(src_json_path, unique_dst_path)
                logging.info(f"复制 {src_json_path} 到 {unique_dst_path}")
    
    # 对每个子文件夹执行重命名冲突处理
    rename_all_subfolders_in_merging(merging_dir)
    logging.info(f"所有文件已复制到 {merging_dir}，并处理了重命名冲突。")

def collect_all_titles_global(json_datas):
    """
    全局遍历所有文件，收集每个标题文本出现的位置
    返回：
      title_occurrences: {title_text: [ (fname, path_tuple) ]}
    """
    title_occurrences = defaultdict(list)
    for fname, data in json_datas.items():
        def walk(node, path):
            for k, v in node.items():
                if k == "source_txt":
                    continue
                curr_path = path + (k,)
                title_occurrences[k].append((fname, curr_path))
                subsections = v.get("subsections", {})
                if isinstance(subsections, dict) and subsections:
                    walk(subsections, curr_path)
        walk(data, ())
    return title_occurrences

def create_global_rename_map(title_occurrences):
    """
    对所有全局重复标题建立重命名映射:
    返回 rename_map: {fname: {path_tuple: new_title}}
    """
    rename_map = defaultdict(dict)
    for title, occur_list in title_occurrences.items():
        if len(occur_list) > 1:
            for idx, (fname, path) in enumerate(occur_list, 1):
                new_title = f"{title}({idx})"
                rename_map[fname][path] = new_title
    return rename_map

def rewrite_json_global(json_datas, rename_map):
    """
    按全局重命名映射重写数据
    """
    def walk(d, path, fname):
        new_obj = {}
        for k, v in d.items():
            if k == "source_txt":
                new_obj[k] = v
                continue
            curr_path = path + (k,)
            new_k = rename_map.get(fname, {}).get(curr_path, k)
            subsections = v.get("subsections", {})
            if isinstance(subsections, dict) and subsections:
                new_sub = walk(subsections, curr_path, fname)
                new_v = v.copy()
                new_v["subsections"] = new_sub
                new_obj[new_k] = new_v
            else:
                new_obj[new_k] = v
        return new_obj
    return {fname: walk(data, (), fname) for fname, data in json_datas.items()}

def rename_duplicate_titles_global(folder):
    """
    folder下所有json文件，任意层级标题全局判重编号并写回
    """
    # 1. 读取所有json
    json_datas = {}
    for fname in os.listdir(folder):
        if not fname.endswith('.json'):
            continue
        fpath = os.path.join(folder, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except Exception as e:
                logging.error(f"读取JSON失败 {fpath}: {e}")
                continue
            json_datas[fname] = data

    if not json_datas:
        return

    # 2. 全局收集所有标题
    title_occurrences = collect_all_titles_global(json_datas)
    # 3. 生成重命名映射
    rename_map = create_global_rename_map(title_occurrences)
    # 4. 写回
    new_datas = rewrite_json_global(json_datas, rename_map)
    for fname, data in new_datas.items():
        fpath = os.path.join(folder, fname)
        try:
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logging.info(f"已全局编号写回文件: {fpath}")
        except Exception as e:
            logging.error(f"写文件失败 {fpath}: {e}")


def rename_all_subfolders_in_merging(merging_dir):
    """
    遍历merging_files目录下所有子文件夹，执行重命名冲突处理。
    """
    for subfolder in os.listdir(merging_dir):
        subfolder_path = os.path.join(merging_dir, subfolder)
        if os.path.isdir(subfolder_path):
            logging.info(f"处理子文件夹: {subfolder_path}")
            rename_duplicate_titles_global(subfolder_path)