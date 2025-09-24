import json
from openai import OpenAI
from .system_set import get_config

def load_api_config(config_file="api_config.json"):
    with open(config_file, "r", encoding="utf-8") as f:
        config = json.load(f)
    return config["api_key"], config["base_url"]

def chat_with_context():
    api_key, base_url = load_api_config()
    client = OpenAI(api_key=api_key, base_url=base_url)
    messages = [{"role": "system", "content": "你是一个友好的AI助手。"}]

    print("和AI助手开始对话，输入 'quit' 来结束。")

    while True:
        user_input = input("用户：")
        if user_input.strip().lower() == "quit":
            print("对话结束。")
            break

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages
        )

        ai_reply = response.choices[0].message.content
        print(f"AI助手：{ai_reply}")

        messages.append({"role": "assistant", "content": ai_reply})

def chat_without_context(user_input):
    api_key, base_url = load_api_config()
    client = OpenAI(api_key=api_key, base_url=base_url)
    messages = [
        {"role": "system", "content": "你是一个友好的AI助手。"},
        {"role": "user", "content": user_input}
    ]

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0.7,
        max_tokens=4096,
        # stream=True  # 设置为True以启用流式响应
    )

    ai_reply = response.choices[0].message.content
    return ai_reply

def chat(user_input, task_type="default"):
    """"
    调用大语言模型API进行对话交互，根据任务类型使用不同配置

    Args:
        user_input (str): 用户输入的提示词或问题
        task_type (str): 任务类型，可选值包括 "summarization"（摘要）、
                         "merging"（合并）、"structuring"（结构化）等，
                         默认为 "default"（默认配置）

    Returns:
        str: 大语言模型返回的响应内容
    """
    # 1. 根据任务类型获取对应的配置（如系统提示词、模型参数等）
    # get_config函数需提前实现，功能是根据task_type返回预设配置字典
    ### 修改模型参数、模型输入就点进这个函数进行修改
    config = get_config(task_type)

    # 2. 加载API密钥和基础URL（从配置文件或环境变量中读取）
    # load_api_config函数需提前实现，返回(api_key, base_url)元组
    api_key, base_url = load_api_config()

    # 3. 初始化OpenAI客户端（兼容开源模型API，如DeepSeek、Qwen等）
    client = OpenAI(api_key=api_key, base_url=base_url)

    # 4. 构建对话消息列表
    messages = [
        # 系统消息：定义模型的角色和行为（从配置中获取，默认是智能文档助手）
        {"role": "system", "content": config.get("system_prompt", "你是一个智能文档助手。")},
        # 用户消息：传入用户输入的提示词
        {"role": "user", "content": user_input}
    ]

    # 5. 调用大模型API生成响应
    response = client.chat.completions.create(
        # 模型名称（从配置中获取，默认使用deepseek-chat）
        model=config.get("model", "deepseek-chat"),
        # 对话历史消息列表
        messages=messages,
        # 温度参数（控制输出随机性，从配置获取，默认0.7）
        temperature=config.get("temperature", 0.7),
        # 最大生成 tokens（控制输出长度，从配置获取，默认4096）
        max_tokens=config.get("max_tokens", 4096),
        # 是否流式输出（从配置获取，默认关闭）
        stream=config.get("stream", False)
    )

    # 6. 提取并返回模型的响应内容
    return response.choices[0].message.content
