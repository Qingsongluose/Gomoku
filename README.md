# Gomoku
Gomoku AI (Python + MindSpore)
这是一个基于 Python 的五子棋（Gomoku）项目，包含一个具有不同难度的 AI 对手。该项目结合了传统的 Alpha-Beta 剪枝算法与基于华为 MindSpore 框架的策略价值网络（Policy-Value Network）实现 

项目简介 (Introduction)
本项目实现了一个标准的 15x15 五子棋游戏。游戏逻辑基于 Python 编写，前端界面使用 Pygame 进行渲染。项目旨在通过传统的极大极小值搜索算法（Minimax Search）配合 Alpha-Beta 剪枝来实现智能落子，同时作为课程作业的加分项，集成了 MindSpore 深度学习框架的接口。

功能特性 (Features)
智能 AI 引擎：采用 Alpha-Beta 剪枝算法进行博弈搜索，能够有效减少搜索空间，提高决策效率。
启发式评估：基于棋盘局势的特征向量（如活三、冲四、连五等）进行打分评估，不仅判断当前胜负，还能预测潜在威胁。
MindSpore 支持：集成了基于 MindSpore 的 PolicyValueNet（策略价值网络），包含卷积层和全连接层，用于评估落子概率和胜率。注：若未检测到 MindSpore 环境，游戏将自动降级运行传统算法。
动态难度调整：游戏启动时允许用户输入 AI 的搜索深度（建议 1-3，最大限制为 4），以此调整 AI 的棋力与思考时间。
高清 UI 界面：基于 Pygame 的重构渲染引擎，实现了矢量风格的绘图、动态图标生成以及鼠标悬停预览功能，无需外部图片资源。

环境依赖 (Requirements)
Python 3.7，3.8，3.9
pygame
numpy
mindspore (可选，用于启用深度学习特性)
你可以通过以下命令安装基础依赖：
pip install pygame numpy
若需要启用 MindSpore 特性，请参考 MindSpore 官方文档 进行安装。

快速开始 (Quick Start)
克隆本仓库到本地。
在终端中运行主程序：
python game.py

设置难度：程序启动后会在终端提示输入 AI 搜索深度（默认为 2）。
输入数字（如 3）并回车。
若直接回车，则使用默认深度。

开始游戏：游戏窗口弹出后，黑棋（AI）将先行落子于天元附近，玩家执白棋后手（或根据代码配置调整先手）。


文件结构说明 (Project Structure)
game.py: 程序的入口文件。负责初始化 Pygame、处理游戏主循环、检测 MindSpore 环境以及接收用户输入的搜索深度。
gomoku.py: 游戏的核心逻辑类。维护 15x15 的棋盘状态，处理落子（set_chessboard_state）及胜负判断（connected_five）。
gomoku_ai.py: AI 核心算法实现。包含 Alpha-Beta 剪枝逻辑、邻居节点生成以及递归搜索过程。
evaluate.py: 局势评估模块。定义了各种棋型的分数（如 WHITE_5SCORES），并负责计算当前向量的评分。
render.py: 渲染引擎。负责绘制棋盘、棋子、阴影效果以及游戏结束面板。包含扁平化图标的动态生成代码。
policy_value_net_mindspore.py: 基于 MindSpore nn.Cell 构建的卷积神经网络，用于高阶 AI 的策略与价值评估。
boardstate.py: 定义了棋盘大小（N=15）及棋子状态的枚举（Empty, Black, White）。
