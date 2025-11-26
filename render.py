# render.py
# 基于 Pygame 的高清五子棋渲染引擎
# 优化内容：高清矢量绘图、扁平化动态图标、无需外部图片资源

import pygame
from pygame.locals import *
from boardstate import *
from gomoku import Gomoku

# --- 视觉配置参数 ---
WIDTH = 800
HEIGHT = 800
MARGIN = 40          # 棋盘边距
N = 15               # 棋盘路数
GRID = (WIDTH - 2 * MARGIN) / (N - 1)
PIECE_SIZE = 44      # 棋子直径

# --- 配色方案 (扁平化/护眼风格) ---
COLOR_BOARD_BG = (235, 205, 155)   # 棋盘背景：温暖木色
COLOR_GRID_LINE = (60, 60, 60)     # 网格线：深灰
COLOR_BLACK = (30, 30, 30)         # 黑棋
COLOR_WHITE = (245, 245, 245)      # 白棋
COLOR_SHADOW = (0, 0, 0, 50)       # 阴影：半透明黑
COLOR_HOVER = (0, 0, 0, 30)        # 鼠标悬停预览

class GameRender(object):

    def __init__(self, gomoku):
        self.__gomoku = gomoku
        self.__currentPieceState = BoardState.BLACK

        # 1. 初始化 Pygame
        pygame.init()
        
        # 2. 程序化生成并设置窗口图标 (必须在 set_mode 之前或之后调用)
        self.__create_flat_icon()

        # 3. 设置显示模式 (开启硬件加速和双缓冲)
        self.__screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.HWSURFACE | pygame.DOUBLEBUF)
        
        # 4. 设置标题
        pygame.display.set_caption('五子棋')
        
        # 5. 初始化字体系统
        self.fonts = self.__init_fonts()

    def __create_flat_icon(self):
        """
        使用代码动态绘制一个简洁美观的扁平化图标
        无需依赖外部 .ico 或 .png 文件
        """
        size = 64
        icon = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 背景：圆角矩形 (深蓝灰色)
        bg_color = (52, 73, 94)
        pygame.draw.rect(icon, bg_color, (0, 0, size, size), border_radius=12)
        
        # 装饰：简单的井字格线条
        line_color = (70, 90, 110)
        for i in range(1, 3):
            offset = i * (size // 3)
            pygame.draw.line(icon, line_color, (offset, 10), (offset, size-10), 2)
            pygame.draw.line(icon, line_color, (10, offset), (size-10, offset), 2)

        # 棋子元素
        # 黑子 (左下)
        pygame.draw.circle(icon, (30, 30, 30), (22, 42), 10)
        # 白子 (右上)
        pygame.draw.circle(icon, (236, 240, 241), (42, 22), 10)
        
        # 应用图标
        pygame.display.set_icon(icon)

    def __init_fonts(self):
        """加载中文字体，如果系统没有则回退到默认字体"""
        # 优先尝试的中文字体列表
        font_names = ['SimHei', 'Microsoft YaHei', 'PingFang SC', 'Arial']
        try:
            title_font = pygame.font.SysFont(font_names, 60, True)
            text_font = pygame.font.SysFont(font_names, 24, True)
        except:
            # 回退方案
            title_font = pygame.font.SysFont('Arial', 60, True)
            text_font = pygame.font.SysFont('Arial', 24, True)
        return {'title': title_font, 'text': text_font}

    def coordinate_transform_map2pixel(self, i, j):
        """网格坐标 -> 像素坐标"""
        return (MARGIN + j * GRID, MARGIN + i * GRID)

    def coordinate_transform_pixel2map(self, x, y):
        """像素坐标 -> 网格坐标 (含点击容错)"""
        grid_j = (x - MARGIN) / GRID
        grid_i = (y - MARGIN) / GRID
        
        j = int(round(grid_j))
        i = int(round(grid_i))
        
        if i < 0 or i >= N or j < 0 or j >= N:
            return (None, None)
        
        # 计算距离中心的偏差，只允许在交叉点附近点击
        cx, cy = self.coordinate_transform_map2pixel(i, j)
        dist_sq = (x - cx)**2 + (y - cy)**2
        # 有效点击半径：格子大小的 45%
        if dist_sq <= (GRID * 0.45)**2:
            return (i, j)
        
        return (None, None)

    def draw_board_background(self):
        """绘制纯矢量棋盘"""
        self.__screen.fill(COLOR_BOARD_BG)
        
        # 画边框
        rect = pygame.Rect(MARGIN, MARGIN, WIDTH - 2*MARGIN, HEIGHT - 2*MARGIN)
        pygame.draw.rect(self.__screen, COLOR_GRID_LINE, rect, 2)
        
        # 画内部网格
        for i in range(N):
            start_x, start_y = MARGIN, MARGIN + i * GRID
            end_x, end_y = WIDTH - MARGIN, MARGIN + i * GRID
            pygame.draw.line(self.__screen, COLOR_GRID_LINE, (start_x, start_y), (end_x, end_y), 1)
            
            start_x, start_y = MARGIN + i * GRID, MARGIN
            end_x, end_y = MARGIN + i * GRID, HEIGHT - MARGIN
            pygame.draw.line(self.__screen, COLOR_GRID_LINE, (start_x, start_y), (end_x, end_y), 1)
            
        # 画天元和星位 (5个黑点)
        points = [(N//2, N//2), (3, 3), (3, N-4), (N-4, 3), (N-4, N-4)]
        for pi, pj in points:
            cx, cy = self.coordinate_transform_map2pixel(pi, pj)
            pygame.draw.circle(self.__screen, COLOR_GRID_LINE, (int(cx), int(cy)), 4)

    def draw_piece_at(self, i, j, state, transparent=False):
        """绘制单个棋子"""
        cx, cy = self.coordinate_transform_map2pixel(i, j)
        radius = int(PIECE_SIZE / 2)
        
        # 颜色设定
        if state == BoardState.BLACK:
            color = COLOR_BLACK
            highlight = (80, 80, 80)
        else:
            color = COLOR_WHITE
            highlight = (255, 255, 255)
            
        alpha = 128 if transparent else 255
        
        # 1. 绘制阴影 (非透明模式下)
        if not transparent:
            shadow_surf = pygame.Surface((PIECE_SIZE, PIECE_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(shadow_surf, COLOR_SHADOW, (radius, radius), radius)
            self.__screen.blit(shadow_surf, (cx - radius + 3, cy - radius + 3))

        # 2. 绘制棋子主体
        piece_surf = pygame.Surface((PIECE_SIZE, PIECE_SIZE), pygame.SRCALPHA)
        pygame.draw.circle(piece_surf, color + (alpha,), (radius, radius), radius)

        # 3. 绘制高光 (增加立体感)
        if not transparent:
            hl_radius = int(radius * 0.25)
            pygame.draw.circle(piece_surf, highlight + (alpha,), 
                             (radius - int(radius*0.3), radius - int(radius*0.3)), hl_radius)

        # 4. 白棋加个边框防止混入背景
        if state == BoardState.WHITE:
            pygame.draw.circle(piece_surf, (180, 180, 180, alpha), (radius, radius), radius, 1)

        self.__screen.blit(piece_surf, (cx - radius, cy - radius))

    def draw_chess(self):
        """绘制所有棋子"""
        for i in range(N):
            for j in range(N):
                state = self.__gomoku.get_chessboard_state(i, j)
                if state != BoardState.EMPTY:
                    self.draw_piece_at(i, j, state)

    def draw_mouse_hover(self):
        """绘制鼠标悬停预览"""
        x, y = pygame.mouse.get_pos()
        i, j = self.coordinate_transform_pixel2map(x, y)
        if i is not None and j is not None:
            if self.__gomoku.get_chessboard_state(i, j) == BoardState.EMPTY:
                self.draw_piece_at(i, j, self.__currentPieceState, transparent=True)

    def draw_info(self):
        """绘制底部状态文字"""
        color_name = "黑棋" if self.__currentPieceState == BoardState.BLACK else "白棋"
        text = f"当前回合: {color_name}"
        text_surf = self.fonts['text'].render(text, True, (50, 50, 50))
        self.__screen.blit(text_surf, (20, HEIGHT - 35))

    def draw_result(self, result):
        """绘制游戏结束面板"""
        if result == BoardState.EMPTY:
            return

        # 蒙版
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 180))
        self.__screen.blit(overlay, (0, 0))

        # 文本
        if result == BoardState.BLACK:
            msg = "黑方获胜!"
            color = (50, 50, 50)
        elif result == BoardState.WHITE:
            msg = "白方获胜!"
            color = (50, 50, 50)
        else:
            msg = "平局!"
            color = (100, 100, 100)

        # 绘制面板背景
        center_x, center_y = WIDTH // 2, HEIGHT // 2
        panel_rect = pygame.Rect(0, 0, 320, 140)
        panel_rect.center = (center_x, center_y)
        
        # 阴影
        pygame.draw.rect(self.__screen, (0,0,0,30), panel_rect.move(4, 4), border_radius=15)
        # 实体
        pygame.draw.rect(self.__screen, (255, 255, 255), panel_rect, border_radius=15)
        pygame.draw.rect(self.__screen, (200, 200, 200), panel_rect, 2, border_radius=15)

        # 绘制文字
        title = self.fonts['title'].render("游戏结束", True, (80, 80, 80))
        subtitle = self.fonts['title'].render(msg, True, color)
        
        self.__screen.blit(title, title.get_rect(center=(center_x, center_y - 30)))
        self.__screen.blit(subtitle, subtitle.get_rect(center=(center_x, center_y + 30)))

    def draw_all(self):
        """主绘图入口"""
        self.draw_board_background()
        self.draw_chess()
        self.draw_mouse_hover()
        self.draw_info()

    def one_step(self):
        """处理鼠标点击落子"""
        if pygame.mouse.get_pressed()[0]:
            x, y = pygame.mouse.get_pos()
            i, j = self.coordinate_transform_pixel2map(x, y)
            
            if i is not None and j is not None:
                if self.__gomoku.get_chessboard_state(i, j) == BoardState.EMPTY:
                    self.__gomoku.set_chessboard_state(i, j, self.__currentPieceState)
                    return True
        return False

    def change_state(self):
        self.__currentPieceState = BoardState.WHITE if self.__currentPieceState == BoardState.BLACK else BoardState.BLACK