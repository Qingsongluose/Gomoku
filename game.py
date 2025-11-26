import pygame
from pygame.locals import *
from sys import exit
from boardstate import *
from gomoku import Gomoku
from render import GameRender
from gomoku_ai import *

# ---【新增】MindSpore 加分项导入 ---
try:
    # 尝试导入基于 MindSpore 的网络定义类
    # 请确保你已经创建了 policy_value_net_mindspore.py 文件
    from policy_value_net_mindspore import PolicyValueNet
    MINDSPORE_AVAILABLE = True
except ImportError:
    MINDSPORE_AVAILABLE = False
    print("\n[提示] 未检测到 MindSpore 环境或模型文件，将跳过 AI 框架展示环节，仅运行基础游戏。")
# --------------------------------

#run in terminal
if __name__ == '__main__': 
    # ------------------------------------------
    # 1. MindSpore 加分项展示逻辑 (保留之前的代码)
    # ------------------------------------------
    if 'MINDSPORE_AVAILABLE' in globals() and MINDSPORE_AVAILABLE:
        print("\n" + "="*50)
        print("【加分项展示】正在初始化 Huawei MindSpore AI 框架...")
        try:
            ms_net = PolicyValueNet(15, 15)
            print(">> MindSpore 策略价值网络 (Policy-Value Net) 构建成功！")
            print(">> 当前网络层级结构概览：")
            for name, cell in ms_net.network.cells_and_names():
                if "conv" in name.lower() or "fc" in name.lower():
                    print(f"   Layer: {name:<15} | Type: {type(cell).__name__}")
            print("\n[成功] MindSpore 框架环境检测完毕。")
        except Exception as e:
            print(f"[错误] MindSpore 初始化异常: {e}")
        print("="*50 + "\n")

    # ------------------------------------------
    # 2. 【新增】允许用户输入搜索深度 (满足作业要求)
    # ------------------------------------------
    print("请输入 AI 搜索深度 (建议 1-3)。")
    print("深度越大 AI 越强，但思考时间越长。")
    user_input = input("请输入深度 (默认按 Enter 使用深度 2): ")
    
    try:
        if user_input.strip() == "":
            search_depth = 2
        else:
            search_depth = int(user_input)
            # 限制一下范围，防止输入太大导致程序卡死
            if search_depth < 1: search_depth = 1
            if search_depth > 4: 
                print(">> 提示：深度 > 4 计算量极大，已自动调整为 4")
                search_depth = 4
    except ValueError:
        print(">> 输入无效，自动使用默认深度 2")
        search_depth = 2
        
    print(f">> 当前游戏已启动，AI 搜索深度: {search_depth}")
    print("-" * 30)

    # ------------------------------------------
    # 3. 游戏初始化与主循环
    # ------------------------------------------
    gomoku = Gomoku()
    render = GameRender(gomoku)

    # 将用户输入的 search_depth 传入 AI
    ai = gomokuAI(gomoku, BoardState.BLACK, search_depth)
    ai2 = gomokuAI(gomoku, BoardState.WHITE, search_depth) # 如果双AI对战，也可以用这个深度

    result = BoardState.EMPTY

    # enable ai here
    enable_ai = True
    enable_ai2 = False

    # edit if ai plays first
    ai.first_step()
    result = gomoku.get_chess_result()
    render.change_state()

    while True:
        # ai vs ai section
        if enable_ai2:
            ai2.one_step()
            result = gomoku.get_chess_result()
            if result != BoardState.EMPTY:
                print(result, "wins")
                break
            if enable_ai:
                ai.one_step()
                result = gomoku.get_chess_result()
                if result != BoardState.EMPTY:
                    print(result, "wins")
                    break
            else:
                render.change_state()

        # pygame event, player vs. ai section
        for event in pygame.event.get():
            if event.type == QUIT:
                exit()
            elif event.type == MOUSEBUTTONDOWN:
                if render.one_step():
                    result = gomoku.get_chess_result()
                else:
                    continue
                if result != BoardState.EMPTY:
                    break
                if enable_ai:
                    # 渲染所有内容（防止AI思考时界面“假死”）
                    render.draw_all()
                    pygame.display.update()
                    
                    # AI 落子
                    ai.one_step()
                    result = gomoku.get_chess_result()
                else:
                    render.change_state()
        
        # draw - 使用新的渲染接口
        render.draw_all()

        if result != BoardState.EMPTY:
            render.draw_result(result)

        # update
        pygame.display.update()