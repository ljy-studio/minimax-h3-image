# MiniMax H3 生图 Skill

将 release ZIP 解压，把含 SKILL.md 的 minimax-h3-image 文件夹放到当前用户的 Codex skills 目录。在该文件夹下用 Python 3.9 或更高版本创建独立环境：

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

将高新网关签发的 Key 在本机设置为 GAOXIN_API_KEY，重新打开 Codex 以加载技能和环境变量。告诉助手“用 minimax-h3-image 画一只橘猫”。也可在 macOS/Linux 上使用 .venv/bin/python 调用相同脚本。

    python scripts/client.py models --gateway main
    python scripts/client.py generate --job job.json

job.json 示例：

    {"model":"MiniMax-H3-Image","prompt":"一只橘猫坐在雨后的窗台上","size":"1024x1024"}

使用所选网关的 /v1/images/generations，支持 MiniMax-H3-Image 和 qwen-image-2.1。实际权限和费用由网关账户决定。该源码发布包需 Python 环境。
