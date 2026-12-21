# 官网视觉与交互

官网使用深色蓝紫光影、玻璃风格面板与响应式布局。首屏展示共享记忆插画，Three.js 绘制星场和轨道，鼠标移动时产生轻微视差。功能区展示三幅独立插画，安装区保留按工具切换及复制提示词，交接指南按步骤展示。

## 表面与动效

| 区域 | 效果 |
| --- | --- |
| 首屏 | 插画缓慢浮动，Three.js 星场和轨道随时间移动。无 WebGL 时保留插画 |
| 导航 | 半透明背景；支持的 Chromium 在滚动内容上启用边缘折射和轻微色散 |
| 功能卡片 | 玻璃边框、插画浮动和悬停反馈 |
| 安装面板 | 玻璃背景、工具标签切换、可复制提示词 |
| 交接指南 | 章节渐显与步骤连线 |

页脚的显示设置可切换深浅主题，分别调整玻璃着色强度，并关闭动画。系统开启减少动态效果时停用动画。减少透明度和强制颜色模式提供实色背景。设置保存在浏览器本地。

## 资源与许可

Three.js 以本地文件提供，许可证位于 `website/vendor/three/LICENSE`。导航折射辅助代码来自 [Glasswork](https://github.com/kubai087/glasswork)，MIT 许可证位于 `website/vendor/GLASSWORK-LICENSE.txt`。插画为本项目制作，资源位于 `website/assets/`。

## 检查

运行 `python3 tools/build_website.py --check` 和 `python3 tools/check_website.py` 检查提示词、资源及页面结构。安装 Node.js 后，检查脚本还会验证站点脚本语法。GitHub Pages 发布流程会先执行这些检查。

修改样式后，请同步更新首页中 styles.css 的 rev 参数为该文件 SHA-256 的前 12 位。检查脚本会校验该值，确保浏览器及时加载新样式。
