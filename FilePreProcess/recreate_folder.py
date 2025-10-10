import logging
import os
import shutil

def recreate_result_folder(folder_path):
    # 没有下面这句就是直接处理folder_path
    target_folder = os.path.join(os.getcwd(), folder_path)
    input(target_folder)
    # 检查文件夹是否存在
    if os.path.exists(target_folder):
        try:
            # 删除文件夹及其所有内容
            shutil.rmtree(target_folder)
            logging.info(f"已成功删除文件夹: {target_folder}")
        except Exception as e:
            logging.error(f"删除文件夹时出错: {e}")  # 错误信息使用error级别更合适
            return False

    try:
        # 新建空文件夹
        os.makedirs(target_folder, exist_ok=True)
        logging.info(f"已成功创建空文件夹: {target_folder}")
        return True
    except Exception as e:
        logging.error(f"创建文件夹时出错: {e}")  # 错误信息使用error级别更合适
        return False


