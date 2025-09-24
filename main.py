from file_merge_pipeline import process_word_documents

def main():
    #换成了我的绝对目录，换之前是 input_dir = r"D:\python_workspace\LLM_apply\projects_word_files"
    input_dir = r"D:\compile\FileMerge\uploaded_input"
    output_root = "projects_txt_modules"
    log_root_dir = "log"
    days_to_keep = 1  # 设置为0表示不保留旧日志
    module_config_file = "module_config.json"

    process_word_documents(
        input_dir=input_dir,
        output_root=output_root,
        log_root_dir=log_root_dir,
        days_to_keep=days_to_keep,
        module_config_file=module_config_file
    )

if __name__ == "__main__":
    main()
