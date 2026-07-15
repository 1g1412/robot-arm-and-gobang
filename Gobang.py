
"""
优雅五子棋 - 最终美化版
Python + Pygame 实现
功能：双人对战、人机对战、胜负判断、界面美化
"""

import pygame
import sys
import os
import random
import math

# ============================================================
# 常量定义
# ============================================================
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
BOARD_SIZE = 15
CELL_SIZE = 36
MARGIN = 30

BOARD_PIXEL = CELL_SIZE * (BOARD_SIZE - 1)
BOARD_ORIGIN_X = MARGIN + 10
BOARD_ORIGIN_Y = (WINDOW_HEIGHT - BOARD_PIXEL) // 2

# ============================================================
# 颜色定义 — 柔和日式配色
# ============================================================
# 背景：温暖的奶油米色
COLOR_BG = (248, 244, 235)
# 棋盘底板阴影
COLOR_BOARD_SHADOW = (185, 155, 125)
# 棋盘木色（柔和桦木色）
COLOR_BOARD = (235, 205, 165)
COLOR_BOARD_TOP = (240, 215, 180)
COLOR_BOARD_BOT = (225, 190, 145)
# 棋盘底色/圆角边框色
COLOR_BOARD_BORDER = (190, 155, 120)
# 棋盘线
COLOR_LINE = (90, 65, 40)
# 星位点
COLOR_STAR = (100, 75, 45)
# 黑子
COLOR_BLACK_BASE = (35, 30, 28)
COLOR_BLACK_HL = (90, 85, 80)
COLOR_BLACK_EDGE = (15, 12, 10)
# 白子
COLOR_WHITE_BASE = (248, 245, 238)
COLOR_WHITE_HL = (255, 255, 255)
COLOR_WHITE_EDGE = (175, 168, 155)
# 文字
COLOR_TEXT = (70, 50, 30)
COLOR_TEXT_HINT = (155, 125, 85)
COLOR_ACCENT = (170, 125, 60)
# 面板
COLOR_PANEL_BG = (240, 235, 222)
COLOR_PANEL_BORDER = (205, 190, 165)
COLOR_SEPARATOR = (215, 200, 175)
# 胜利横幅
COLOR_WIN_BG_BLACK = (42, 38, 35)
COLOR_WIN_BORDER_BLACK = (235, 200, 120)
COLOR_WIN_TEXT_BLACK = (245, 215, 140)
COLOR_WIN_BG_WHITE = (248, 243, 232)
COLOR_WIN_BORDER_WHITE = (110, 80, 40)
COLOR_WIN_TEXT_WHITE = (110, 50, 25)

# 按钮颜色（柔和版）
BTN_RESTART = (115, 165, 115)
BTN_RESTART_HOVER = (140, 190, 140)
BTN_UNDO = (185, 145, 90)
BTN_UNDO_HOVER = (205, 168, 112)
BTN_QUIT = (195, 90, 80)
BTN_QUIT_HOVER = (220, 112, 100)
BTN_MODE = (100, 140, 185)
BTN_MODE_HOVER = (125, 165, 210)
BTN_TEXT_COLOR = (255, 255, 255)

# AI
AI_DELAY_FRAMES = 15
AI_DIFFICULTY = 'medium'  # 默认难度：'easy' / 'medium' / 'hard'

# 动画
PARTICLE_COUNT = 40  # 胜利粒子数量

# 胜利高亮
HIGHLIGHT_PULSE_SPEED = 0.08
HIGHLIGHT_COLOR_BLACK = (255, 200, 50)   # 金色高亮
HIGHLIGHT_COLOR_WHITE = (255, 80, 60)    # 红色高亮
HIGHLIGHT_GLOW_RADIUS = 20               # 光晕半径


# ============================================================
# 字体加载
# ============================================================
def load_font(size, bold=False):
    """加载中文字体，按优先级尝试，失败则使用系统默认字体"""
    chinese_fonts = ["Microsoft YaHei", "SimHei", "SimSun", "KaiTi", "FangSong"]
    for font_name in chinese_fonts:
        font = pygame.font.SysFont(font_name, size, bold=bold)
        # 检查是否真正获取到了中文字体（SysFont 不会抛异常，总是返回默认字体）
        test_surf = font.render("中文", True, (0, 0, 0))
        if test_surf.get_width() > font.size("ab")[0]:
            return font
    return pygame.font.Font(None, size)


# ============================================================
# 初始化
# ============================================================
def init_game():
    os.environ["SDL_IME_SHOW_UI"] = "0"
    pygame.init()
    pygame.key.stop_text_input()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("优雅五子棋")
    return screen


# ============================================================
# 棋盘绘制 — 柔和渐变木色底板
# ============================================================
def draw_board(screen):
    screen.fill(COLOR_BG)

    # 底板阴影（更大更柔和）
    shadow_rect = pygame.Rect(
        BOARD_ORIGIN_X - MARGIN + 6,
        BOARD_ORIGIN_Y - MARGIN + 6,
        BOARD_PIXEL + MARGIN * 2,
        BOARD_PIXEL + MARGIN * 2,
    )
    pygame.draw.rect(screen, COLOR_BOARD_SHADOW, shadow_rect, border_radius=12)

    # 棋盘底板 — 用多条渐变横条模拟木纹
    board_x = BOARD_ORIGIN_X - MARGIN
    board_y = BOARD_ORIGIN_Y - MARGIN
    board_w = BOARD_PIXEL + MARGIN * 2
    board_h = BOARD_PIXEL + MARGIN * 2

    # 渐变底板
    steps = 30
    for i in range(steps):
        t = i / steps
        r = COLOR_BOARD_TOP[0] + int((COLOR_BOARD_BOT[0] - COLOR_BOARD_TOP[0]) * t)
        g = COLOR_BOARD_TOP[1] + int((COLOR_BOARD_BOT[1] - COLOR_BOARD_TOP[1]) * t)
        b = COLOR_BOARD_TOP[2] + int((COLOR_BOARD_BOT[2] - COLOR_BOARD_TOP[2]) * t)
        strip_y = board_y + int(board_h * i / steps)
        strip_h = int(board_h / steps) + 1
        strip_rect = pygame.Rect(board_x, strip_y, board_w, strip_h)
        pygame.draw.rect(screen, (r, g, b), strip_rect)

    # 圆角裁剪遮罩（用边框覆盖四角来模拟圆角）
    border_rect = pygame.Rect(board_x, board_y, board_w, board_h)
    pygame.draw.rect(screen, COLOR_BOARD_BORDER, border_rect, width=2, border_radius=12)
    # 覆盖圆角外内容
    _draw_rounded_mask(screen, board_x, board_y, board_w, board_h, 12)

    # 网格线
    for i in range(BOARD_SIZE):
        start_x = BOARD_ORIGIN_X
        start_y = BOARD_ORIGIN_Y + i * CELL_SIZE
        end_x = BOARD_ORIGIN_X + BOARD_PIXEL
        pygame.draw.line(screen, COLOR_LINE, (start_x, start_y), (end_x, start_y), 1)

        start_x = BOARD_ORIGIN_X + i * CELL_SIZE
        start_y = BOARD_ORIGIN_Y
        end_y = BOARD_ORIGIN_Y + BOARD_PIXEL
        pygame.draw.line(screen, COLOR_LINE, (start_x, start_y), (start_x, end_y), 1)

    # 星位（柔和的圆点）
    star_positions = [
        (3, 3), (3, 7), (3, 11),
        (7, 3), (7, 7), (7, 11),
        (11, 3), (11, 7), (11, 11),
    ]
    for col, row in star_positions:
        cx = BOARD_ORIGIN_X + col * CELL_SIZE
        cy = BOARD_ORIGIN_Y + row * CELL_SIZE
        pygame.draw.circle(screen, COLOR_STAR, (cx, cy), 4)
        pygame.draw.circle(screen, (*COLOR_STAR, 120),
                           (cx, cy), 6, width=1)


