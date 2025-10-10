<<<<<<< HEAD
# FileMerge —— 批量 Word 文档切分、索引、摘要与合并工具

简短说明  
本仓库实现了一个基于 Flask 的 Web 服务，用于批量处理 Word 文档：切分为 txt、提取标题/摘要、格式化、索引并合并生成最终 Word。前端通过 Socket.IO 展示实时进度。

目录结构

- app.py —— Flask 应用（登录、管理员、启动处理、下载）  
- file_merge_pipeline.py —— 处理流程编排（process_word_documents）  
- Module_merge/ —— 合并与索引模块  
- SummaryExtract/ —— 摘要与大模型调用示例  
- FilePreProcess/ —— 文档预处理与日志工具  
- templates/, static/ —— 前端模板与静态资源  
- 配置/运行目录：module_config.json、api_config.json、users.json、uploaded_input/、default_output/、log/

快速开始（Windows）

1. 创建并激活虚拟环境（支持conda环境）
   - PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - CMD:
     ```cmd
     python -m venv .venv
     .\.venv\Scripts\activate
     ```
2. 安装依赖（如有 requirements.txt）
   ```cmd
   pip install -r requirements.txt
   ```
3. 启动服务
   ```cmd
   python app.py
   ```
   在浏览器访问：http://localhost:5000

快速开始（Linux / macOS）

1. 创建并激活虚拟环境
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```
3. 启动服务（可后台运行）
   ```bash
   python3 app.py
   ```
   访问：http://localhost:5000

主要功能与流程

1. 文档切分（Word 转 txt）  
2. 多级标题提取与索引生成  
3. 摘要提取（可对接大语言模型）  
4. JSON/文本格式化与合并预处理  
5. 最终合并并生成 Word 文档  

主流程函数：file_merge_pipeline.py 中 process_word_documents(input_dir, output_root, ...)

实时进度通过 Socket.IO 前端推送（如 progress_update / process_done / process_error）。

权限与用户

- 通过 users.json 管理用户，role 字段控制权限（如 admin 可发起任务）。
- 仅 role == "admin" 的用户可以访问 /start 启动处理任务。
- 管理员初始化、配置并使用 hash_generate.py 生成初始密码。

配置说明

- module_config.json：控制切分/合并策略  
- api_config.json：外部接口/大模型相关配置  
- users.json：用户及密码哈希  
- 输出目录限制：下载接口仅允许访问 default_output/ 下文件，避免任意路径暴露

日志管理

- 日志文件保存在 log/，由 FilePreProcess/utils.py 的 setup_logger 与 clean_old_logs 管理。
- 可通过 process_word_documents 的 days_to_keep 参数控制日志保存天数。

示例文件建议

- requirements.txt（需包含 Flask, Flask-SocketIO, Flask-Login, Flask-Bcrypt 等依赖）  
- users.json 示例（含至少一个管理员账户）  
=======
# file-merge
>>>>>>> ad1dc006ac546130af8aa0a0ff5d040089a7e636
