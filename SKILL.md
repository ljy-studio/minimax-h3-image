---
name: minimax-h3-image
description: 使用高新网关的 MiniMax-H3-Image 或 qwen-image-2.1 生成静态图片。适用于用户点名模型或选择该网关绘图时。
---

# MiniMax H3 生图

客户端是本目录 scripts/client.py。用技能专属 Python 环境运行。用户用自然语言描述即可；保留指定主体、文字与尺寸。收到普通绘图任务后直接 generate --job <UTF-8 JSON 路径>。任务可含 prompt、size、output_dir、gateway 和 model。每轮一张；没有尺寸要求时使用 1024x1024。交付时展示成功返回的本地图片。

首次使用由用户在本机配置 GAOXIN_API_KEY。勿在聊天、命令参数或任务文件传入密钥。gateway 可选 main（高新主站，默认）或 sh（上海）；显式选择保持不变。未选模型时客户端返回该网关实时可见的候选。必要时单独调用 models --gateway main。用宿主可用的问卡列出候选，无法显示则列出编号。用户明确要求以后沿用时执行 remember --gateway main --model <完整ID>。forget 清除偏好。明确的单次选择仅写入任务文件。

结果为 download_pending 时，执行 resume --task <任务目录>，仅取回已有图片。result_unknown 时报告结果待核对，避免再次提交。rejected 时报告状态码。签名下载链接保存在任务目录中，请勿分享 response.json。已成功出图后，用户指出哪里不对时，沿用原条件合并反馈，重新生成一张。视频、原图编辑使用各自工具。
