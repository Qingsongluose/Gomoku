# pygame implementation based on xerwin's tutorial and pygame documentation

import pygame
from pygame.locals import *
from boardstate import *
from gomoku import Gomoku

IMAGE_PATH = 'UI/'

# 提高窗口分辨率以增强清晰度
WIDTH = 800
HEIGHT = 800
MARGIN = 40
GRID = (WIDTH - 2 * MARGIN) / (N - 1)
PIECE = 48  # 增大棋子尺寸


class GameRender(object):

    def __init__(self, gomoku):
        self.__gomoku = gomoku

        # black starts first

        self.__currentPieceState = BoardState.BLACK

        # initialize pygame

        pygame.init()
        # 开启硬件加速和vsync，提高渲染性能和流畅度
        pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE)
        # 创建高质量的渲染表面
        self.__screen = pygame.display.get_surface()
        pygame.display.set_caption('五子棋 AI')
        
        # 设置抗锯齿渲染
        pygame.font.init()
        pygame.display.set_gamma(1.0)

        # 加载UI资源并优化图像质量
        try:
            self.__ui_chessboard = pygame.image.load(IMAGE_PATH + 'chessboard.jpg').convert()
            # 调整棋盘图像尺寸以适应新的窗口大小
            self.__ui_chessboard = pygame.transform.smoothscale(self.__ui_chessboard, (WIDTH, HEIGHT))
            
            # 加载棋子图像并优化质量
            self.__ui_piece_black = pygame.image.load(IMAGE_PATH + 'piece_black.png').convert_alpha()
            self.__ui_piece_white = pygame.image.load(IMAGE_PATH + 'piece_white.png').convert_alpha()
            
            # 使用smoothscale进行高质量缩放
            self.__ui_piece_black = pygame.transform.smoothscale(self.__ui_piece_black, (PIECE, PIECE))
            self.__ui_piece_white = pygame.transform.smoothscale(self.__ui_piece_white, (PIECE, PIECE))
        except Exception as e:
            print(f"加载图像资源出错: {e}")
            # 如果图像加载失败，使用默认图形
            self.__create_default_graphics()

    def coordinate_transform_map2pixel(self, i, j):

        # transform chessMap coordinates to UI

        return (MARGIN + j * GRID - PIECE / 2, MARGIN + i * GRID
                - PIECE / 2)

    def coordinate_transform_pixel2map(self, x, y):

        # transform UI coordinates to chessMap
        # 添加容错区域，改进位置判定精度
        
        # 计算最近的交叉点
        grid_i = (y - MARGIN) / GRID
        grid_j = (x - MARGIN) / GRID
        
        # 计算整数坐标
        i = int(round(grid_i))
        j = int(round(grid_j))
        
        # 检查是否在棋盘范围内
        if i < 0 or i >= N or j < 0 or j >= N:
            return (None, None)
        
        # 计算与最近交叉点的实际距离
        actual_x = MARGIN + j * GRID
        actual_y = MARGIN + i * GRID
        
        # 设置容错距离（可以点击的范围，设置为棋盘格子大小的1/3）
        tolerance = GRID / 3
        
        # 检查点击是否在容错范围内
        if abs(x - actual_x) <= tolerance and abs(y - actual_y) <= tolerance:
            return (i, j)
        else:
            # 如果不在容错范围内，返回None表示无效点击
            return (None, None)

    def __create_default_graphics(self):
        """如果无法加载图像资源，创建默认图形"""
        # 创建棋盘背景
        self.__ui_chessboard = pygame.Surface((WIDTH, HEIGHT))
        self.__ui_chessboard.fill((240, 190, 120))  # 木色背景
        
        # 绘制棋盘线条
        pygame.draw.rect(self.__ui_chessboard, (139, 69, 19), (MARGIN-2, MARGIN-2, WIDTH-2*MARGIN+4, HEIGHT-2*MARGIN+4), 4)
        for i in range(N):
            # 横线
            pygame.draw.line(self.__ui_chessboard, (0, 0, 0), 
                            (MARGIN, MARGIN + i * GRID), 
                            (WIDTH - MARGIN, MARGIN + i * GRID), 2)
            # 竖线
            pygame.draw.line(self.__ui_chessboard, (0, 0, 0), 
                            (MARGIN + i * GRID, MARGIN), 
                            (MARGIN + i * GRID, HEIGHT - MARGIN), 2)
        
        # 创建棋子
        self.__ui_piece_black = pygame.Surface((PIECE, PIECE), pygame.SRCALPHA)
        pygame.draw.circle(self.__ui_piece_black, (0, 0, 0), (PIECE//2, PIECE//2), PIECE//2)
        pygame.draw.circle(self.__ui_piece_black, (30, 30, 30), (PIECE//3, PIECE//3), PIECE//6)
        
        self.__ui_piece_white = pygame.Surface((PIECE, PIECE), pygame.SRCALPHA)
        pygame.draw.circle(self.__ui_piece_white, (255, 255, 255), (PIECE//2, PIECE//2), PIECE//2)
        pygame.draw.circle(self.__ui_piece_white, (220, 220, 220), (PIECE//3, PIECE//3), PIECE//6)
        pygame.draw.circle(self.__ui_piece_white, (0, 0, 0), (PIECE//2, PIECE//2), PIECE//2, 1)
    
    def draw_chess(self):
        # 绘制棋盘
        self.__screen.blit(self.__ui_chessboard, (0, 0))

        # 绘制棋子，添加轻微阴影增强立体感
        for i in range(0, N):
            for j in range(0, N):
                (x, y) = self.coordinate_transform_map2pixel(i, j)
                state = self.__gomoku.get_chessboard_state(i, j)
                
                if state == BoardState.BLACK:
                    # 添加轻微阴影
                    shadow_offset = 2
                    shadow_surface = pygame.Surface((PIECE, PIECE), pygame.SRCALPHA)
                    shadow_surface.fill((0, 0, 0, 80))
                    self.__screen.blit(shadow_surface, (x + shadow_offset, y + shadow_offset))
                    self.__screen.blit(self.__ui_piece_black, (x, y))
                elif state == BoardState.WHITE:
                    # 添加轻微阴影
                    shadow_offset = 2
                    shadow_surface = pygame.Surface((PIECE, PIECE), pygame.SRCALPHA)
                    shadow_surface.fill((0, 0, 0, 60))
                    self.__screen.blit(shadow_surface, (x + shadow_offset, y + shadow_offset))
                    self.__screen.blit(self.__ui_piece_white, (x, y))

    def draw_mouse(self):
        """绘制跟随鼠标的棋子，添加半透明效果和悬停检测"""
        # 获取鼠标位置
        (x, y) = pygame.mouse.get_pos()
        
        # 检查鼠标是否在棋盘有效区域内
        (i, j) = self.coordinate_transform_pixel2map(x, y)
        valid_position = i is not None and j is not None and self.__gomoku.get_chessboard_state(i, j) == BoardState.EMPTY
        
        # 如果在有效位置，绘制半透明的预览棋子
        if valid_position:
            # 创建半透明的临时表面
            temp_surface = pygame.Surface((PIECE, PIECE), pygame.SRCALPHA)
            
            if self.__currentPieceState == BoardState.BLACK:
                # 半透明黑色棋子
                temp_surface.fill((0, 0, 0, 128))  # 128是透明度
                pygame.draw.circle(temp_surface, (0, 0, 0, 128), (PIECE//2, PIECE//2), PIECE//2)
                pygame.draw.circle(temp_surface, (30, 30, 30, 128), (PIECE//3, PIECE//3), PIECE//6)
            else:
                # 半透明白色棋子
                temp_surface.fill((255, 255, 255, 128))
                pygame.draw.circle(temp_surface, (255, 255, 255, 128), (PIECE//2, PIECE//2), PIECE//2)
                pygame.draw.circle(temp_surface, (220, 220, 220, 128), (PIECE//3, PIECE//3), PIECE//6)
                pygame.draw.circle(temp_surface, (0, 0, 0, 128), (PIECE//2, PIECE//2), PIECE//2, 1)
            
            # 绘制到网格交叉点而不是鼠标位置
            (grid_x, grid_y) = self.coordinate_transform_map2pixel(i, j)
            self.__screen.blit(temp_surface, (grid_x, grid_y))
        else:
            # 不在有效位置时，绘制较小的半透明棋子跟随鼠标
            small_piece = PIECE // 1.3  # 缩小棋子尺寸
            temp_surface = pygame.Surface((small_piece, small_piece), pygame.SRCALPHA)
            
            if self.__currentPieceState == BoardState.BLACK:
                pygame.draw.circle(temp_surface, (0, 0, 0, 80), (small_piece//2, small_piece//2), small_piece//2)
            else:
                pygame.draw.circle(temp_surface, (255, 255, 255, 80), (small_piece//2, small_piece//2), small_piece//2)
                pygame.draw.circle(temp_surface, (0, 0, 0, 80), (small_piece//2, small_piece//2), small_piece//2, 1)
            
            self.__screen.blit(temp_surface, (x - small_piece/2, y - small_piece/2))

    def draw_result(self, result):
        # 扁平化设计风格 - 柔和绿色调主题
        try:
            # 尝试加载系统中更美观的字体
            font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], 40, True, False)
        except:
            # 后备方案
            font = pygame.font.SysFont('Arial', 40, True, False)
        
        # 构建结果文本
        tips = '游戏结束'
        
        # 基于扁平化设计图片，使用统一的柔和绿色调
        # 主背景色和边框色
        background_color = (255, 255, 255)  # 白色卡片背景
        border_color = (200, 240, 200)  # 柔和的浅绿色边框
        
        # 根据获胜方设置不同的强调颜色（使用绿色系变体）
        if result == BoardState.BLACK:
            sub_text = '黑方获胜'
            primary_color = (40, 40, 40)  # 近黑色文字
            secondary_color = (76, 175, 80)  # 绿色强调
        elif result == BoardState.WHITE:
            sub_text = '白方获胜'
            primary_color = (40, 40, 40)  # 近黑色文字
            secondary_color = (33, 150, 243)  # 蓝色强调
        else:
            sub_text = '平局'
            primary_color = (40, 40, 40)  # 近黑色文字
            secondary_color = (158, 158, 158)  # 灰色强调
        
        # 渲染主标题和副标题
        title_text = font.render(tips, True, primary_color)
        title_rect = title_text.get_rect()
        
        # 副标题使用稍小的字体
        try:
            sub_font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], 34, True, False)
        except:
            sub_font = pygame.font.SysFont('Arial', 34, True, False)
        
        sub_title_text = sub_font.render(sub_text, True, secondary_color)
        sub_title_rect = sub_title_text.get_rect()
        
        # 计算总尺寸和居中位置 - 增加更多留白
        total_height = title_rect.height + sub_title_rect.height + 25  # 增加垂直间距
        max_width = max(title_rect.width, sub_title_rect.width) + 60  # 增加水平边距
        
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        
        # 创建扁平化的背景卡片 - 更大的圆角
        card_radius = 24  # 更大的圆角，更柔和的视觉效果
        card_rect = pygame.Rect(0, 0, max_width, total_height)
        card_rect.center = (center_x, center_y)
        
        # 添加细微的阴影效果增强层次感（保持扁平化的整体风格）
        shadow_offset = 4
        shadow_rect = pygame.Rect(
            card_rect.left + shadow_offset,
            card_rect.top + shadow_offset,
            card_rect.width,
            card_rect.height
        )
        # 半透明阴影
        s = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        s.fill((0, 0, 0, 30))  # 半透明黑色阴影
        self.__screen.blit(s, (shadow_rect.left, shadow_rect.top), special_flags=pygame.BLEND_RGBA_SUB)
        
        # 绘制白色背景卡片
        pygame.draw.rect(self.__screen, background_color, card_rect, 0, border_radius=card_radius)
        
        # 添加柔和的边框 - 更粗一些
        pygame.draw.rect(self.__screen, border_color, card_rect, 3, border_radius=card_radius)
        
        # 计算文字位置 - 优化垂直居中
        title_rect.centerx = center_x
        title_rect.y = center_y - total_height // 2 + 20  # 调整标题垂直位置
        
        sub_title_rect.centerx = center_x
        sub_title_rect.y = title_rect.bottom + 15  # 增加标题和副标题之间的间距
        
        # 绘制文字
        self.__screen.blit(title_text, title_rect)
        self.__screen.blit(sub_title_text, sub_title_rect)

    def one_step(self):
        # 初始化坐标为None
        (i, j) = (None, None)

        # 获取鼠标点击状态
        mouse_button = pygame.mouse.get_pressed()

        # 检查是否为左键点击
        if mouse_button[0]:
            # 获取鼠标位置
            (x, y) = pygame.mouse.get_pos()
            # 使用改进后的坐标转换方法
            (i, j) = self.coordinate_transform_pixel2map(x, y)

        # 检查坐标是否有效
        if i is not None and j is not None:
            # 检查该位置是否已有棋子
            if self.__gomoku.get_chessboard_state(i, j) != BoardState.EMPTY:
                # 位置已有棋子，返回False
                return False
            else:
                # 有效位置且为空，放置棋子
                self.__gomoku.set_chessboard_state(i, j, self.__currentPieceState)
                return True

        # 无效点击或坐标不在容错范围内
        return False

    def draw_player_indicator(self):
        """绘制当前玩家指示器"""
        try:
            # 尝试加载中文字体
            font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], 24, True)
        except:
            font = pygame.font.SysFont('Arial', 24, True)
        
        # 绘制玩家指示器背景
        indicator_rect = pygame.Rect(20, HEIGHT - 60, 200, 40)
        pygame.draw.rect(self.__screen, (255, 255, 255, 180), indicator_rect, 0, 10)
        pygame.draw.rect(self.__screen, (200, 200, 200, 200), indicator_rect, 2, 10)
        
        # 显示当前玩家信息
        if self.__currentPieceState == BoardState.BLACK:
            text = font.render('当前玩家: 黑方', True, (50, 50, 50))
            # 绘制黑色小圆点指示器
            pygame.draw.circle(self.__screen, (0, 0, 0), (40, HEIGHT - 40), 10)
        else:
            text = font.render('当前玩家: 白方', True, (50, 50, 50))
            # 绘制白色小圆点指示器
            pygame.draw.circle(self.__screen, (255, 255, 255), (40, HEIGHT - 40), 10)
            pygame.draw.circle(self.__screen, (0, 0, 0), (40, HEIGHT - 40), 10, 1)
        
        # 绘制文字
        self.__screen.blit(text, (60, HEIGHT - 55))
    
    def draw_status_info(self):
        """绘制游戏状态信息"""
        try:
            font = pygame.font.SysFont(['SimHei', 'Microsoft YaHei', 'Arial'], 20)
        except:
            font = pygame.font.SysFont('Arial', 20)
        
        # 获取游戏步数
        move_count = 0
        for i in range(N):
            for j in range(N):
                if self.__gomoku.get_chessboard_state(i, j) != BoardState.EMPTY:
                    move_count += 1
        
        # 绘制步数信息
        steps_text = font.render(f'已下步数: {move_count}', True, (50, 50, 50))
        steps_bg = pygame.Rect(WIDTH - 150, HEIGHT - 35, 130, 30)
        pygame.draw.rect(self.__screen, (255, 255, 255, 180), steps_bg, 0, 8)
        self.__screen.blit(steps_text, (WIDTH - 145, HEIGHT - 32))
    
    def change_state(self):
        """切换当前玩家状态"""
        if self.__currentPieceState == BoardState.BLACK:
            self.__currentPieceState = BoardState.WHITE
        else:
            self.__currentPieceState = BoardState.BLACK
    
    def draw_all(self):
        """绘制所有游戏元素"""
        self.draw_chess()
        self.draw_mouse()
        self.draw_player_indicator()
        self.draw_status_info()



            