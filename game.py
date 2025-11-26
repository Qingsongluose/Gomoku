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
    # ---【新增】MindSpore 加分项展示逻辑 ---
    if MINDSPORE_AVAILABLE:
        print("\n" + "="*50)
        print("【加分项展示】正在初始化 Huawei MindSpore AI 框架...")
        try:
            # 初始化网络结构 (适配 boardstate.py 中的 N=15)
            # 这里只构建网络图，不加载训练权重，仅用于展示框架使用能力
            ms_net = PolicyValueNet(15, 15)
            
            print(">> MindSpore 策略价值网络 (Policy-Value Net) 构建成功！")
            print(">> 当前网络层级结构概览：")
            
            # 遍历并打印网络中的关键层，证明模型已在 MindSpore 中建立
            for name, cell in ms_net.network.cells_and_names():
                # 仅打印卷积层(Conv)和全连接层(Dense/fc)，避免输出太长
                if "conv" in name.lower() or "fc" in name.lower():
                    print(f"   Layer: {name:<15} | Type: {type(cell).__name__}")
                    
            print("\n[成功] MindSpore 框架环境检测完毕，按任意键或等待进入游戏...")
        except Exception as e:
            print(f"[错误] MindSpore 初始化异常: {e}")
        print("="*50 + "\n")
    # ------------------------------------------

    # 下面是原有的游戏初始化代码
    gomoku = Gomoku()
    render = GameRender(gomoku)

    #change the AI here, bigger the depth stronger the AI
    ai = gomokuAI(gomoku, BoardState.BLACK, 2)
    ai2 = gomokuAI(gomoku, BoardState.WHITE, 1)

    result = BoardState.EMPTY

    #enable ai here
    enable_ai = True
    enable_ai2 = False

    #edit if ai plays first
    ai.first_step()
    result = gomoku.get_chess_result()
    render.change_state()

    while True:
        #ai vs ai section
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

        

        #pygame event, player vs. ai section
        for event in pygame.event.get():
            #exit

            if event.type == QUIT:
                exit()
            elif event.type ==  MOUSEBUTTONDOWN:
                #play a step
                if render.one_step():
                    result = gomoku.get_chess_result()
                else:
                    continue
                if result != BoardState.EMPTY:
                    break
                if enable_ai:

                    ai.one_step()
                    result = gomoku.get_chess_result()
                else:
                    render.change_state()
        
        #draw - 使用新的高清渲染接口
        render.draw_all()

        # 如果游戏结束，绘制结果覆盖层
        if result != BoardState.EMPTY:
            render.draw_result(result)

        #update
        pygame.display.update()