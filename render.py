# render.py
# 基于 Pygame 的高清五子棋渲染引擎
# 优化内容：高清分辨率、抗锯齿绘图、立体棋子、扁平化UI

import pygame
from pygame.locals import *
from boardstate import *
from gomoku import Gomoku

# --- 视觉配置 ---
# 提高窗口分辨率以增强清晰度
WIDTH = 800
HEIGHT = 800
# 棋盘参数
MARGIN = 40  # 边距
N = 15       # 棋盘路数 (与 boardstate.py 一致)
GRID = (WIDTH - 2 * MARGIN) / (N - 1)
PIECE_SIZE = 44  # 棋子直径

# 颜色定义 (RGB)
COLOR_BOARD_BG = (235, 205, 155)  # 温暖的木质背景色
COLOR_LINE = (60, 60, 60)         # 深灰色线条，比纯黑更柔和
COLOR_BLACK_PIECE = (30, 30, 30)  
COLOR_WHITE_PIECE = (245, 245, 245)
COLOR_HIGHLIGHT = (255, 255, 255) # 高光颜色
COLOR_SHADOW = (0, 0, 0, 50)      # 半透明阴影

class GameRender(object):

    def __init__(self, gomoku):
        self.__gomoku = gomoku
        self.__currentPieceState = BoardState.BLACK

        # 初始化 Pygame
        pygame.init()
        # 开启硬件加速和双缓冲
        self.__screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption('五子棋 AI - 高清重制版')
        
        # 初始化字体 (尝试加载系统字体以支持中文)
        self.fonts = self.__init_fonts()

    def __init_fonts(self):
        """尝试加载合适的中文字体，如果失败则使用默认字体"""
        font_names = ['SimHei', 'Microsoft YaHei', 'PingFang SC', 'Arial']
        try:
            title_font = pygame.font.SysFont(font_names, 60, True)
            text_font = pygame.font.SysFont(font_names, 24, True)
        except:
            title_font = pygame.font.SysFont('Arial', 60, True)
            text_font = pygame.font.SysFont('Arial', 24, True)
        return {'title': title_font, 'text': text_font}

    def coordinate_transform_map2pixel(self, i, j):
        """将网格坐标 (i,j) 转换为 屏幕像素坐标 (x,y)"""
        return (MARGIN + j * GRID, MARGIN + i * GRID)

    def coordinate_transform_pixel2map(self, x, y):
        """将屏幕像素坐标转换为网格坐标，包含点击容错逻辑"""
        grid_j = (x - MARGIN) / GRID
        grid_i = (y - MARGIN) / GRID
        
        # 四舍五入找最近的交叉点
        j = int(round(grid_j))
        i = int(round(grid_i))
        
        # 边界检查
        if i < 0 or i >= N or j < 0 or j >= N:
            return (None, None)
        
        # 计算实际交叉点坐标
        cx, cy = self.coordinate_transform_map2pixel(i, j)
        
        # 判定距离：点击点必须在交叉点周围一定范围内才有效 (格子的40%)
        dist_sq = (x - cx)**2 + (y - cy)**2
        if dist_sq <= (GRID * 0.45)**2:
            return (i, j)
        
        return (None, None)

    def draw_board_background(self):
        """绘制高清矢量棋盘"""
        # 1. 填充木质背景
        self.__screen.fill(COLOR_BOARD_BG)
        
        # 2. 绘制网格线
        # 画边框 (稍微粗一点)
        rect = pygame.Rect(MARGIN, MARGIN, WIDTH - 2*MARGIN, HEIGHT - 2*MARGIN)
        pygame.draw.rect(self.__screen, COLOR_LINE, rect, 2)
        
        # 画内部线
        for i in range(N):
            # 横线
            start_x, start_y = MARGIN, MARGIN + i * GRID
            end_x, end_y = WIDTH - MARGIN, MARGIN + i * GRID
            pygame.draw.line(self.__screen, COLOR_LINE, (start_x, start_y), (end_x, end_y), 1)
            
            # 竖线
            start_x, start_y = MARGIN + i * GRID, MARGIN
            end_x, end_y = MARGIN + i * GRID, HEIGHT - MARGIN
            pygame.draw.line(self.__screen, COLOR_LINE, (start_x, start_y), (end_x, end_y), 1)
            
        # 3. 绘制天元和星位 (5个小圆点)
        points = [(N//2, N//2), (3, 3), (3, N-4), (N-4, 3), (N-4, N-4)]
        for pi, pj in points:
            cx, cy = self.coordinate_transform_map2pixel(pi, pj)
            pygame.draw.circle(self.__screen, COLOR_LINE, (int(cx), int(cy)), 4)

    def draw_piece_at(self, i, j, state, transparent=False):
        """在指定位置绘制棋子 (带光影效果)"""
        cx, cy = self.coordinate_transform_map2pixel(i, j)
        cx, cy = int(cx), int(cy)
        radius = int(PIECE_SIZE / 2)
        
        if state == BoardState.EMPTY:
            return

        # 准备颜色
        if state == BoardState.BLACK:
            color_base = COLOR_BLACK_PIECE
            color_highlight = (80, 80, 80)
        else:
            color_base = COLOR_WHITE_PIECE
            color_highlight = COLOR_HIGHLIGHT

        # 如果是预览模式，设置透明度
        alpha = 128 if transparent else 255

        # 1. 绘制阴影 (仅在非透明模式下)
        if not transparent:
            shadow_surface = pygame.Surface((PIECE_SIZE, PIECE_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(shadow_surface, (0, 0, 0, 50), (radius, radius), radius)
            self.__screen.blit(shadow_surface, (cx - radius + 3, cy - radius + 3))

        # 2. 绘制棋子主体
        piece_surface = pygame.Surface((PIECE_SIZE, PIECE_SIZE), pygame.SRCALPHA)
        
        # 主体圆
        c = color_base + (alpha,)
        pygame.draw.circle(piece_surface, c, (radius, radius), radius)
        
        # 3. 绘制高光 (模拟3D质感)
        # 只有非透明时才画精细高光
        if not transparent:
            hl_radius = int(radius * 0.3)
            hl_offset = int(radius * 0.35)
            hl_color = color_highlight + (alpha,)
            # 简单的渐变模拟：画一个小一点的亮圆在左上角
            pygame.draw.circle(piece_surface, hl_color, (radius - hl_offset, radius - hl_offset), hl_radius)

        # 4. 绘制边框 (仅白棋需要，防止融入背景)
        if state == BoardState.WHITE:
            pygame.draw.circle(piece_surface, (180, 180, 180, alpha), (radius, radius), radius, 1)

        self.__screen.blit(piece_surface, (cx - radius, cy - radius))

    def draw_chess(self):
        """绘制所有已落下的棋子"""
        for i in range(N):
            for j in range(N):
                state = self.__gomoku.get_chessboard_state(i, j)
                self.draw_piece_at(i, j, state)

    def draw_mouse_hover(self):
        """绘制鼠标悬停的半透明预览棋子"""
        x, y = pygame.mouse.get_pos()
        i, j = self.coordinate_transform_pixel2map(x, y)
        
        if i is not None and j is not None:
            if self.__gomoku.get_chessboard_state(i, j) == BoardState.EMPTY:
                self.draw_piece_at(i, j, self.__currentPieceState, transparent=True)

    def draw_result(self, result):
        """绘制游戏结束提示框"""
        if result == BoardState.EMPTY:
            return

        # 文本内容
        text_str = "游戏结束"
        if result == BoardState.BLACK:
            sub_text_str = "黑方获胜!"
            color = (50, 50, 50)
        elif result == BoardState.WHITE:
            sub_text_str = "白方获胜!"
            color = (50, 50, 50)
        else:
            sub_text_str = "平局!"
            color = (100, 100, 100)

        # 创建半透明遮罩
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 150))
        self.__screen.blit(overlay, (0, 0))

        # 绘制卡片背景
        center_x, center_y = WIDTH // 2, HEIGHT // 2
        card_w, card_h = 300, 160
        card_rect = pygame.Rect(0, 0, card_w, card_h)
        card_rect.center = (center_x, center_y)
        
        # 阴影
        shadow_rect = card_rect.copy()
        shadow_rect.move_ip(4, 4)
        pygame.draw.rect(self.__screen, (0,0,0,50), shadow_rect, border_radius=12)
        # 实体
        pygame.draw.rect(self.__screen, (255, 255, 255), card_rect, border_radius=12)
        pygame.draw.rect(self.__screen, (200, 230, 200), card_rect, 3, border_radius=12)

        # 渲染文字
        title = self.fonts['title'].render(text_str, True, color)
        subtitle = self.fonts['title'].render(sub_text_str, True, (200, 50, 50)) # 红色副标题
        
        t_rect = title.get_rect(center=(center_x, center_y - 30))
        s_rect = subtitle.get_rect(center=(center_x, center_y + 30))
        
        self.__screen.blit(title, t_rect)
        self.__screen.blit(subtitle, s_rect)

    def draw_info(self):
        """绘制底部状态信息"""
        # 在底部显示当前该谁下
        text = "当前回合: " + ("黑棋" if self.__currentPieceState == BoardState.BLACK else "白棋")
        info_surf = self.fonts['text'].render(text, True, (20, 20, 20))
        self.__screen.blit(info_surf, (20, HEIGHT - 30))

    def draw_all(self):
        """主渲染循环调用此函数"""
        self.draw_board_background() # 1. 画背景
        self.draw_chess()            # 2. 画棋子
        self.draw_mouse_hover()      # 3. 画鼠标预览
        self.draw_info()             # 4. 画底部信息

    def one_step(self):
        """处理鼠标点击"""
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