def _draw_rounded_mask(screen, x, y, w, h, r):
    """用背景色填充圆角外的四角区域"""
    # 左上
    pygame.draw.rect(screen, COLOR_BG, (x, y, r, r))
    pygame.draw.circle(screen, COLOR_BG, (x + r, y + r), r)
    # 右上
    pygame.draw.rect(screen, COLOR_BG, (x + w - r, y, r, r))
    pygame.draw.circle(screen, COLOR_BG, (x + w - r, y + r), r)
    # 左下
    pygame.draw.rect(screen, COLOR_BG, (x, y + h - r, r, r))
    pygame.draw.circle(screen, COLOR_BG, (x + r, y + h - r), r)
    # 右下
    pygame.draw.rect(screen, COLOR_BG, (x + w - r, y + h - r, r, r))
    pygame.draw.circle(screen, COLOR_BG, (x + w - r, y + h - r), r)


# ============================================================
# 棋子绘制 — 多层阴影 + 径向渐变 + 柔和高光
# ============================================================
def draw_stone(screen, col, row, color, cx=None, cy=None):
    if cx is None and cy is None:
        cx = BOARD_ORIGIN_X + col * CELL_SIZE
        cy = BOARD_ORIGIN_Y + row * CELL_SIZE
    radius = CELL_SIZE // 2 - 2

    if color == 'black':
        base = COLOR_BLACK_BASE
        hl = COLOR_BLACK_HL
        edge = COLOR_BLACK_EDGE
        mid = (50, 48, 45)
    else:
        base = COLOR_WHITE_BASE
        hl = COLOR_WHITE_HL
        edge = COLOR_WHITE_EDGE
        mid = (200, 195, 185)

    # 1. 底部环境光遮蔽（大而淡的阴影）
    ao_surface = pygame.Surface((radius * 3, radius * 3), pygame.SRCALPHA)
    for i in range(radius, 0, -1):
        alpha = max(0, 15 - i)
        pygame.draw.circle(ao_surface, (0, 0, 0, alpha),
                           (radius * 3 // 2, radius * 3 // 2), i + 1)
    screen.blit(ao_surface,
                (cx - radius * 3 // 2 + 2, cy - radius * 3 // 2 + 3))

    # 2. 棋子阴影（偏移）
    shadow_surface = pygame.Surface((radius * 2 + 8, radius * 2 + 8), pygame.SRCALPHA)
    for i in range(radius + 2, 0, -1):
        alpha = max(0, 70 - i * 3)
        pygame.draw.circle(shadow_surface, (0, 0, 0, alpha),
                           (radius + 4, radius + 4), i)
    screen.blit(shadow_surface, (cx - radius - 4 + 3, cy - radius - 4 + 3))

    # 3. 棋子主体 — 径向渐变
    stone_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    center = radius
    for i in range(radius, 0, -1):
        t = i / radius
        if color == 'black':
            # 黑子：从浅灰到深黑
            rr = int(mid[0] + (base[0] - mid[0]) * t * t)
            gg = int(mid[1] + (base[1] - mid[1]) * t * t)
            bb = int(mid[2] + (base[2] - mid[2]) * t * t)
        else:
            # 白子：从亮白到浅灰
            rr = int(hl[0] + (base[0] - hl[0]) * (1 - t))
            gg = int(hl[1] + (base[1] - hl[1]) * (1 - t))
            bb = int(hl[2] + (base[2] - hl[2]) * (1 - t))
        pygame.draw.circle(stone_surface, (rr, gg, bb, 255), (center, center), i)
    screen.blit(stone_surface, (cx - radius, cy - radius))

    # 4. 边缘线
    pygame.draw.circle(screen, edge, (cx, cy), radius, width=1)

    # 5. 柔和高光点（左上侧）
    hl_radius = max(2, radius // 3)
    hl_x = cx - radius // 3
    hl_y = cy - radius // 3
    # 高光光晕
    glow_surface = pygame.Surface((hl_radius * 5, hl_radius * 5), pygame.SRCALPHA)
    for i in range(hl_radius + 2, 0, -1):
        alpha = max(0, 100 - i * 15)
        if color == 'black':
            glow_color = (*hl, alpha)
        else:
            glow_color = (255, 255, 255, alpha)
        pygame.draw.circle(glow_surface, glow_color,
                           (hl_radius * 5 // 2, hl_radius * 5 // 2), i)
    screen.blit(glow_surface,
                (hl_x - hl_radius * 5 // 2, hl_y - hl_radius * 5 // 2))

    # 高光实心点
    pygame.draw.circle(screen, hl, (hl_x, hl_y), hl_radius)


# ============================================================
# 坐标转换
# ============================================================
def screen_to_board(mouse_x, mouse_y):
    col = round((mouse_x - BOARD_ORIGIN_X) / CELL_SIZE)
    row = round((mouse_y - BOARD_ORIGIN_Y) / CELL_SIZE)
    if 0 <= col < BOARD_SIZE and 0 <= row < BOARD_SIZE:
        cx = BOARD_ORIGIN_X + col * CELL_SIZE
        cy = BOARD_ORIGIN_Y + row * CELL_SIZE
        if abs(mouse_x - cx) <= CELL_SIZE // 2 and abs(mouse_y - cy) <= CELL_SIZE // 2:
            return col, row
    return None


# ============================================================
# 胜负判断
# ============================================================
def check_winner(board, col, row):
    """判断胜负，返回 (player, winning_cells) 或 None。
    winning_cells 是连成五子的所有坐标列表 [(c, r), ...]，用于高亮显示。"""
    player = board[row][col]
    if player is None:
        return None
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for dc, dr in directions:
        cells = [(col, row)]
        c, r = col + dc, row + dr
        while 0 <= c < BOARD_SIZE and 0 <= r < BOARD_SIZE and board[r][c] == player:
            cells.append((c, r))
            c += dc
            r += dr
        c, r = col - dc, row - dr
        while 0 <= c < BOARD_SIZE and 0 <= r < BOARD_SIZE and board[r][c] == player:
            cells.insert(0, (c, r))
            c -= dc
            r -= dr
        if len(cells) >= 5:
            return (player, cells)
    return None


def is_board_full(board):
    """检查棋盘是否已满（平局）"""
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] is None:
                return False
    return True


# ============================================================
# AI 引擎 — 三级难度
# ============================================================
def ai_move(board, ai_color='white', difficulty='medium'):
    """AI 落子决策。
    ai_color: AI 执子颜色（'black' 或 'white'）
    difficulty: 'easy' / 'medium' / 'hard'
    """
    opponent = 'black' if ai_color == 'white' else 'white'
    ai_player = ai_color

    # 通用：五连拦截与取胜（所有难度共用）
    urgent_opp = _find_urgent(board, opponent)
    if urgent_opp:
        return urgent_opp
    urgent_ai = _find_urgent(board, ai_player)
    if urgent_ai:
        return urgent_ai

    empty_positions = _get_empty_near_stones(board)
    if not empty_positions:
        return None

    total_stones = sum(1 for r in range(BOARD_SIZE)
                       for c in range(BOARD_SIZE) if board[r][c] is not None)
    if total_stones <= 1:
        return _first_move(board)

    if difficulty == 'easy':
        return _ai_easy(board, empty_positions, ai_player, opponent)
    elif difficulty == 'medium':
        return _ai_medium(board, empty_positions, ai_player, opponent)
    else:  # hard
        return _ai_hard(board, empty_positions, ai_player, opponent)


# ---- 通用工具函数 ----

def _get_empty_near_stones(board):
    """获取所有与已有棋子相邻的空位（距离 <= 2），缩小搜索范围"""
    near = set()
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] is not None:
                for dr in range(-2, 3):
                    for dc in range(-2, 3):
                        nr, nc = r + dr, c + dc
                        if (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE
                                and board[nr][nc] is None):
                            near.add((nc, nr))
    if not near:
        # 棋盘全空时，返回中心
        return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]
    return list(near)


def _first_move(board):
    """首步落子：优先中心附近"""
    center = BOARD_SIZE // 2
    candidates = [(center, center), (center + 1, center),
                  (center, center + 1), (center - 1, center),
                  (center, center - 1)]
    random.shuffle(candidates)
    for c, r in candidates:
        if 0 <= c < BOARD_SIZE and 0 <= r < BOARD_SIZE and board[r][c] is None:
            return (c, r)
    return None


def _find_urgent(board, player):
    """查找是否有立即五连的位置（用于拦截或取胜）"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] is not None:
                continue
            board[r][c] = player
            try:
                for dc, dr in directions:
                    count = 1
                    cr, rr = c + dc, r + dr
                    while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
                           and board[rr][cr] == player):
                        count += 1
                        cr += dc
                        rr += dr
                    cr, rr = c - dc, r - dr
                    while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
                           and board[rr][cr] == player):
                        count += 1
                        cr -= dc
                        rr -= dr
                    if count >= 5:
                        return (c, r)
            finally:
                board[r][c] = None
    return None


def _evaluate_position(board, col, row, player):
    """评估某位置对某玩家的价值（基础版，用于简单/中等难度）"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    score = 0
    for dc, dr in directions:
        count = 1
        open_ends = 0
        cr, rr = col + dc, row + dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr += dc
            rr += dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1
        cr, rr = col - dc, row - dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr -= dc
            rr -= dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        if count >= 5:
            score += 10000
        elif count == 4:
            score += 1000 if open_ends == 2 else 500 if open_ends == 1 else 0
        elif count == 3:
            score += 100 if open_ends == 2 else 50 if open_ends == 1 else 0
        elif count == 2:
            score += 10 if open_ends == 2 else 5 if open_ends == 1 else 0
        elif count == 1:
            score += 1 if open_ends >= 1 else 0
    return score


# ---- 简单级 AI ----
# 策略：防守活三 + 随机落子，适合入门

def _ai_easy(board, empty_positions, ai_player, opponent):
    """简单级 AI：优先防守活三，否则随机落子"""
    # 1. 检测对手活三（open 两端都空的连续三子），优先拦截
    three_moves = _find_open_three(board, opponent)
    if three_moves:
        return random.choice(three_moves)

    # 2. 随机落子（带微弱偏向——靠近棋盘中心）
    # 从空位中选取离中心近的位置，增加一点随机性
    center = BOARD_SIZE // 2
    candidates = empty_positions[:]
    random.shuffle(candidates)
    # 有 30% 概率完全随机，70% 概率偏向中心
    if random.random() < 0.7:
        # 按距离中心排序取前一半
        candidates.sort(key=lambda p: abs(p[0] - center) + abs(p[1] - center))
        half = max(3, len(candidates) // 2)
        return random.choice(candidates[:half])
    return random.choice(candidates)


def _find_open_three(board, player):
    """查找对手的活三位置（两端都开放的三连），返回需要拦截的空位列表"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    result = set()

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == player:
                for dc, dr in directions:
                    # 沿方向收集连续棋子
                    cells = [(c, r)]
                    cr, rr = c + dc, r + dr
                    while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
                           and board[rr][cr] == player):
                        cells.append((cr, rr))
                        cr += dc
                        rr += dr
                    if len(cells) == 3:
                        # 检查两端是否开放
                        # 前方
                        fwd_c, fwd_r = cells[2][0] + dc, cells[2][1] + dr
                        fwd_open = (0 <= fwd_c < BOARD_SIZE and 0 <= fwd_r < BOARD_SIZE
                                    and board[fwd_r][fwd_c] is None)
                        # 后方
                        bwd_c, bwd_r = cells[0][0] - dc, cells[0][1] - dr
                        bwd_open = (0 <= bwd_c < BOARD_SIZE and 0 <= bwd_r < BOARD_SIZE
                                    and board[bwd_r][bwd_c] is None)
                        if fwd_open and bwd_open:
                            # 两端开放 = 活三，两端都需要拦截
                            result.add((fwd_c, fwd_r))
                            result.add((bwd_c, bwd_r))
    return list(result)


# ---- 中等级 AI ----
# 策略：优先防守，全面提升拦截效率（拦截活三、冲四等威胁）

def _ai_medium(board, empty_positions, ai_player, opponent):
    """中等级 AI：权重评估，防守优先"""
    # 1. 检测对手活三和冲四威胁
    threats = _find_threats(board, opponent)
    if threats:
        return random.choice(threats)

    # 2. 检查自己是否有可进攻的好位置
    ai_threats = _find_threats(board, ai_player)
    if ai_threats:
        return random.choice(ai_threats)

    # 3. 权重评估（防守权重更高）
    best_score = -1
    best_moves = []
    for c, r in empty_positions:
        defense = _evaluate_position(board, c, r, opponent)
        offense = _evaluate_position(board, c, r, ai_player)
        score = defense * 7 + offense * 3  # 防守权重高
        if score > best_score:
            best_score = score
            best_moves = [(c, r)]
        elif score == best_score:
            best_moves.append((c, r))

    return random.choice(best_moves) if best_moves else None


def _find_threats(board, player):
    """查找需要立即处理的威胁位置（活三的堵口、冲四的拦截点）"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    threats = set()

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == player:
                for dc, dr in directions:
                    cells = [(c, r)]
                    cr, rr = c + dc, r + dr
                    while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
                           and board[rr][cr] == player):
                        cells.append((cr, rr))
                        cr += dc
                        rr += dr

                    if len(cells) == 4:
                        # 冲四：一端堵死、一端开放
                        fwd_c, fwd_r = cells[-1][0] + dc, cells[-1][1] + dr
                        fwd_open = (0 <= fwd_c < BOARD_SIZE and 0 <= fwd_r < BOARD_SIZE
                                    and board[fwd_r][fwd_c] is None)
                        bwd_c, bwd_r = cells[0][0] - dc, cells[0][1] - dr
                        bwd_open = (0 <= bwd_c < BOARD_SIZE and 0 <= bwd_r < BOARD_SIZE
                                    and board[bwd_r][bwd_c] is None)
                        if fwd_open:
                            threats.add((fwd_c, fwd_r))
                        if bwd_open:
                            threats.add((bwd_c, bwd_r))

                    elif len(cells) == 3:
                        fwd_c, fwd_r = cells[-1][0] + dc, cells[-1][1] + dr
                        fwd_open = (0 <= fwd_c < BOARD_SIZE and 0 <= fwd_r < BOARD_SIZE
                                    and board[fwd_r][fwd_c] is None)
                        bwd_c, bwd_r = cells[0][0] - dc, cells[0][1] - dr
                        bwd_open = (0 <= bwd_c < BOARD_SIZE and 0 <= bwd_r < BOARD_SIZE
                                    and board[bwd_r][bwd_c] is None)
                        # 活三（两端开放）或眠三（一端开放）
                        if fwd_open:
                            threats.add((fwd_c, fwd_r))
                        if bwd_open:
                            threats.add((bwd_c, bwd_r))

    return list(threats)


# ---- 困难级 AI ----
# 策略：多条件权重评估，兼顾进攻与防守，能主动构建连子和抢占关键点

def _ai_hard(board, empty_positions, ai_player, opponent):
    """困难级 AI：高级权重评估 + 模式识别"""
    best_score = -1
    best_moves = []

    for c, r in empty_positions:
        score = _evaluate_hard(board, c, r, ai_player, opponent)

        if score > best_score:
            best_score = score
            best_moves = [(c, r)]
        elif score == best_score:
            best_moves.append((c, r))

    return random.choice(best_moves) if best_moves else None


def _evaluate_hard(board, col, row, ai_player, opponent):
    """困难级综合评分：考虑连子模式、开放度、位置价值等"""
    score = 0

    # 1. 攻防评分
    defense = _evaluate_pattern(board, col, row, opponent)
    offense = _evaluate_pattern(board, col, row, ai_player)
    score += defense * 6 + offense * 4

    # 2. 活三/冲四 特殊加分
    # 检测落子后是否形成活三或冲四
    board[row][col] = ai_player
    try:
        if _has_open_three(board, col, row, ai_player):
            score += 800  # 自己形成活三
        if _has_rush_four(board, col, row, ai_player):
            score += 3000  # 自己形成冲四（对方必须应）
    finally:
        board[row][col] = None

    board[row][col] = opponent
    try:
        if _has_open_three(board, col, row, opponent):
            score += 1200  # 阻止对手活三（权重更高）
        if _has_rush_four(board, col, row, opponent):
            score += 5000  # 阻止对手冲四（必须拦截）
    finally:
        board[row][col] = None

    # 3. 双活二加分（容易发展成活三）
    double_two = _count_double_two(board, col, row, ai_player)
    score += double_two * 150

    # 4. 位置价值：靠近中心、靠近已有棋子
    center = BOARD_SIZE // 2
    dist_center = abs(col - center) + abs(row - center)
    score += max(0, 10 - dist_center) * 2  # 中心附近加分

    # 5. 周边棋子密度加分（抢占关键区域）
    density = _count_nearby_stones(board, col, row, 2)
    score += density * 5

    return score


def _evaluate_pattern(board, col, row, player):
    """评估落子后的连子模式得分"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    score = 0
    for dc, dr in directions:
        count = 1
        open_ends = 0

        cr, rr = col + dc, row + dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr += dc
            rr += dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        cr, rr = col - dc, row - dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr -= dc
            rr -= dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        if count >= 5:
            score += 100000
        elif count == 4:
            if open_ends == 2:
                score += 50000  # 活四（必胜）
            elif open_ends == 1:
                score += 3000   # 冲四
        elif count == 3:
            if open_ends == 2:
                score += 800    # 活三
            elif open_ends == 1:
                score += 200    # 眠三
        elif count == 2:
            if open_ends == 2:
                score += 50     # 活二
            elif open_ends == 1:
                score += 10
        elif count == 1:
            if open_ends >= 1:
                score += 2

    return score


def _has_open_three(board, col, row, player):
    """检查在 (col, row) 位置落子后，是否形成了活三"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for dc, dr in directions:
        count = 1
        open_ends = 0

        cr, rr = col + dc, row + dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr += dc
            rr += dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        cr, rr = col - dc, row - dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr -= dc
            rr -= dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        if count == 3 and open_ends == 2:
            return True
    return False


def _has_rush_four(board, col, row, player):
    """检查在 (col, row) 位置落子后，是否形成了冲四"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for dc, dr in directions:
        count = 1
        open_ends = 0

        cr, rr = col + dc, row + dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr += dc
            rr += dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        cr, rr = col - dc, row - dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr -= dc
            rr -= dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        if count == 4 and open_ends == 1:
            return True
    return False


def _count_double_two(board, col, row, player):
    """计算落子后在多少个方向上形成活二（用于评估发展潜力）"""
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    two_count = 0
    for dc, dr in directions:
        count = 1
        open_ends = 0

        cr, rr = col + dc, row + dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr += dc
            rr += dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        cr, rr = col - dc, row - dr
        while (0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE
               and board[rr][cr] == player):
            count += 1
            cr -= dc
            rr -= dr
        if 0 <= cr < BOARD_SIZE and 0 <= rr < BOARD_SIZE and board[rr][cr] is None:
            open_ends += 1

        if count == 2 and open_ends == 2:
            two_count += 1
    return two_count


def _count_nearby_stones(board, col, row, radius):
    """统计指定位置周围半径内的棋子数量"""
    count = 0
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE
                    and board[nr][nc] is not None):
                count += 1
    return count


# ============================================================
# 按钮工具
# ============================================================
# get_button_rects 不再需要，按钮在 draw_panel 内直接计算



def draw_button(screen, rect, text, base_color, hover_color, is_hovered):
    color = hover_color if is_hovered else base_color

    # 柔和的阴影
    shadow_rect = rect.copy()
    shadow_rect.y += 2
    pygame.draw.rect(screen, (170, 160, 150), shadow_rect, border_radius=8)

    # 主体
    pygame.draw.rect(screen, color, rect, border_radius=8)

    # 顶部柔和高光
    highlight_rect = pygame.Rect(rect.x + 3, rect.y + 2, rect.w - 6, rect.h // 3)
    hl_color = tuple(min(255, c + 50) for c in color)
    pygame.draw.rect(screen, hl_color, highlight_rect, border_radius=3)

    # 底部暗边
    dark_rect = pygame.Rect(rect.x + 3, rect.y + rect.h * 2 // 3, rect.w - 6, rect.h // 3 - 2)
    dark_color = tuple(max(0, c - 30) for c in color)
    pygame.draw.rect(screen, dark_color, dark_rect, border_radius=3)

    # 文字
    font_btn = load_font(16, bold=True)
    text_surface = font_btn.render(text, True, BTN_TEXT_COLOR)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)


def get_hovered_button(mouse_pos, button_rects):
    for rect, btn_id in button_rects:
        if rect.collidepoint(mouse_pos):
            return btn_id
    return None


# ============================================================
# 模式切换按钮
# ============================================================
def get_mode_button_rect(panel_x, panel_w, mode_btn_y):
    """获取模式切换按钮的 Rect"""
    pad = 14
    btn_w = panel_w - pad * 2
    btn_h = 28
    btn_x = panel_x + pad
    return pygame.Rect(btn_x, mode_btn_y, btn_w, btn_h)


# ============================================================
# 右侧信息面板 — 重新布局
# ============================================================
def draw_panel(screen, current_player, board, game_mode, winner=None,
               hovered_btn=None, hovered_mode=False, frame_count=0,
               player_side=None, ai_color=None, ai_difficulty='medium'):
    # 面板与棋盘外框精确上下左右对齐
    # 棋盘外框: board_x = BOARD_ORIGIN_X - MARGIN, board_y = BOARD_ORIGIN_Y - MARGIN
    # 面板右边缘到窗口右边缘 = 棋盘左边缘到窗口左边缘
    board_left = BOARD_ORIGIN_X - MARGIN  # 棋盘外框左边到窗口左边距离
    panel_right_margin = board_left       # 对称边距
    panel_x = BOARD_ORIGIN_X + BOARD_PIXEL + MARGIN + 8  # 面板左边缘（棋盘右边 + 间距）
    panel_y = BOARD_ORIGIN_Y - MARGIN                     # 面板上边缘 = 棋盘外框上边缘
    panel_w = WINDOW_WIDTH - panel_x - panel_right_margin # 面板宽度
    panel_h = BOARD_PIXEL + MARGIN * 2                    # 面板高度 = 棋盘外框高度

    # 面板背景 + 边框
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
    pygame.draw.rect(screen, COLOR_PANEL_BG, panel_rect, border_radius=12)
    pygame.draw.rect(screen, COLOR_PANEL_BORDER, panel_rect, width=2, border_radius=12)

    # 面板内容区内边距
    pad = 14
    px = panel_x + pad
    py = panel_y + pad
    content_w = panel_w - pad * 2  # 内容可用宽度
    content_right = panel_x + panel_w - pad

    font_title = load_font(17, bold=True)
    font_label = load_font(15, bold=True)
    font_value = load_font(15)
    font_hint = load_font(12)

    # ============ 1. 对战模式区域 ============
    title = font_title.render("对战模式", True, COLOR_ACCENT)
    screen.blit(title, (px, py))

    mode_text = "双人对战" if game_mode == 'pvp' else "人机对战"
    mode_surface = font_value.render(mode_text, True, COLOR_TEXT)
    screen.blit(mode_surface, (px, py + 24))

    # 玩家执子信息（仅人机模式显示）
    side_text_y = py + 24
    if game_mode == 'pve' and player_side is not None:
        if player_side == 'black':
            side_info = "您执 ● 黑棋"
        elif player_side == 'white':
            side_info = "您执 ○ 白棋"
        elif player_side == 'random':
            # 根据 ai_color 判断实际分配结果
            if ai_color == 'white':
                side_info = "● 您执黑棋（随机）"
            else:
                side_info = "○ 您执白棋（随机）"
        side_surf = font_hint.render(side_info, True, COLOR_TEXT_HINT)
        screen.blit(side_surf, (px + mode_surface.get_width() + 16, side_text_y))

    # 难度显示（仅人机模式显示）
    if game_mode == 'pve':
        diff_labels = {'easy': '简 单', 'medium': '中 等', 'hard': '困 难'}
        diff_colors_map = {
            'easy': (100, 160, 100),
            'medium': (190, 150, 50),
            'hard': (190, 70, 50),
        }
        diff_label = diff_labels.get(ai_difficulty, '中等')
        diff_color = diff_colors_map.get(ai_difficulty, COLOR_ACCENT)
        diff_surf = font_hint.render(f"难度：{diff_label}", True, diff_color)
        screen.blit(diff_surf, (px, py + 44))

    # 模式切换按钮
    mode_btn_rect = get_mode_button_rect(panel_x, panel_w, py + 46)
    switch_text = "切换为 人机对战" if game_mode == 'pvp' else "切换为 双人对战"
    draw_button(screen, mode_btn_rect, switch_text,
                BTN_MODE, BTN_MODE_HOVER, hovered_mode)

    # 分隔线
    sep1_y = mode_btn_rect.bottom + 14
    pygame.draw.line(screen, COLOR_SEPARATOR,
                     (px, sep1_y), (content_right, sep1_y), 1)

    # ============ 2. 当前回合区域 ============
    sec2_y = sep1_y + 14
    label_turn = font_label.render("当前回合", True, COLOR_ACCENT)
    screen.blit(label_turn, (px, sec2_y))

    # 回合文字
    if winner is None:
        if current_player == 'black':
            turn_text = "● 黑棋回合"
            turn_color = (35, 30, 28)
        else:
            turn_text = "○ 白棋回合"
            turn_color = (160, 120, 70)
    elif winner == 'draw':
        turn_text = "━ 平局 ━"
        turn_color = (120, 100, 80)
    else:
        if winner == 'black':
            turn_text = "● 黑棋胜利！"
            turn_color = (35, 30, 28)
        else:
            turn_text = "○ 白棋胜利！"
            turn_color = (160, 120, 70)

    turn_surface = font_value.render(turn_text, True, turn_color)
    screen.blit(turn_surface, (px, sec2_y + 22))

    # 棋子指示器 — 放在回合文字右侧同一行，不会超出面板
    stone_radius = 12  # 面板内棋子稍小
    stone_cx = px + turn_surface.get_width() + stone_radius + 10
    stone_cy = sec2_y + 22 + turn_surface.get_height() // 2
    # 胜利时显示赢家棋子，否则显示当前回合玩家棋子
    display_player = winner if (winner is not None and winner != 'draw') else current_player
    _draw_panel_stone(screen, stone_cx, stone_cy, stone_radius, display_player)

    # AI 提示 / 游戏结束提示
    hint_y = sec2_y + 46
    if winner is None and game_mode == 'pve' and ai_color is not None and current_player == ai_color:
        alpha = 128 + int(127 * abs(math.sin(frame_count * 0.08)))
        hint_surf = font_hint.render("AI 思考中...", True, COLOR_TEXT_HINT)
        hint_surf.set_alpha(alpha)
        screen.blit(hint_surf, (px, hint_y))
    elif winner is not None:
        hint = font_hint.render("游戏已结束", True, COLOR_TEXT_HINT)
        screen.blit(hint, (px, hint_y))

    # 分隔线
    sep2_y = hint_y + 22
    pygame.draw.line(screen, COLOR_SEPARATOR,
                     (px, sep2_y), (content_right, sep2_y), 1)

    # ============ 3. 统计信息区域 ============
    sec3_y = sep2_y + 14
    label_stat = font_label.render("游戏统计", True, COLOR_ACCENT)
    screen.blit(label_stat, (px, sec3_y))

    count = sum(1 for r in board for cell in r if cell is not None)
    stat_surface = font_value.render(f"已落子：{count} 手", True, COLOR_TEXT)
    screen.blit(stat_surface, (px, sec3_y + 22))

    # 分隔线
    sep3_y = sec3_y + 50
    pygame.draw.line(screen, COLOR_SEPARATOR,
                     (px, sep3_y), (content_right, sep3_y), 1)

    # ============ 4. 功能按钮区域 ============
    sec4_y = sep3_y + 14
    label_btn = font_label.render("功能操作", True, COLOR_ACCENT)
    screen.blit(label_btn, (px, sec4_y))

    # 三个按钮从面板底部向上排列，底部留 16px 间距
    btn_h = 34
    btn_gap = 8
    btn_w = content_w
    btn_x = px
    # 按钮组底部 y = 面板底部 - 16
    btn_bottom = panel_y + panel_h - 16
    btn_start_y = btn_bottom - (btn_h * 3 + btn_gap * 2)

    button_rects = [
        (pygame.Rect(btn_x, btn_start_y, btn_w, btn_h), "restart"),
        (pygame.Rect(btn_x, btn_start_y + btn_h + btn_gap, btn_w, btn_h), "undo"),
        (pygame.Rect(btn_x, btn_start_y + (btn_h + btn_gap) * 2, btn_w, btn_h), "quit"),
    ]

    btn_defs = [
        ("restart", "再来一局", BTN_RESTART, BTN_RESTART_HOVER),
        ("undo",    "悔    棋", BTN_UNDO, BTN_UNDO_HOVER),
        ("quit",    "退出游戏", BTN_QUIT, BTN_QUIT_HOVER),
    ]
    for i, (btn_id, text, base_c, hover_c) in enumerate(btn_defs):
        rect, _ = button_rects[i]
        is_hovered = (hovered_btn == btn_id)
        draw_button(screen, rect, text, base_c, hover_c, is_hovered)

    return button_rects, mode_btn_rect


def _draw_panel_stone(screen, cx, cy, radius, color):
    """在面板内绘制小号棋子指示器（简化版，不超出边界）"""
    # 复用全局颜色常量，避免重复定义
    if color == 'black':
        base = COLOR_BLACK_BASE
        hl = COLOR_BLACK_HL
        edge = COLOR_BLACK_EDGE
        mid = (50, 48, 45)
    else:
        base = COLOR_WHITE_BASE
        hl = COLOR_WHITE_HL
        edge = COLOR_WHITE_EDGE
        mid = (200, 195, 185)

    # 阴影
    shadow_surf = pygame.Surface((radius * 2 + 6, radius * 2 + 6), pygame.SRCALPHA)
    for i in range(radius + 1, 0, -1):
        alpha = max(0, 50 - i * 4)
        pygame.draw.circle(shadow_surf, (0, 0, 0, alpha),
                           (radius + 3, radius + 3), i)
    screen.blit(shadow_surf, (cx - radius - 3 + 2, cy - radius - 3 + 2))

    # 主体径向渐变
    stone_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for i in range(radius, 0, -1):
        t = i / radius
        if color == 'black':
            rr = int(mid[0] + (base[0] - mid[0]) * t * t)
            gg = int(mid[1] + (base[1] - mid[1]) * t * t)
            bb = int(mid[2] + (base[2] - mid[2]) * t * t)
        else:
            rr = int(hl[0] + (base[0] - hl[0]) * (1 - t))
            gg = int(hl[1] + (base[1] - hl[1]) * (1 - t))
            bb = int(hl[2] + (base[2] - hl[2]) * (1 - t))
        pygame.draw.circle(stone_surf, (rr, gg, bb, 255), (radius, radius), i)
    screen.blit(stone_surf, (cx - radius, cy - radius))

    # 边缘
    pygame.draw.circle(screen, edge, (cx, cy), radius, width=1)

    # 高光
    hl_r = max(1, radius // 3)
    hl_x = cx - radius // 3
    hl_y = cy - radius // 3
    pygame.draw.circle(screen, hl, (hl_x, hl_y), hl_r)


# ============================================================
# 胜利粒子系统
# ============================================================
class WinParticle:
    """胜利时的飘落粒子"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-0.5, 2.0)
        self.life = random.randint(30, 90)
        self.max_life = self.life
        self.size = random.randint(2, 6)
        self.shape = random.choice(['circle', 'star', 'rect'])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.02  # 轻微重力
        self.life -= 1

    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        if alpha <= 0:
            return
        r, g, b = self.color
        color = (r, g, b, alpha)

        if self.shape == 'circle':
            surf = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
            pygame.draw.circle(surf, color,
                               (self.size * 3 // 2, self.size * 3 // 2), self.size)
            screen.blit(surf, (int(self.x) - self.size * 3 // 2,
                               int(self.y) - self.size * 3 // 2))
        elif self.shape == 'star':
            points = []
            cx = int(self.x)
            cy = int(self.y)
            for i in range(5):
                angle = math.radians(i * 72 - 90)
                px = cx + int(self.size * math.cos(angle))
                py = cy + int(self.size * math.sin(angle))
                points.append((px, py))
                angle2 = math.radians(i * 72 + 36 - 90)
                px2 = cx + int(self.size * 0.4 * math.cos(angle2))
                py2 = cy + int(self.size * 0.4 * math.sin(angle2))
                points.append((px2, py2))
            if len(points) >= 3:
                pygame.draw.polygon(screen, color, points)
        else:
            surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            surf.fill(color)
            screen.blit(surf, (int(self.x), int(self.y)))


def spawn_particles(particles, winner):
    """在窗口内随机生成粒子"""
    for _ in range(3):
        x = random.randint(20, WINDOW_WIDTH - 20)
        y = random.randint(-20, 40)
        if winner == 'black':
            c = random.choice([
                (245, 215, 140), (235, 200, 120), (255, 230, 160),
                (220, 180, 100), (200, 160, 80),
            ])
        else:
            c = random.choice([
                (255, 255, 255), (240, 235, 220), (220, 210, 190),
                (200, 190, 170), (180, 170, 150),
            ])
        particles.append(WinParticle(x, y, c))


def update_particles(particles):
    for p in particles[:]:
        p.update()
        if p.life <= 0:
            particles.remove(p)


def draw_particles(screen, particles):
    for p in particles:
        p.draw(screen)


# ============================================================
# 胜利横幅 — 动画增强版
# ============================================================
def draw_winner_banner(screen, winner, frame_count):
    banner_w = 380
    banner_h = 64
    banner_x = (WINDOW_WIDTH - banner_w) // 2
    banner_y = 14

    # 脉冲缩放动画
    pulse = 1.0 + 0.03 * math.sin(frame_count * 0.06)
    pw = int(banner_w * pulse)
    ph = int(banner_h * pulse)
    px = (WINDOW_WIDTH - pw) // 2
    py = banner_y - (ph - banner_h) // 2

    if winner == 'black':
        bg_color = COLOR_WIN_BG_BLACK
        border_color = COLOR_WIN_BORDER_BLACK
        text = "黑 棋 胜 利"
        text_color = COLOR_WIN_TEXT_BLACK
    elif winner == 'draw':
        bg_color = (235, 230, 215)
        border_color = (160, 130, 90)
        text = "平    局"
        text_color = (120, 90, 50)
    else:
        bg_color = COLOR_WIN_BG_WHITE
        border_color = COLOR_WIN_BORDER_WHITE
        text = "白 棋 胜 利"
        text_color = COLOR_WIN_TEXT_WHITE

    # 外层发光
    glow_alpha = int(60 + 40 * math.sin(frame_count * 0.05))
    glow_surf = pygame.Surface((pw + 20, ph + 20), pygame.SRCALPHA)
    for i in range(10, 0, -1):
        a = glow_alpha // (i + 1)
        pygame.draw.rect(glow_surf, (*border_color, a),
                         (10 - i, 10 - i, pw + i * 2, ph + i * 2),
                         border_radius=18)
    screen.blit(glow_surf, (px - 10, py - 10))

    # 阴影
    shadow_rect = pygame.Rect(px + 4, py + 4, pw, ph)
    pygame.draw.rect(screen, (140, 130, 120), shadow_rect, border_radius=14)

    # 主体
    banner_rect = pygame.Rect(px, py, pw, ph)
    pygame.draw.rect(screen, bg_color, banner_rect, border_radius=14)
    pygame.draw.rect(screen, border_color, banner_rect, width=3, border_radius=14)

    # 内边框
    inner_rect = pygame.Rect(px + 6, py + 6, pw - 12, ph - 12)
    pygame.draw.rect(screen, border_color, inner_rect, width=1, border_radius=8)

    # 左右装饰线
    line_y = py + ph // 2
    l_start = px - 28
    l_end = px - 8
    pygame.draw.line(screen, border_color, (l_start, line_y), (l_end, line_y), 2)
    r_start = px + pw + 8
    r_end = px + pw + 28
    pygame.draw.line(screen, border_color, (r_start, line_y), (r_end, line_y), 2)
    pygame.draw.circle(screen, border_color, (l_start, line_y), 3)
    pygame.draw.circle(screen, border_color, (r_end, line_y), 3)

    # 文字（带轻微缩放）
    font_size = int(34 * pulse)
    font_winner = load_font(font_size, bold=True)
    text_surface = font_winner.render(text, True, text_color)
    text_rect = text_surface.get_rect(center=(px + pw // 2, py + ph // 2))
    screen.blit(text_surface, text_rect)


# ============================================================
# 先后手选择界面
# ============================================================
def draw_side_selection(screen, hovered_option, frame_count):
    """绘制先后手选择界面，返回三个选项的 Rect 列表"""
    screen.fill(COLOR_BG)

    # 标题
    font_title = load_font(40, bold=True)
    title_surf = font_title.render("选择执子", True, COLOR_TEXT)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 120))
    screen.blit(title_surf, title_rect)

    # 副标题
    font_sub = load_font(16)
    sub_surf = font_sub.render("请选择您要执哪一方的棋子", True, COLOR_TEXT_HINT)
    sub_rect = sub_surf.get_rect(center=(WINDOW_WIDTH // 2, 170))
    screen.blit(sub_surf, sub_rect)

    # 三个选项卡片
    options = [
        ("black", "● 执黑先行", "黑棋先手，先发制人"),
        ("white", "○ 执白后行", "白棋后手，后发制胜"),
        ("random", "? 随机分配", "随机决定先后手"),
    ]

    card_w = 200
    card_h = 200
    card_gap = 24
    total_w = card_w * 3 + card_gap * 2
    start_x = (WINDOW_WIDTH - total_w) // 2
    card_y = 230

    option_rects = []

    for i, (side, title, desc) in enumerate(options):
        cx = start_x + i * (card_w + card_gap)
        card_rect = pygame.Rect(cx, card_y, card_w, card_h)
        is_hovered = (hovered_option == side)

        # 卡片阴影
        shadow_rect = card_rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(screen, (185, 175, 160), shadow_rect, border_radius=16)

        # 卡片主体
        if is_hovered:
            bg_color = (255, 252, 240)
            border_color = COLOR_ACCENT
            border_width = 3
            # 缩放动画
            scale = 1.04
            dw = int(card_w * (scale - 1))
            dh = int(card_h * (scale - 1))
            card_rect = pygame.Rect(cx - dw // 2, card_y - dh // 2,
                                    card_w + dw, card_h + dh)
        else:
            bg_color = COLOR_PANEL_BG
            border_color = COLOR_PANEL_BORDER
            border_width = 2

        pygame.draw.rect(screen, bg_color, card_rect, border_radius=16)
        pygame.draw.rect(screen, border_color, card_rect,
                         width=border_width, border_radius=16)

        # 棋子图标
        stone_cx = card_rect.centerx
        stone_cy = card_rect.y + 55
        if side == 'black':
            draw_stone(screen, 0, 0, 'black', cx=stone_cx, cy=stone_cy)
        elif side == 'white':
            draw_stone(screen, 0, 0, 'white', cx=stone_cx, cy=stone_cy)
        else:
            # 随机：画两个半重叠的棋子
            draw_stone(screen, 0, 0, 'black',
                       cx=stone_cx - 14, cy=stone_cy + 4)
            draw_stone(screen, 0, 0, 'white',
                       cx=stone_cx + 14, cy=stone_cy - 4)

        # 标题文字
        font_card_title = load_font(20, bold=True)
        title_color = COLOR_ACCENT if is_hovered else COLOR_TEXT
        title_s = font_card_title.render(title, True, title_color)
        title_r = title_s.get_rect(center=(card_rect.centerx, card_rect.y + 120))
        screen.blit(title_s, title_r)

        # 描述文字
        font_desc = load_font(13)
        desc_s = font_desc.render(desc, True, COLOR_TEXT_HINT)
        desc_r = desc_s.get_rect(center=(card_rect.centerx, card_rect.y + 155))
        screen.blit(desc_s, desc_r)

        option_rects.append((card_rect, side))

    # 底部提示
    font_tip = load_font(13)
    tip_surf = font_tip.render("点击卡片选择 · 或按 R 键随机分配", True, COLOR_TEXT_HINT)
    tip_rect = tip_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40))
    screen.blit(tip_surf, tip_rect)

    return option_rects


# ============================================================
# 难度选择界面
# ============================================================
def draw_difficulty_selection(screen, hovered_option, frame_count):
    """绘制难度选择界面，返回三个选项的 Rect 列表"""
    screen.fill(COLOR_BG)

    # 标题
    font_title = load_font(40, bold=True)
    title_surf = font_title.render("选择难度", True, COLOR_TEXT)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 120))
    screen.blit(title_surf, title_rect)

    # 副标题
    font_sub = load_font(16)
    sub_surf = font_sub.render("选择 AI 的难度等级", True, COLOR_TEXT_HINT)
    sub_rect = sub_surf.get_rect(center=(WINDOW_WIDTH // 2, 170))
    screen.blit(sub_surf, sub_rect)

    # 三个难度选项
    options = [
        ("easy",   "简 单", "防守活三 + 随机落子，适合入门"),
        ("medium", "中 等", "优先防守，拦截效率更高"),
        ("hard",   "困 难", "多条件权重评估，攻守兼备"),
    ]

    card_w = 200
    card_h = 200
    card_gap = 24
    total_w = card_w * 3 + card_gap * 2
    start_x = (WINDOW_WIDTH - total_w) // 2
    card_y = 230

    option_rects = []
    # 难度对应的颜色和星数
    diff_colors = {
        'easy': (130, 190, 130),
        'medium': (210, 170, 60),
        'hard': (210, 80, 60),
    }
    diff_stars = {
        'easy': 1,
        'medium': 2,
        'hard': 3,
    }

    for i, (diff, title, desc) in enumerate(options):
        cx = start_x + i * (card_w + card_gap)
        card_rect = pygame.Rect(cx, card_y, card_w, card_h)
        is_hovered = (hovered_option == diff)

        # 卡片阴影
        shadow_rect = card_rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(screen, (185, 175, 160), shadow_rect, border_radius=16)

        # 卡片主体
        if is_hovered:
            bg_color = (255, 252, 240)
            border_color = diff_colors[diff]
            border_width = 3
            scale = 1.04
            dw = int(card_w * (scale - 1))
            dh = int(card_h * (scale - 1))
            card_rect = pygame.Rect(cx - dw // 2, card_y - dh // 2,
                                    card_w + dw, card_h + dh)
        else:
            bg_color = COLOR_PANEL_BG
            border_color = COLOR_PANEL_BORDER
            border_width = 2

        pygame.draw.rect(screen, bg_color, card_rect, border_radius=16)
        pygame.draw.rect(screen, border_color, card_rect,
                         width=border_width, border_radius=16)

        # 难度图标：星星
        star_count = diff_stars[diff]
        star_y = card_rect.y + 45
        star_gap = 24
        star_size = 14
        total_star_w = star_count * star_gap - (star_gap - star_size * 2)
        star_start_x = card_rect.centerx - total_star_w // 2
        star_color = diff_colors[diff] if is_hovered else COLOR_TEXT_HINT

        for s in range(star_count):
            sx = star_start_x + s * star_gap
            _draw_star(screen, sx, star_y, star_size, star_color)

        # 棋子图标（简化，画在星星下方）
        stone_cy = star_y + 45
        if diff == 'easy':
            # 简单：画单个白子
            draw_stone(screen, 0, 0, 'white', cx=card_rect.centerx, cy=stone_cy)
        elif diff == 'medium':
            # 中等：画黑白各一
            draw_stone(screen, 0, 0, 'black', cx=card_rect.centerx - 10, cy=stone_cy + 3)
            draw_stone(screen, 0, 0, 'white', cx=card_rect.centerx + 10, cy=stone_cy - 3)
        else:
            # 困难：画三个半重叠
            draw_stone(screen, 0, 0, 'black', cx=card_rect.centerx - 16, cy=stone_cy + 5)
            draw_stone(screen, 0, 0, 'white', cx=card_rect.centerx, cy=stone_cy - 3)
            draw_stone(screen, 0, 0, 'black', cx=card_rect.centerx + 16, cy=stone_cy + 5)

        # 标题文字
        font_card_title = load_font(20, bold=True)
        title_color = diff_colors[diff] if is_hovered else COLOR_TEXT
        title_s = font_card_title.render(title, True, title_color)
        title_r = title_s.get_rect(center=(card_rect.centerx, card_rect.y + 150))
        screen.blit(title_s, title_r)

        # 描述文字
        font_desc = load_font(12)
        desc_s = font_desc.render(desc, True, COLOR_TEXT_HINT)
        desc_r = desc_s.get_rect(center=(card_rect.centerx, card_rect.y + 178))
        screen.blit(desc_s, desc_r)

        option_rects.append((card_rect, diff))

    # 底部提示
    font_tip = load_font(13)
    tip_surf = font_tip.render("点击卡片选择难度 · 可在面板中切换", True, COLOR_TEXT_HINT)
    tip_rect = tip_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40))
    screen.blit(tip_surf, tip_rect)

    return option_rects


def _draw_star(screen, cx, cy, size, color):
    """绘制五角星"""
    points = []
    for i in range(5):
        # 外顶点
        angle = math.radians(i * 72 - 90)
        px = cx + size * math.cos(angle)
        py = cy + size * math.sin(angle)
        points.append((px, py))
        # 内顶点
        angle2 = math.radians(i * 72 + 36 - 90)
        px2 = cx + size * 0.4 * math.cos(angle2)
        py2 = cy + size * 0.4 * math.sin(angle2)
        points.append((px2, py2))
    pygame.draw.polygon(screen, color, points)
    # 描边
    darker = tuple(max(0, c - 40) for c in color)
    pygame.draw.polygon(screen, darker, points, width=1)


def draw_winning_highlight(screen, winning_cells, frame_count):
    """在获胜连子上绘制脉冲高亮光环"""
    if not winning_cells:
        return

    # 脉冲强度
    pulse = 0.6 + 0.4 * math.sin(frame_count * HIGHLIGHT_PULSE_SPEED)

    for col, row in winning_cells:
        cx = BOARD_ORIGIN_X + col * CELL_SIZE
        cy = BOARD_ORIGIN_Y + row * CELL_SIZE

        # 外层光晕
        glow_radius = int(HIGHLIGHT_GLOW_RADIUS * pulse)
        glow_alpha = int(100 * pulse)

        glow_surf = pygame.Surface((glow_radius * 3, glow_radius * 3), pygame.SRCALPHA)
        for i in range(glow_radius, 0, -1):
            t = i / glow_radius
            a = int(glow_alpha * t * t)
            pygame.draw.circle(glow_surf, (255, 220, 80, a),
                               (glow_radius * 3 // 2, glow_radius * 3 // 2), i)
        screen.blit(glow_surf,
                    (cx - glow_radius * 3 // 2, cy - glow_radius * 3 // 2))

        # 内圈高亮环
        ring_radius = CELL_SIZE // 2 + 2
        ring_alpha = int(220 * pulse)
        ring_color = (255, 215, 0, ring_alpha)

        ring_surf = pygame.Surface((ring_radius * 2 + 6, ring_radius * 2 + 6),
                                   pygame.SRCALPHA)
        pygame.draw.circle(ring_surf, ring_color,
                           (ring_radius + 3, ring_radius + 3),
                           ring_radius, width=3)
        # 内层更亮的环
        pygame.draw.circle(ring_surf, (255, 255, 200, ring_alpha // 2),
                           (ring_radius + 3, ring_radius + 3),
                           ring_radius - 2, width=1)
        screen.blit(ring_surf,
                    (cx - ring_radius - 3, cy - ring_radius - 3))


# ============================================================
# 主循环
# ============================================================
def main():
    screen = init_game()
    clock = pygame.time.Clock()

    # ---- 先后手选择状态 ----
    choosing_side = True   # 是否在先后手选择界面
    player_side = None     # 玩家选择的颜色：'black' / 'white' / 'random'

    # ---- 难度选择状态 ----
    choosing_difficulty = False  # 是否在难度选择界面
    ai_difficulty = 'medium'     # AI 难度：'easy' / 'medium' / 'hard'

    running = True
    game_mode = 'pve'
    current_player = 'black'
    winner = None
    winning_cells = []  # 获胜的连子坐标列表，用于高亮
    board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    move_history = []
    button_rects = []
    mode_btn_rect = None
    ai_timer = 0
    ai_target = None
    frame_count = 0
    particles = []  # 胜利粒子

    while running:
        frame_count += 1
        mouse_pos = pygame.mouse.get_pos()

        # 根据玩家选择确定 AI 颜色
        ai_color = 'white' if player_side == 'black' else 'black' if player_side == 'white' else None

        # ============================================================
        # 阶段一：先后手选择界面
        # ============================================================
        if choosing_side:
            side_rects = draw_side_selection(screen, None, frame_count)

            # 检测 hover
            hovered_side = None
            for rect, side in side_rects:
                if rect.collidepoint(mouse_pos):
                    hovered_side = side
                    break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        player_side = 'random'
                        choosing_side = False
                        choosing_difficulty = True  # 进入难度选择
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    for rect, side in side_rects:
                        if rect.collidepoint(mx, my):
                            player_side = side
                            choosing_side = False
                            choosing_difficulty = True  # 进入难度选择
                            break

            # 重新绘制带 hover 的界面
            if choosing_side:
                side_rects = draw_side_selection(screen, hovered_side, frame_count)

            pygame.display.flip()
            clock.tick(60)
            continue

        # ============================================================
        # 阶段1.5：难度选择界面
        # ============================================================
        if choosing_difficulty:
            diff_rects = draw_difficulty_selection(screen, None, frame_count)

            # 检测 hover
            hovered_diff = None
            for rect, diff in diff_rects:
                if rect.collidepoint(mouse_pos):
                    hovered_diff = diff
                    break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # 返回先后手选择
                        choosing_difficulty = False
                        choosing_side = True
                    elif event.key == pygame.K_m:
                        # 快速选择中等难度
                        ai_difficulty = 'medium'
                        choosing_difficulty = False
                        current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    elif event.key == pygame.K_1:
                        ai_difficulty = 'easy'
                        choosing_difficulty = False
                        current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    elif event.key == pygame.K_2:
                        ai_difficulty = 'medium'
                        choosing_difficulty = False
                        current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    elif event.key == pygame.K_3:
                        ai_difficulty = 'hard'
                        choosing_difficulty = False
                        current_player, ai_timer = _get_initial_state(game_mode, player_side)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    for rect, diff in diff_rects:
                        if rect.collidepoint(mx, my):
                            ai_difficulty = diff
                            choosing_difficulty = False
                            current_player, ai_timer = _get_initial_state(game_mode, player_side)
                            break

            # 重新绘制带 hover 的界面
            if choosing_difficulty:
                diff_rects = draw_difficulty_selection(screen, hovered_diff, frame_count)

            pygame.display.flip()
            clock.tick(60)
            continue

        # ============================================================
        # 阶段二：正常游戏循环
        # ============================================================
        hovered_btn = get_hovered_button(mouse_pos, button_rects)
        hovered_mode = mode_btn_rect is not None and mode_btn_rect.collidepoint(mouse_pos)

        # ---- 事件处理 ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    _reset_game(board, move_history)
                    current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    winner = None
                    winning_cells.clear()
                    ai_target = None
                    particles.clear()
                elif event.key == pygame.K_1 and game_mode == 'pve':
                    ai_difficulty = 'easy'
                elif event.key == pygame.K_2 and game_mode == 'pve':
                    ai_difficulty = 'medium'
                elif event.key == pygame.K_3 and game_mode == 'pve':
                    ai_difficulty = 'hard'

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # 模式切换
                if mode_btn_rect is not None and mode_btn_rect.collidepoint(mx, my):
                    game_mode = 'pve' if game_mode == 'pvp' else 'pvp'
                    _reset_game(board, move_history)
                    current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    winner = None
                    winning_cells.clear()
                    ai_target = None
                    particles.clear()
                    continue

                # 功能按钮
                clicked_btn = get_hovered_button((mx, my), button_rects)

                if clicked_btn == "restart":
                    _reset_game(board, move_history)
                    current_player, ai_timer = _get_initial_state(game_mode, player_side)
                    winner = None
                    winning_cells.clear()
                    ai_target = None
                    particles.clear()
                    continue

                elif clicked_btn == "undo":
                    if winner is not None:
                        continue
                    if game_mode == 'pve':
                        if len(move_history) >= 2:
                            for _ in range(2):
                                if move_history:
                                    c, r = move_history.pop()
                                    board[r][c] = None
                    else:
                        if move_history:
                            c, r = move_history.pop()
                            board[r][c] = None
                            current_player = 'white' if current_player == 'black' else 'black'
                    continue

                elif clicked_btn == "quit":
                    running = False
                    continue

                # 玩家落子
                if winner is not None:
                    continue
                # 人机模式下，轮到 AI 时阻止玩家点击
                if (game_mode == 'pve' and ai_color is not None
                        and current_player == ai_color and ai_target is None):
                    continue

                result = screen_to_board(mx, my)
                if result:
                    col, row = result
                    if board[row][col] is None:
                        board[row][col] = current_player
                        move_history.append((col, row))
                        new_winner = check_winner(board, col, row)
                        if new_winner:
                            winner = new_winner[0]
                            winning_cells = new_winner[1]
                            # 生成胜利粒子
                            for _ in range(PARTICLE_COUNT):
                                spawn_particles(particles, winner)
                        elif is_board_full(board):
                            winner = 'draw'  # 平局
                        else:
                            current_player = 'white' if current_player == 'black' else 'black'
                            if game_mode == 'pve' and ai_color is not None and current_player == ai_color:
                                ai_timer = AI_DELAY_FRAMES
                                ai_target = None

        # ---- AI 延迟落子 ----
        if (game_mode == 'pve' and ai_color is not None
                and current_player == ai_color and winner is None and ai_timer > 0):
            ai_timer -= 1
            if ai_timer == 0:
                ai_target = ai_move(board, ai_color, ai_difficulty)
                if ai_target:
                    c, r = ai_target
                    board[r][c] = ai_color
                    move_history.append((c, r))
                    new_winner = check_winner(board, c, r)
                    if new_winner:
                        winner = new_winner[0]
                        winning_cells = new_winner[1]
                        for _ in range(PARTICLE_COUNT):
                            spawn_particles(particles, winner)
                    elif is_board_full(board):
                        winner = 'draw'  # 平局
                    else:
                        current_player = 'black' if ai_color == 'white' else 'white'
                    ai_target = None
                elif is_board_full(board):
                    winner = 'draw'  # AI 无棋可走且棋盘满 = 平局

        # ---- 胜利粒子更新 ----
        if winner is not None:
            if frame_count % 3 == 0:
                spawn_particles(particles, winner)
            update_particles(particles)

        # ---- 画面绘制 ----
        draw_board(screen)

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if board[row][col] is not None:
                    draw_stone(screen, col, row, board[row][col])

        # 胜利连子高亮（在棋子之上绘制脉冲光环）
        if winner is not None and winner != 'draw' and winning_cells:
            draw_winning_highlight(screen, winning_cells, frame_count)

        button_rects, mode_btn_rect = draw_panel(
            screen, current_player, board, game_mode, winner,
            hovered_btn, hovered_mode, frame_count, player_side, ai_color, ai_difficulty
        )

        # 粒子在横幅之前绘制（背景层）
        draw_particles(screen, particles)

        if winner is not None:
            draw_winner_banner(screen, winner, frame_count)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


def _reset_game(board, move_history):
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            board[r][c] = None
    move_history.clear()


def _get_initial_state(game_mode, player_side):
    """根据游戏模式和玩家选择，返回初始 (current_player, ai_timer)。
    黑棋总是先手。如果玩家执白（人机模式），AI 先走黑棋。
    随机模式下，随机决定先后手。"""
    if game_mode == 'pvp':
        return 'black', 0

    # 人机模式
    if player_side == 'white':
        # 玩家执白，AI（黑棋）先走
        return 'black', AI_DELAY_FRAMES
    elif player_side == 'random':
        # 随机决定先后手
        first = random.choice(['black', 'white'])
        if first == 'white':
            # AI（黑棋）先走
            return 'black', AI_DELAY_FRAMES
        else:
            return 'black', 0
    else:
        # 玩家执黑，玩家先走
        return 'black', 0


if __name__ == "__main__":
    main()
