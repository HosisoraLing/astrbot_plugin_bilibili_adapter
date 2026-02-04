# Bilibili 直播弹幕适配器

这是一个用于 AstrBot 的 Bilibili 直播弹幕适配器插件。

## 功能

- 监听 Bilibili 直播间弹幕
- 将弹幕消息转换为 AstrBot 标准消息格式
- 支持自定义房间号和 SESSDATA

## 配置

编辑 `config.yaml` 文件：

```yaml
# 直播间房间号
room_id: 22900497

# B站登录凭证 SESSDATA
# 获取方式：登录B站后，在浏览器开发者工具 -> Application -> Cookies -> SESSDATA
sessdata: "填写你的SESSDATA"
```

## 使用说明

1. 登录 Bilibili 获取 SESSDATA（浏览器开发者工具 -> Application -> Cookies）
2. 编辑 `config.yaml` 填写房间号和 SESSDATA
3. 启动 AstrBot 即可监听弹幕
