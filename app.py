import streamlit as st
import random
import time
import heapq
from collections import deque
from PIL import Image, ImageDraw


# =========================================================
# 页面设置
# =========================================================
st.set_page_config(
    page_title="迷宫生成与自动寻路可视化器",
    page_icon="🧩",
    layout="wide"
)


# =========================================================
# 页面美化 CSS
# =========================================================
st.markdown(
    """
    <style>
    :root {
        --ink: #182033;
        --muted: #687386;
        --line: #d7dde8;
        --panel: #ffffff;
        --paper: #f5f7fb;
        --teal: #0f766e;
        --blue: #2454a6;
        --amber: #b7791f;
        --red: #b42318;
        --green: #15803d;
    }

    .stApp {
        background:
            linear-gradient(180deg, rgba(255,255,255,0.94), rgba(245,247,251,0.98)),
            repeating-linear-gradient(90deg, rgba(24,32,51,0.04) 0 1px, transparent 1px 34px),
            repeating-linear-gradient(0deg, rgba(24,32,51,0.03) 0 1px, transparent 1px 34px);
        color: var(--ink);
    }

    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.4rem;
        max-width: 1220px;
    }

    h1 {
        color: var(--ink);
        font-weight: 850;
        letter-spacing: 0;
        margin-bottom: 0.45rem;
    }

    h2, h3 {
        color: var(--ink);
        letter-spacing: 0;
    }

    div[data-testid="stSidebar"] {
        background: #eef2f7;
        border-right: 1px solid var(--line);
    }

    div[data-testid="stSidebar"] h2,
    div[data-testid="stSidebar"] h3 {
        color: var(--ink);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid var(--line);
    }

    .stTabs [data-baseweb="tab"] {
        height: 42px;
        background-color: transparent;
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
        border: 1px solid transparent;
        color: var(--muted);
        font-weight: 650;
    }

    .stTabs [aria-selected="true"] {
        background-color: var(--panel);
        border: 1px solid var(--line);
        border-bottom-color: var(--panel);
        color: var(--blue);
    }

    div[data-testid="stMetric"] {
        background-color: var(--panel);
        padding: 13px 14px;
        border-radius: 8px;
        border: 1px solid var(--line);
        box-shadow: 0 1px 0 rgba(24,32,51,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: var(--muted);
    }

    div[data-testid="stMetricValue"] {
        color: var(--ink);
        font-weight: 780;
    }

    .stButton > button {
        border-radius: 8px;
        border: 1px solid #cbd5e1;
        background: #ffffff;
        color: var(--ink);
        font-weight: 700;
        min-height: 40px;
        box-shadow: 0 1px 0 rgba(24,32,51,0.05);
    }

    .stButton > button:hover {
        border-color: var(--blue);
        color: var(--blue);
        background: #f8fafc;
    }

    .stButton > button:focus:not(:active) {
        border-color: var(--teal);
        box-shadow: 0 0 0 2px rgba(15,118,110,0.18);
    }

    .stAlert {
        border-radius: 8px;
        border: 1px solid var(--line);
    }

    .stProgress > div > div > div > div {
        background-color: var(--teal);
    }

    .hero-panel {
        background: var(--panel);
        border: 1px solid var(--line);
        border-left: 6px solid var(--teal);
        border-radius: 8px;
        padding: 18px 20px;
        margin: 0.5rem 0 1.1rem;
        box-shadow: 0 10px 28px rgba(24,32,51,0.07);
    }

    .hero-kicker {
        color: var(--teal);
        font-size: 12px;
        font-weight: 850;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 6px;
    }

    .hero-title {
        color: var(--ink);
        font-size: 24px;
        line-height: 1.25;
        font-weight: 850;
        margin-bottom: 8px;
    }

    .hero-copy {
        color: #364154;
        font-size: 15px;
        line-height: 1.65;
        margin: 0;
    }

    .hero-stats {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
        margin-top: 14px;
    }

    .hero-stat {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 9px 10px;
        background: #f8fafc;
    }

    .hero-stat strong {
        display: block;
        color: var(--ink);
        font-size: 14px;
    }

    .hero-stat span {
        color: var(--muted);
        font-size: 12px;
    }

    .section-chip {
        display: inline-block;
        margin: 4px 0 10px;
        padding: 4px 9px;
        border-radius: 999px;
        background: #e8f3f1;
        color: var(--teal);
        border: 1px solid #b7ded8;
        font-size: 12px;
        font-weight: 800;
    }

    .panel-note {
        color: var(--muted);
        font-size: 13px;
        margin-top: -6px;
        margin-bottom: 10px;
    }

    .control-hint {
        border: 1px dashed #b7c2d1;
        border-radius: 8px;
        padding: 10px 12px;
        color: #475569;
        background: #f8fafc;
        font-size: 13px;
        line-height: 1.55;
    }


    /* 缩小指标卡片字体，避免长文字被挤出或截断 */
    div[data-testid="stMetric"] {
        min-height: 108px;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 0.92rem !important;
        line-height: 1.25 !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: clamp(1.05rem, 2.2vw, 1.75rem) !important;
        line-height: 1.12 !important;
        white-space: normal !important;
        word-break: keep-all !important;
        overflow-wrap: anywhere !important;
    }

    .alg-heading {
        font-size: 34px;
        line-height: 1.25;
        font-weight: 850;
        color: var(--ink);
        margin: 10px 0 14px;
    }

    .summary-card {
        background: #ffffff;
        border: 1px solid var(--line);
        border-left: 5px solid var(--teal);
        border-radius: 8px;
        padding: 12px 14px;
        margin: 8px 0;
        color: #364154;
        line-height: 1.6;
    }

    .summary-card strong {
        color: var(--ink);
    }

    @media (max-width: 760px) {
        .hero-stats {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .hero-title {
            font-size: 20px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 1. 生成完美迷宫
# =========================================================
def generate_perfect_maze(cell_count, seed):
    """
    使用 DFS 回溯法生成完美迷宫。
    完美迷宫的特点是：
    任意两个可通行格子之间只有唯一一条路径。
    因此从起点到终点也只有一条正确路线。

    maze_grid 中：
    1 表示墙
    0 表示路
    """
    rng = random.Random(seed)

    grid_size = cell_count * 2 + 1
    maze_grid = [[1 for _ in range(grid_size)] for _ in range(grid_size)]

    visited = [[False for _ in range(cell_count)] for _ in range(cell_count)]

    def cell_to_grid(r, c):
        return 2 * r + 1, 2 * c + 1

    # 所有单元格中心先设为道路
    for r in range(cell_count):
        for c in range(cell_count):
            gr, gc = cell_to_grid(r, c)
            maze_grid[gr][gc] = 0

    start_cell = (0, 0)

    stack = [start_cell]
    visited[0][0] = True

    while stack:
        r, c = stack[-1]
        neighbors = []

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr = r + dr
            nc = c + dc

            if 0 <= nr < cell_count and 0 <= nc < cell_count:
                if not visited[nr][nc]:
                    neighbors.append((nr, nc, dr, dc))

        if neighbors:
            nr, nc, dr, dc = rng.choice(neighbors)

            # 打通当前格子和下一个格子之间的墙
            gr, gc = cell_to_grid(r, c)
            ngr, ngc = cell_to_grid(nr, nc)

            wall_r = (gr + ngr) // 2
            wall_c = (gc + ngc) // 2

            maze_grid[wall_r][wall_c] = 0

            visited[nr][nc] = True
            stack.append((nr, nc))
        else:
            stack.pop()

    # 选择距离起点最远的边界格作为终点，让挑战路径更长。
    end_cell = find_farthest_boundary_cell(maze_grid, start_cell)
    open_entrance_and_exit(maze_grid, start_cell, end_cell)

    return maze_grid, start_cell, end_cell


# =========================================================
# 2. 迷宫坐标转换与邻居判断
# =========================================================
def cell_to_grid_pos(cell):
    """
    将逻辑单元格坐标转换为图片迷宫中的网格坐标。
    """
    r, c = cell
    return 2 * r + 1, 2 * c + 1


def get_neighbors(cell, maze_grid):
    """
    获取当前单元格可以走到的相邻单元格。
    判断标准：两个单元格之间的墙是否被打通。
    """
    r, c = cell
    cell_count = (len(maze_grid) - 1) // 2

    neighbors = []

    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr = r + dr
        nc = c + dc

        if 0 <= nr < cell_count and 0 <= nc < cell_count:
            gr, gc = cell_to_grid_pos((r, c))
            ngr, ngc = cell_to_grid_pos((nr, nc))

            wall_r = (gr + ngr) // 2
            wall_c = (gc + ngc) // 2

            if maze_grid[wall_r][wall_c] == 0:
                neighbors.append((nr, nc))

    return neighbors


def find_farthest_boundary_cell(maze_grid, start):
    """
    用 BFS 找到距离起点最远的边界格子。
    这样终点不会固定在右下角，而是尽量放在更难到达的位置。
    """
    cell_count = (len(maze_grid) - 1) // 2
    queue = deque([start])
    distance = {start: 0}

    farthest = start

    while queue:
        cur = queue.popleft()
        r, c = cur

        is_boundary = (
            r == 0 or
            c == 0 or
            r == cell_count - 1 or
            c == cell_count - 1
        )

        if is_boundary and distance[cur] > distance[farthest]:
            farthest = cur

        for nb in get_neighbors(cur, maze_grid):
            if nb not in distance:
                distance[nb] = distance[cur] + 1
                queue.append(nb)

    return farthest


def open_entrance_and_exit(maze_grid, start, end):
    """
    根据起点和终点所在的边界位置打开入口和出口。
    """
    grid_size = len(maze_grid)
    cell_count = (grid_size - 1) // 2

    # 起点固定在左上角附近，打开左侧入口。
    sgr, sgc = cell_to_grid_pos(start)
    maze_grid[sgr][0] = 0

    # 终点在边界上时，从对应方向打开出口。
    er, ec = end
    egr, egc = cell_to_grid_pos(end)

    if ec == cell_count - 1:
        maze_grid[egr][grid_size - 1] = 0
    elif er == cell_count - 1:
        maze_grid[grid_size - 1][egc] = 0
    elif ec == 0:
        maze_grid[egr][0] = 0
    elif er == 0:
        maze_grid[0][egc] = 0


def generate_prim_maze(cell_count, seed):
    """
    使用随机 Prim 算法生成完美迷宫。
    相比 DFS 回溯法，Prim 算法生成的迷宫通常分支更多、岔路更密集。
    """
    rng = random.Random(seed)

    grid_size = cell_count * 2 + 1
    maze_grid = [[1 for _ in range(grid_size)] for _ in range(grid_size)]
    visited = [[False for _ in range(cell_count)] for _ in range(cell_count)]

    def local_cell_to_grid(r, c):
        return 2 * r + 1, 2 * c + 1

    def add_frontiers(r, c, frontiers):
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr = r + dr
            nc = c + dc

            if 0 <= nr < cell_count and 0 <= nc < cell_count:
                if not visited[nr][nc]:
                    frontiers.append((r, c, nr, nc))

    start_cell = (0, 0)
    sr, sc = start_cell
    visited[sr][sc] = True

    gr, gc = local_cell_to_grid(sr, sc)
    maze_grid[gr][gc] = 0

    frontiers = []
    add_frontiers(sr, sc, frontiers)

    while frontiers:
        index = rng.randrange(len(frontiers))
        r, c, nr, nc = frontiers.pop(index)

        if visited[nr][nc]:
            continue

        visited[nr][nc] = True

        gr, gc = local_cell_to_grid(r, c)
        ngr, ngc = local_cell_to_grid(nr, nc)

        # 打通新格子和连接墙。
        maze_grid[ngr][ngc] = 0
        wall_r = (gr + ngr) // 2
        wall_c = (gc + ngc) // 2
        maze_grid[wall_r][wall_c] = 0

        add_frontiers(nr, nc, frontiers)

    end_cell = find_farthest_boundary_cell(maze_grid, start_cell)
    open_entrance_and_exit(maze_grid, start_cell, end_cell)

    return maze_grid, start_cell, end_cell


def reconstruct_path(parent, end):
    """
    根据 parent 字典还原路径。
    """
    if end not in parent:
        return []

    path = []
    cur = end

    while cur is not None:
        path.append(cur)
        cur = parent[cur]

    path.reverse()
    return path


# =========================================================
# 3. BFS / DFS / A* 搜索算法
# =========================================================
def bfs(maze_grid, start, end):
    """
    BFS：广度优先搜索。
    优点：一定能找到最短路径。
    """
    queue = deque([start])
    parent = {start: None}
    visited_order = []

    while queue:
        cur = queue.popleft()
        visited_order.append(cur)

        if cur == end:
            break

        for nb in get_neighbors(cur, maze_grid):
            if nb not in parent:
                parent[nb] = cur
                queue.append(nb)

    path = reconstruct_path(parent, end)
    return path, visited_order


def dfs(maze_grid, start, end):
    """
    DFS：深度优先搜索。
    优点：实现简单。
    缺点：不保证最短路径。
    """
    stack = [start]
    parent = {start: None}
    visited = {start}
    visited_order = []

    while stack:
        cur = stack.pop()
        visited_order.append(cur)

        if cur == end:
            break

        for nb in get_neighbors(cur, maze_grid):
            if nb not in visited:
                visited.add(nb)
                parent[nb] = cur
                stack.append(nb)

    path = reconstruct_path(parent, end)
    return path, visited_order


def manhattan(a, b):
    """
    曼哈顿距离，用于 A* 算法的启发函数。
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(maze_grid, start, end):
    """
    A* 搜索。
    会优先搜索更接近终点的格子。
    """
    heap = []
    heapq.heappush(heap, (manhattan(start, end), 0, start))

    parent = {start: None}
    g_score = {start: 0}
    closed = set()
    visited_order = []

    while heap:
        _, cost, cur = heapq.heappop(heap)

        if cur in closed:
            continue

        closed.add(cur)
        visited_order.append(cur)

        if cur == end:
            break

        for nb in get_neighbors(cur, maze_grid):
            new_cost = cost + 1

            if new_cost < g_score.get(nb, float("inf")):
                g_score[nb] = new_cost
                parent[nb] = cur
                f_score = new_cost + manhattan(nb, end)
                heapq.heappush(heap, (f_score, new_cost, nb))

    path = reconstruct_path(parent, end)
    return path, visited_order


def solve_maze(algorithm, maze_grid, start, end):
    """
    调用指定搜索算法，并记录运行时间。
    """
    t0 = time.perf_counter()

    if algorithm == "BFS":
        path, visited = bfs(maze_grid, start, end)
    elif algorithm == "DFS":
        path, visited = dfs(maze_grid, start, end)
    else:
        path, visited = astar(maze_grid, start, end)

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return path, visited, elapsed_ms


def get_algorithm_profile(algorithm):
    """
    返回不同搜索算法的理论特征，用于算法对比和算法介绍。
    """
    profiles = {
        "BFS": {
            "中文名称": "广度优先搜索",
            "核心思想": "从起点开始一层一层向外扩展，先访问距离起点近的节点。",
            "主要数据结构": "队列 Queue",
            "是否保证最短路径": "是",
            "优点": "能保证找到无权图中的最短路径，逻辑清晰，适合层级搜索。",
            "局限": "可能访问较多节点，空间开销较大。",
            "适合场景": "无权图最短路径、层级搜索、扩散模型。",
            "一句话理解": "像水波一样从起点向外扩散。"
        },
        "DFS": {
            "中文名称": "深度优先搜索",
            "核心思想": "沿着一条路径尽量往深处走，走不通再回退尝试其他路径。",
            "主要数据结构": "栈 Stack",
            "是否保证最短路径": "否",
            "优点": "实现简单，适合路径存在性判断和回溯类问题。",
            "局限": "可能先走进很深的岔路，不保证找到最短路径。",
            "适合场景": "连通性判断、回溯搜索、拓扑遍历、路径存在性判断。",
            "一句话理解": "像探险一样先沿着一条路走到底。"
        },
        "A*": {
            "中文名称": "A* 启发式搜索",
            "核心思想": "综合已经走过的距离和到终点的估计距离，优先探索更有希望的方向。",
            "主要数据结构": "优先队列 Heap",
            "是否保证最短路径": "是",
            "优点": "搜索更有方向性，通常比 BFS 更少无效探索。",
            "局限": "依赖启发函数设计，如果估计函数不好，优势会下降。",
            "适合场景": "地图导航、游戏寻路、路径规划。",
            "一句话理解": "既看已经走了多远，也看离终点还可能有多远。"
        }
    }

    return profiles[algorithm]


def build_algorithm_result_row(algorithm, path, visited, elapsed, maze_grid):
    """
    构造算法对比表中的一行结果。
    """
    cell_count = (len(maze_grid) - 1) // 2
    total_cells = cell_count * cell_count

    path_nodes = len(path) if path else 0
    path_length = len(path) - 1 if path else 0
    visited_count = len(visited)

    non_path_nodes = max(0, visited_count - path_nodes)
    explored_ratio = visited_count / total_cells if total_cells else 0
    efficiency = path_nodes / visited_count if visited_count else 0

    profile = get_algorithm_profile(algorithm)

    return {
        "算法": algorithm,
        "中文名称": profile["中文名称"],
        "是否找到路径": "是" if path else "否",
        "路径长度/步": path_length if path else "未找到",
        "路径节点数": path_nodes if path else "未找到",
        "访问节点数": visited_count,
        "非路径探索节点": non_path_nodes,
        "探索比例": f"{explored_ratio:.1%}",
        "搜索效率": f"{efficiency:.1%}",
        "是否保证最短路径": profile["是否保证最短路径"],
        "主要数据结构": profile["主要数据结构"],
        "运行时间/ms": round(elapsed, 4)
    }


# =========================================================
# 4. 迷宫绘制
# =========================================================
def get_pixel_size(cell_count):
    """
    根据迷宫规模决定每个小格子的像素大小。
    """
    if cell_count <= 10:
        return 22
    if cell_count <= 15:
        return 18
    if cell_count <= 22:
        return 14
    return 11


def get_maze_colors():
    """
    迷宫绘制使用的统一配色。
    """
    return {
        "wall": (31, 41, 55),          # 深灰蓝墙体
        "road": (250, 250, 250),       # 浅白道路
        "visited": (219, 234, 254),    # 浅蓝访问节点
        "path": (253, 224, 71),        # 黄色最终路径
        "start": (34, 197, 94),        # 绿色起点
        "end": (239, 68, 68),          # 红色终点
        "player": (37, 99, 235)        # 蓝色玩家
    }


def build_base_maze_image(maze_grid, start, end):
    """
    绘制不随玩家移动变化的静态迷宫底图。
    这部分只在生成新迷宫时重建，避免每移动一步都重画整张地图。
    """
    grid_size = len(maze_grid)
    cell_count = (grid_size - 1) // 2
    pixel = get_pixel_size(cell_count)
    colors = get_maze_colors()

    img_size = grid_size * pixel
    img = Image.new("RGB", (img_size, img_size), "white")
    draw = ImageDraw.Draw(img)

    # 基础迷宫：墙和路
    for r in range(grid_size):
        for c in range(grid_size):
            x1 = c * pixel
            y1 = r * pixel
            x2 = x1 + pixel
            y2 = y1 + pixel

            if maze_grid[r][c] == 1:
                color = colors["wall"]
            else:
                color = colors["road"]

            draw.rectangle([x1, y1, x2, y2], fill=color)

    # 起点和终点
    sgr, sgc = cell_to_grid_pos(start)
    egr, egc = cell_to_grid_pos(end)

    draw.rectangle(
        [sgc * pixel, sgr * pixel, (sgc + 1) * pixel, (sgr + 1) * pixel],
        fill=colors["start"]
    )

    draw.rectangle(
        [egc * pixel, egr * pixel, (egc + 1) * pixel, (egr + 1) * pixel],
        fill=colors["end"]
    )

    return img, pixel


def draw_player_on_image(base_img, player, pixel):
    """
    在静态底图副本上绘制玩家当前位置。
    """
    img = base_img.copy()
    draw = ImageDraw.Draw(img)
    colors = get_maze_colors()

    pgr, pgc = cell_to_grid_pos(player)

    margin = max(2, pixel // 5)
    x1 = pgc * pixel + margin
    y1 = pgr * pixel + margin
    x2 = (pgc + 1) * pixel - margin
    y2 = (pgr + 1) * pixel - margin

    draw.ellipse([x1, y1, x2, y2], fill=colors["player"])
    return img


def render_manual_maze(maze_grid, start, end, player):
    """
    渲染手动挑战迷宫。
    静态底图来自 session_state，移动时只叠加玩家圆点。
    """
    if "base_maze_image" not in st.session_state or "base_maze_pixel" not in st.session_state:
        base_img, pixel = build_base_maze_image(maze_grid, start, end)
        st.session_state.base_maze_image = base_img
        st.session_state.base_maze_pixel = pixel

    img = draw_player_on_image(
        st.session_state.base_maze_image,
        player,
        st.session_state.base_maze_pixel
    )

    st.image(img)

    st.caption(
        "颜色说明：深色=墙，浅色=道路，绿色=起点，红色=终点，蓝色=玩家。"
    )


def draw_maze(maze_grid, start, end, player=None, path=None, visited=None):
    """
    用 PIL 画迷宫图片。
    深色是墙，浅色是路。
    """
    if path is None:
        path = []
    if visited is None:
        visited = []

    grid_size = len(maze_grid)
    cell_count = (grid_size - 1) // 2

    base_img, pixel = build_base_maze_image(maze_grid, start, end)
    img = base_img.copy()
    draw = ImageDraw.Draw(img)
    colors = get_maze_colors()

    # 访问过的节点
    for cell in visited:
        gr, gc = cell_to_grid_pos(cell)

        x1 = gc * pixel
        y1 = gr * pixel
        x2 = x1 + pixel
        y2 = y1 + pixel

        draw.rectangle([x1, y1, x2, y2], fill=colors["visited"])

    # 最终路径，包括两个格子之间的通道
    if path:
        for i, cell in enumerate(path):
            gr, gc = cell_to_grid_pos(cell)

            x1 = gc * pixel
            y1 = gr * pixel
            x2 = x1 + pixel
            y2 = y1 + pixel

            draw.rectangle([x1, y1, x2, y2], fill=colors["path"])

            if i > 0:
                prev = path[i - 1]
                pgr, pgc = cell_to_grid_pos(prev)

                mid_r = (gr + pgr) // 2
                mid_c = (gc + pgc) // 2

                mx1 = mid_c * pixel
                my1 = mid_r * pixel
                mx2 = mx1 + pixel
                my2 = my1 + pixel

                draw.rectangle([mx1, my1, mx2, my2], fill=colors["path"])

    # 玩家位置
    if player is not None:
        img = draw_player_on_image(img, player, pixel)

    st.image(img)

    st.caption(
        "颜色说明：深色=墙，浅色=道路，绿色=起点，红色=终点，蓝色=玩家，浅蓝=算法访问过的格子，黄色=最终路径。"
    )


# =========================================================
# 5. 游戏初始化与重置
# =========================================================
def reset_game(cell_count, seed, maze_mode="复杂"):
    if maze_mode == "复杂":
        maze_grid, start, end = generate_prim_maze(cell_count, seed)
    else:
        maze_grid, start, end = generate_perfect_maze(cell_count, seed)

    base_img, pixel = build_base_maze_image(maze_grid, start, end)

    st.session_state.maze_grid = maze_grid
    st.session_state.start = start
    st.session_state.end = end
    st.session_state.base_maze_image = base_img
    st.session_state.base_maze_pixel = pixel
    st.session_state.maze_mode = maze_mode

    st.session_state.player = start
    st.session_state.move_count = 0
    st.session_state.game_started = False
    st.session_state.game_won = False
    st.session_state.just_won = False

    st.session_state.message = (
        f"迷宫已生成（{maze_mode}模式）。点击“开始挑战”后即可移动。"
        " 到达终点后，系统会根据你的步数与最短路径进行对比，并给出本局评级。"
    )

    st.session_state.last_algorithm = None
    st.session_state.last_path = []
    st.session_state.last_visited = []
    st.session_state.last_elapsed = 0

    st.session_state.compare_result = []

    st.session_state.shortest_steps = None
    st.session_state.extra_steps = None
    st.session_state.player_efficiency = None
    st.session_state.player_grade = None
    st.session_state.player_grade_comment = None


def restart_current_maze():
    st.session_state.player = st.session_state.start
    st.session_state.move_count = 0
    st.session_state.game_started = False
    st.session_state.game_won = False
    st.session_state.just_won = False
    st.session_state.message = "本局已重新开始。点击“开始挑战”后即可移动。"
    st.session_state.shortest_steps = None
    st.session_state.extra_steps = None
    st.session_state.player_efficiency = None
    st.session_state.player_grade = None
    st.session_state.player_grade_comment = None


def start_challenge():
    st.session_state.game_started = True
    st.session_state.message = "挑战开始！请控制蓝色圆点走到红色终点。"


# =========================================================
# 6. 玩家移动
# =========================================================
def get_player_rating(efficiency):
    """
    根据玩家实际步数与最短路径的接近程度给出挑战评级。
    efficiency = 最短路径步数 / 玩家实际步数。
    """
    if efficiency >= 0.90:
        return "S 级", "几乎接近最短路径，路线选择非常优秀。"
    if efficiency >= 0.75:
        return "A 级", "路线已经比较接近最短路径，表现很好。"
    if efficiency >= 0.60:
        return "B 级", "成功找到出口，但仍有一些绕路空间。"
    return "C 级", "已经完成挑战，可以尝试重新挑战并减少绕路。"


def move_player(dr, dc):
    if not st.session_state.game_started:
        st.session_state.message = "请先点击“开始挑战”。"
        return

    if st.session_state.game_won:
        st.session_state.message = "你已经到达终点，可以重新开始或生成新迷宫。"
        return

    r, c = st.session_state.player
    nr = r + dr
    nc = c + dc

    next_cell = (nr, nc)

    neighbors = get_neighbors(st.session_state.player, st.session_state.maze_grid)

    if next_cell not in neighbors:
        st.session_state.message = "前方是墙，不能通过。"
        return

    st.session_state.player = next_cell
    st.session_state.move_count += 1

    if st.session_state.player == st.session_state.end:
        st.session_state.game_won = True
        st.session_state.just_won = True

        shortest_path, _ = bfs(
            st.session_state.maze_grid,
            st.session_state.start,
            st.session_state.end
        )

        if shortest_path:
            shortest_steps = len(shortest_path) - 1
            extra_steps = max(0, st.session_state.move_count - shortest_steps)
            player_efficiency = shortest_steps / st.session_state.move_count if st.session_state.move_count else 1

            player_grade, player_grade_comment = get_player_rating(player_efficiency)

            st.session_state.shortest_steps = shortest_steps
            st.session_state.extra_steps = extra_steps
            st.session_state.player_efficiency = player_efficiency
            st.session_state.player_grade = player_grade
            st.session_state.player_grade_comment = player_grade_comment

            st.session_state.message = (
                f"挑战成功！你一共走了 {st.session_state.move_count} 步。"
                f" 这张迷宫的最短路径是 {shortest_steps} 步。"
            )
        else:
            st.session_state.shortest_steps = None
            st.session_state.extra_steps = None
            st.session_state.player_efficiency = None
            st.session_state.player_grade = None
            st.session_state.player_grade_comment = None
            st.session_state.message = f"挑战成功！你一共走了 {st.session_state.move_count} 步。"
    else:
        st.session_state.message = "移动成功，继续寻找出口。"


def render_keyboard_controls():
    """
    为手动挑战模式添加键盘控制。
    使用方向键或 WASD 时，浏览器会触发对应的 Streamlit 方向按钮。
    加入防抖处理，让键盘操作更稳定。
    """
    st.html(
        """
        <div style="display: none;"></div>
        <script>
        (() => {
            const parentWindow = window;
            const parentDocument = document;

            if (parentWindow.__mazeKeyboardControlsBound) {
                return;
            }

            parentWindow.__mazeKeyboardControlsBound = true;
            parentWindow.__mazeLastMoveTime = 0;

            const MOVE_COOLDOWN_MS = 100;

            const keyToButtonText = {
                ArrowUp: "上",
                ArrowDown: "下",
                ArrowLeft: "左",
                ArrowRight: "右",
                w: "上",
                W: "上",
                s: "下",
                S: "下",
                a: "左",
                A: "左",
                d: "右",
                D: "右",
            };

            const isTypingTarget = (element) => {
                if (!element) {
                    return false;
                }

                const tagName = element.tagName ? element.tagName.toLowerCase() : "";

                return (
                    tagName === "input" ||
                    tagName === "textarea" ||
                    tagName === "select" ||
                    element.isContentEditable
                );
            };

            const clickDirectionButton = (buttonText) => {
                const buttons = Array.from(parentDocument.querySelectorAll("button"));

                const target = buttons.find((button) => {
                    const text = button.innerText || button.textContent || "";
                    return text.includes(buttonText) && ["上", "下", "左", "右"].some((label) => text.includes(label));
                });

                if (target) {
                    target.click();
                    return true;
                }

                return false;
            };

            parentDocument.addEventListener("keydown", (event) => {
                if (isTypingTarget(event.target)) {
                    return;
                }

                const buttonText = keyToButtonText[event.key];

                if (!buttonText) {
                    return;
                }

                event.preventDefault();

                const now = Date.now();

                if (now - parentWindow.__mazeLastMoveTime < MOVE_COOLDOWN_MS) {
                    return;
                }

                if (clickDirectionButton(buttonText)) {
                    parentWindow.__mazeLastMoveTime = now;
                }
            });
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


# =========================================================
# 7. 页面标题与项目介绍
# =========================================================
st.title("🧩 玩转迷宫：寻路算法可视化学习")

st.markdown(
    """
    <div class="hero-panel">
        <div class="hero-kicker">Interactive Maze & Search Algorithm Lab</div>
        <div class="hero-title">用迷宫游戏理解 BFS、DFS 和 A* 搜索算法</div>
        <p class="hero-copy">
        这个网页应用以迷宫游戏作为学习场景。用户可以先手动挑战迷宫，从绿色起点走到红色终点；
        也可以调用 BFS、DFS 和 A* 三种搜索算法自动寻找路径。通过比较路径长度、访问节点数、
        非路径探索节点和搜索效率，用户可以在玩游戏的同时观察不同寻路算法的相同点和差异。
        此外，页面还设置了算法介绍和推荐资源栏目，整理了相关视频、学习网站和书籍链接，
        方便用户在体验项目后继续深入学习。
        </p>
        <p class="hero-copy">
        左侧可以调整迷宫规模、随机种子和难度模式；手动挑战中可以用方向键、
        WASD 或按钮控制蓝色圆点移动。自动寻路和算法对比模块会展示算法找到的路径、
        访问过的节点、非路径探索节点、搜索效率和运行时间，帮助用户更直观地理解
        BFS、DFS 和 A* 在迷宫寻路中的表现。
        </p>
        <p class="hero-copy">
        <strong>希望你在体验迷宫游戏乐趣的同时，也能更直观地学习和理解 DFS、BFS 与 A* 这三种搜索算法；推荐资源栏目中也整合了相关学习网站、视频和书籍，方便进一步学习。</strong>
        </p>

<div class="hero-stats">
    <div class="hero-stat"><strong>Maze Game</strong><span>手动挑战随机迷宫</span></div>
    <div class="hero-stat"><strong>Two Modes</strong><span>简单 / 复杂难度可选</span></div>
    <div class="hero-stat"><strong>Algorithms</strong><span>BFS / DFS / A*</span></div>
    <div class="hero-stat"><strong>Learning Tool</strong><span>算法介绍与推荐资源</span></div>
</div>
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 8. 侧边栏
# =========================================================
st.sidebar.header("⚙️ 迷宫参数设置")

cell_count = st.sidebar.slider(
    "迷宫规模",
    min_value=8,
    max_value=30,
    value=18,
    step=1
)

seed = st.sidebar.number_input(
    "随机种子",
    min_value=0,
    max_value=999999,
    value=42,
    step=1
)

st.sidebar.caption(
    "在选择迷宫规模后，可以通过调整随机种子生成不同样式的迷宫；相同种子会生成相同迷宫，方便重复挑战和算法对比。"
)

maze_mode = st.sidebar.selectbox(
    "模式",
    ["简单", "复杂"],
    index=1
)

if maze_mode == "简单":
    st.sidebar.info(
        "简单模式：使用 DFS 回溯法生成迷宫，通常长走廊更多、岔路相对较少，适合初次体验。"
    )
else:
    st.sidebar.info(
        "复杂模式：使用随机 Prim 方法生成迷宫，通常分支更多、岔路更密集，挑战感更强。"
    )

if "maze_grid" not in st.session_state:
    reset_game(cell_count, seed, maze_mode)

if st.sidebar.button("🔄 生成新迷宫"):
    reset_game(cell_count, seed, maze_mode)

if st.sidebar.button("↩️ 重新开始本局"):
    restart_current_maze()

st.sidebar.markdown("---")

st.sidebar.markdown(
    """
### 🧭 操作提示

1. 设置迷宫规模、随机种子和模式；
2. 点击“生成新迷宫”；
3. 在手动挑战中点击“开始挑战”；
4. 用方向键 / WASD 或按钮移动；
5. 到达红色终点即成功。

---

### ✨ 功能模块

- 迷宫生成  
- 手动挑战  
- 自动寻路  
- 算法对比  
- 算法介绍  
- 推荐资源  
"""
)


# =========================================================
# 9. 五个功能标签页
# =========================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎮 手动挑战", "🤖 自动寻路", "📊 算法对比", "📚 算法介绍", "🔗 推荐资源"])


# =========================================================
# Tab 1：手动挑战
# =========================================================
with tab1:
    st.subheader("🎮 手动挑战模式")
    st.markdown('<span class="section-chip">PLAY MODE</span>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("当前步数", st.session_state.move_count)

    with col2:
        st.metric("当前位置", str(st.session_state.player))

    with col3:
        st.metric("终点位置", str(st.session_state.end))

    with col4:
        st.metric("当前模式", st.session_state.get("maze_mode", maze_mode))

    if st.session_state.game_won:
        st.success(st.session_state.message)

        if st.session_state.shortest_steps is not None:
            st.markdown("### 本局表现分析")

            result_col1, result_col2, result_col3, result_col4, result_col5 = st.columns(5)

            with result_col1:
                st.metric("你的步数", st.session_state.move_count)

            with result_col2:
                st.metric("最短路径", st.session_state.shortest_steps)

            with result_col3:
                st.metric("多走步数", st.session_state.extra_steps)

            with result_col4:
                st.metric("路径效率", f"{st.session_state.player_efficiency:.1%}")

            with result_col5:
                st.metric("本局评级", st.session_state.player_grade)

            st.markdown(
                f'<div class="summary-card"><strong>理解：</strong>这里会用 BFS 计算当前迷宫的理论最短路径，再和玩家实际步数对比。'
                f'这样可以直观看到“自己探索”和“算法寻路”之间的差异。<br>'
                f'<strong>本局评价：</strong>{st.session_state.player_grade_comment}</div>',
                unsafe_allow_html=True
            )
    else:
        st.info(st.session_state.message)

    if st.session_state.just_won:
        st.balloons()
        st.session_state.just_won = False

    st.markdown("### 当前迷宫与操作区")
    st.markdown(
        '<div class="panel-note">左侧为迷宫地图，蓝色圆点代表玩家位置；可用方向键 / WASD 或右侧按钮移动。通关后，系统会用 BFS 计算理论最短路径，并根据你的实际步数给出 S / A / B / C 本局评级。</div>',
        unsafe_allow_html=True
    )

    maze_col, control_col = st.columns([3, 1])

    # 左边显示迷宫
    with maze_col:
        render_manual_maze(
            st.session_state.maze_grid,
            st.session_state.start,
            st.session_state.end,
            st.session_state.player
        )

    # 右边显示操作按钮
    with control_col:
        st.markdown("### 游戏控制")

        st.button(
            "▶️ 开始挑战",
            use_container_width=True,
            on_click=start_challenge
        )

        st.button(
            "↩️ 重新开始本局",
            key="restart_tab",
            use_container_width=True,
            on_click=restart_current_maze
        )

        st.button(
            "🔄 生成新迷宫",
            key="new_tab",
            use_container_width=True,
            on_click=reset_game,
            args=(cell_count, seed, maze_mode)
        )

        st.markdown("---")
        st.markdown("### 方向控制")

        up_col1, up_col2, up_col3 = st.columns([1, 2, 1])

        with up_col2:
            st.button(
                "⬆️ 上",
                key="move_up_btn",
                use_container_width=True,
                on_click=move_player,
                args=(-1, 0)
            )

        left_col, down_col, right_col = st.columns(3)

        with left_col:
            st.button(
                "⬅️ 左",
                key="move_left_btn",
                use_container_width=True,
                on_click=move_player,
                args=(0, -1)
            )

        with down_col:
            st.button(
                "⬇️ 下",
                key="move_down_btn",
                use_container_width=True,
                on_click=move_player,
                args=(1, 0)
            )

        with right_col:
            st.button(
                "➡️ 右",
                key="move_right_btn",
                use_container_width=True,
                on_click=move_player,
                args=(0, 1)
            )

        st.markdown("---")
        st.markdown(
            """
            <div class="control-hint">
            先点击“开始挑战”，再使用方向键 / WASD 或方向按钮移动蓝色圆点。
            绿色为起点，红色为终点。
            </div>
            """,
            unsafe_allow_html=True
        )

    render_keyboard_controls()


# =========================================================
# Tab 2：自动寻路
# =========================================================
with tab2:
    st.subheader("🤖 自动寻路模式")
    st.markdown('<span class="section-chip">SOLVER MODE</span>', unsafe_allow_html=True)

    algorithm = st.selectbox(
        "请选择搜索算法",
        ["BFS", "DFS", "A*"]
    )

    show_visited = st.checkbox("显示算法访问过的格子", value=True)

    if st.button("🚀 开始自动寻路"):
        path, visited, elapsed = solve_maze(
            algorithm,
            st.session_state.maze_grid,
            st.session_state.start,
            st.session_state.end
        )

        st.session_state.last_algorithm = algorithm
        st.session_state.last_path = path
        st.session_state.last_visited = visited
        st.session_state.last_elapsed = elapsed

    if st.session_state.last_algorithm is not None:
        path = st.session_state.last_path
        visited = st.session_state.last_visited
        elapsed = st.session_state.last_elapsed

        st.markdown("### 寻路结果")
        st.markdown(
            '<div class="panel-note">同一张迷宫上展示算法找到的最终路径，以及搜索过程中访问过的格子数量。</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("使用算法", st.session_state.last_algorithm)

        with col2:
            st.metric("路径长度", len(path) - 1 if path else "未找到")

        with col3:
            st.metric("访问节点数", len(visited))

        with col4:
            st.metric("运行时间", f"{elapsed:.3f} ms")

        if path:
            st.success("成功找到从起点到终点的路径。")
        else:
            st.error("没有找到路径。")

        st.markdown("### 路径可视化")

        draw_maze(
            st.session_state.maze_grid,
            st.session_state.start,
            st.session_state.end,
            path=path,
            visited=visited if show_visited else []
        )

        st.markdown("### 算法说明")

        if st.session_state.last_algorithm == "BFS":
            st.write(
                "BFS 是广度优先搜索，会从起点开始一层一层向外扩展；它通常访问节点较多，但能够保证找到最短路径。"
            )
            st.info(
                "为什么 BFS 能找最短路：本项目中每移动一步的代价相同，所以迷宫可以看成无权图。BFS 按距离一层层扩展，第一次到达终点时得到的就是最短路径。"
            )
        elif st.session_state.last_algorithm == "DFS":
            st.write(
                "DFS 是深度优先搜索，会沿着一条路径尽量往深处走；它实现简单，可能很快找到出口，但不保证最短路径。"
            )
        else:
            st.write(
                "A* 会结合已经走过的距离和到终点的估计距离；它搜索更有方向性，通常能减少无效探索。"
            )


# =========================================================
# Tab 3：算法对比
# =========================================================
with tab3:
    st.subheader("📊 算法对比模式")
    st.markdown('<span class="section-chip">BENCHMARK MODE</span>', unsafe_allow_html=True)

    st.write(
        "点击按钮后，程序会在同一个迷宫上分别运行 BFS、DFS 和 A*，并从路径长度、访问节点数、非路径探索节点、探索比例、搜索效率和运行时间等多个角度进行比较。"
    )

    if st.button("📈 比较三种算法"):
        results = []

        for alg in ["BFS", "DFS", "A*"]:
            path, visited, elapsed = solve_maze(
                alg,
                st.session_state.maze_grid,
                st.session_state.start,
                st.session_state.end
            )

            row = build_algorithm_result_row(
                alg,
                path,
                visited,
                elapsed,
                st.session_state.maze_grid
            )

            results.append(row)

        st.session_state.compare_result = results

    if st.session_state.compare_result:
        st.markdown("### 综合对比表格")
        st.markdown(
            '<div class="panel-note">同一张迷宫下比较三种算法。路径长度反映最终路线，访问节点数和非路径探索节点反映搜索过程中的探索成本。</div>',
            unsafe_allow_html=True
        )

        st.table(st.session_state.compare_result)

        valid_rows = [
            row for row in st.session_state.compare_result
            if isinstance(row["路径长度/步"], int)
        ]

        if valid_rows:
            min_length = min(row["路径长度/步"] for row in valid_rows)
            min_visited = min(row["访问节点数"] for row in valid_rows)
            min_time = min(row["运行时间/ms"] for row in valid_rows)

            best_path_algs = [row["算法"] for row in valid_rows if row["路径长度/步"] == min_length]
            least_visited_algs = [row["算法"] for row in valid_rows if row["访问节点数"] == min_visited]
            fastest_algs = [row["算法"] for row in valid_rows if row["运行时间/ms"] == min_time]

            st.markdown("### 自动结论")

            st.markdown(
                f'''
<div class="summary-card">
<strong>当前迷宫下的比较结果：</strong><br>
- 路径长度最短：{", ".join(best_path_algs)}，长度为 {min_length} 步；<br>
- 访问节点最少：{", ".join(least_visited_algs)}，访问 {min_visited} 个节点；<br>
- 运行时间最短：{", ".join(fastest_algs)}，约 {min_time:.4f} ms。<br>
<strong>推荐理解：</strong>追求最短路径时优先关注 BFS / A*；追求减少无效探索时优先关注访问节点数；只判断是否有路时 DFS 也能完成任务。
</div>
''',
                unsafe_allow_html=True
            )

        st.markdown("### 指标解释")

        st.write(
            """
- **路径长度**：从起点到终点最终走了多少步；
- **路径节点数**：最终答案路径中包含多少个格子；
- **访问节点数**：算法在搜索过程中实际检查过多少个格子；
- **非路径探索节点**：访问过但不属于最终路径的节点，越多说明无效探索越多；
- **探索比例**：访问节点数占全部可走格子的比例；
- **搜索效率**：最终路径节点数 / 访问节点数，越高说明搜索越集中；
- **运行时间**：程序实际运行算法所消耗的时间。

补充说明：运行时间会受到设备性能和页面状态影响，因此更适合作为辅助参考；访问节点数、非路径探索节点和搜索效率更能反映算法搜索过程的差异。
"""
        )

        st.markdown("### 简易柱状图：访问节点数")

        max_visited = max(row["访问节点数"] for row in st.session_state.compare_result)

        for row in st.session_state.compare_result:
            ratio = row["访问节点数"] / max_visited if max_visited else 0
            st.write(f"{row['算法']}：{row['访问节点数']} 个节点")
            st.progress(ratio)

        st.markdown("### 简易柱状图：非路径探索节点")

        max_non_path = max(row["非路径探索节点"] for row in st.session_state.compare_result)

        for row in st.session_state.compare_result:
            ratio = row["非路径探索节点"] / max_non_path if max_non_path else 0
            st.write(f"{row['算法']}：{row['非路径探索节点']} 个非路径节点")
            st.progress(ratio)

        st.markdown("### 简易柱状图：搜索效率")

        efficiency_values = []

        for row in st.session_state.compare_result:
            value = row["搜索效率"].replace("%", "")
            efficiency_values.append(float(value))

        max_efficiency = max(efficiency_values) if efficiency_values else 0

        for row, value in zip(st.session_state.compare_result, efficiency_values):
            ratio = value / max_efficiency if max_efficiency else 0
            st.write(f"{row['算法']}：{row['搜索效率']}")
            st.progress(ratio)

        st.markdown("### 结果解读")

        st.write(
            """
在本项目生成的完美迷宫中，起点到终点通常只有一条真正可行的通路，所以三种算法最后找到的路径长度可能接近甚至相同。

但是，三种算法的搜索过程不同：

- **BFS** 会一层一层扩展，通常能保证最短路径，但可能访问很多节点；
- **DFS** 会优先深入某一条路线，可能较快碰到终点，也可能走很多冤枉路；
- **A\\*** 会利用曼哈顿距离估计方向，通常搜索更集中，非路径探索节点可能更少。

因此，本模块不只是比较最终答案，更重要的是比较“算法找到答案的过程”。
"""
        )


# =========================================================
# Tab 4：算法介绍
# =========================================================
with tab4:
    st.subheader("📚 算法介绍")
    st.markdown('<span class="section-chip">LEARNING MODE</span>', unsafe_allow_html=True)

    st.write(
        """
这个模块用来帮助用户理解 BFS、DFS 和 A* 三种搜索算法。
它们都可以用来“找路”，但搜索思路不同：有的像地毯式搜索，有的像一条路走到底，有的像导航软件一样带有方向感。
"""
    )

    selected_alg = st.selectbox(
        "选择想了解的算法",
        ["BFS", "DFS", "A*"],
        key="algorithm_intro_select"
    )

    algorithm_details = {
        "BFS": {
            "中文名": "广度优先搜索",
            "核心思想": "从起点开始，按照距离由近到远一层一层向外扩展。",
            "生活类比": "像往水面扔一颗石子，水波会一圈一圈向外扩散；BFS 也是先检查离起点最近的一圈，再检查更远的一圈。",
            "常见应用": [
                "无权地图中的最短路径，例如每走一步代价都相同的迷宫最短路。",
                "社交网络中寻找“几度好友”，例如从你开始找离你最近的共同朋友。",
                "网页爬虫中按层级访问网页链接。",
                "游戏中寻找最少步数可以到达的位置。"
            ],
            "数据结构": "队列 Queue",
            "是否最短路": "是",
            "时间复杂度": "O(V + E)",
            "空间复杂度": "O(V)",
            "优点": "一定先找到步数最少的路径，结果稳定，逻辑容易理解。",
            "缺点": "需要把同一层的很多节点都保存下来，访问节点可能很多，空间开销较大。",
            "本项目中的表现": "在迷宫中，BFS 会从起点向四周一层层扩散，因此通常能保证找到最短路径，但可能访问较多格子。",
            "伪代码": """
把起点放入队列
while 队列不为空:
    取出队首节点
    如果当前节点是终点:
        结束搜索
    否则:
        把所有没有访问过的相邻节点加入队列
根据 parent 字典还原最终路径
"""
        },
        "DFS": {
            "中文名": "深度优先搜索",
            "核心思想": "先沿着一条路尽量往深处走，走不通再回退，换另一条路继续尝试。",
            "生活类比": "像你在一个岔路很多的山洞里探路：先随便选一条路一直走到底，如果走不通，就退回上一个岔路口再换一条路。",
            "常见应用": [
                "判断图中两个点是否连通。",
                "回溯问题，例如数独、八皇后、排列组合搜索。",
                "文件夹遍历，例如先进入一个文件夹，把里面的子文件夹一路打开到底。",
                "迷宫中判断是否存在一条可行路径。"
            ],
            "数据结构": "栈 Stack",
            "是否最短路": "否",
            "时间复杂度": "O(V + E)",
            "空间复杂度": "O(V)",
            "优点": "实现简单，适合探索所有可能路径，内存占用相对较低。",
            "缺点": "可能一开始就走进很深的错误方向，因此不一定高效，也不保证找到最短路径。",
            "本项目中的表现": "在迷宫中，DFS 可能很快碰巧找到终点，也可能在错误分支里走很久，所以它的访问节点数和路径效率不稳定。",
            "伪代码": """
把起点放入栈
while 栈不为空:
    弹出栈顶节点
    如果当前节点是终点:
        结束搜索
    否则:
        把所有没有访问过的相邻节点加入栈
根据 parent 字典还原最终路径
"""
        },
        "A*": {
            "中文名": "A 星搜索算法",
            "核心思想": "同时考虑已经走过的距离和离终点的估计距离，优先搜索看起来更接近终点的方向。",
            "生活类比": "像导航软件。导航不会盲目把所有路都试一遍，而是会根据当前位置、终点方向和预计距离，优先选择更可能接近目的地的路线。",
            "常见应用": [
                "游戏地图中的角色自动寻路。",
                "机器人路径规划。",
                "导航系统中的路径搜索。",
                "需要在较大地图中快速找到较优路径的场景。"
            ],
            "数据结构": "优先队列 Heap",
            "是否最短路": "通常是",
            "时间复杂度": "最坏可接近 O(V + E)",
            "空间复杂度": "O(V)",
            "优点": "比 BFS 更有方向感，通常能减少无效探索，搜索效率较高。",
            "缺点": "依赖启发函数。如果估计距离设计不好，优势会下降。",
            "本项目中的表现": "本项目中 A* 使用曼哈顿距离作为启发函数，也就是只考虑上下左右移动时，到终点还差多少行和多少列。",
            "伪代码": """
把起点放入优先队列
while 优先队列不为空:
    取出 f_score 最小的节点
    如果当前节点是终点:
        结束搜索
    否则:
        计算相邻节点的 g_score 和 h_score
        f_score = g_score + h_score
        把更优的相邻节点加入优先队列
根据 parent 字典还原最终路径
"""
        }
    }

    detail = algorithm_details[selected_alg]

    st.markdown(
        f'<div class="alg-heading">{selected_alg}：{detail["中文名"]}</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("主要数据结构", detail["数据结构"])

    with col2:
        st.metric("是否保证最短路径", detail["是否最短路"])

    with col3:
        if selected_alg == "A*":
            st.metric("搜索特点", "有方向感")
        elif selected_alg == "BFS":
            st.metric("搜索特点", "一层层扩散")
        else:
            st.metric("搜索特点", "一条路走到底")

    st.markdown("### 1. 核心思想")
    st.info(detail["核心思想"])

    st.markdown("### 2. 生活化理解")
    st.write(detail["生活类比"])

    st.markdown("### 3. 最常用在哪里")
    for item in detail["常见应用"]:
        st.write(f"- {item}")

    st.markdown("### 4. 优点与局限")

    compare_table = [
        {"项目": "优点", "说明": detail["优点"]},
        {"项目": "局限", "说明": detail["缺点"]},
        {"项目": "时间复杂度", "说明": detail["时间复杂度"]},
        {"项目": "空间复杂度", "说明": detail["空间复杂度"]},
        {"项目": "在本项目中的表现", "说明": detail["本项目中的表现"]}
    ]

    st.table(compare_table)

    st.caption("说明：这里的 V 可以理解为迷宫中的可通行格子数量，E 可以理解为格子之间可通行的连接数量。")

    st.markdown("### 5. 伪代码理解")

    st.code(detail["伪代码"], language="text")

    st.markdown("### 6. 和本项目代码的对应关系")

    if selected_alg == "BFS":
        st.write(
            """
在本项目代码中，BFS 对应 `bfs()` 函数。它使用 `deque` 作为队列，每次从队首取出一个节点，再把没有访问过的相邻节点加入队尾。
由于它按照距离起点由近到远的顺序搜索，所以在无权迷宫中可以保证找到最短路径。
"""
        )
    elif selected_alg == "DFS":
        st.write(
            """
在本项目代码中，DFS 对应 `dfs()` 函数。它使用列表 `stack` 模拟栈结构，每次弹出最后加入的节点继续向深处搜索。
这种方法很像“先沿一条路一直走”，适合展示深度优先搜索和回溯思想，但不一定找到最短路径。
"""
        )
    else:
        st.write(
            """
在本项目代码中，A* 对应 `astar()` 函数。它使用 `heapq` 实现优先队列，并通过 `manhattan()` 函数计算当前节点到终点的估计距离。
A* 的评价函数可以理解为：

f_score = 已经走过的距离 g_score + 到终点的估计距离 h_score

所以它比普通 BFS 更有方向感。
"""
        )

    st.markdown("### 7. 三种算法的直观对比")

    summary_table = [
        {
            "算法": "BFS",
            "像什么": "水波一圈圈扩散",
            "是否保证最短路": "是",
            "优势": "结果稳定，能找最短路",
            "不足": "可能访问很多节点"
        },
        {
            "算法": "DFS",
            "像什么": "沿一条路走到底",
            "是否保证最短路": "否",
            "优势": "实现简单，适合回溯",
            "不足": "可能走很多冤枉路"
        },
        {
            "算法": "A*",
            "像什么": "导航软件找路",
            "是否保证最短路": "通常可以",
            "优势": "有方向感，效率较高",
            "不足": "依赖启发函数"
        }
    ]

    st.table(summary_table)

    st.markdown("### 8. 小结")

    st.success(
        """
如果只关心“最短路径”，BFS 是最直接的选择；
如果只想判断“有没有路”，DFS 简单好用；
如果希望在较大地图中更快找到路径，A* 通常更高效。

因此，本项目不仅是一个迷宫小游戏，也可以作为理解搜索算法的可视化实验工具。
"""
    )


# =========================================================
# Tab 5：推荐资源
# =========================================================
with tab5:
    st.subheader("🔗 推荐学习网站、视频与书籍")
    st.markdown('<span class="section-chip">RESOURCE CENTER</span>', unsafe_allow_html=True)

    st.write(
        """
这里整理了一些与本项目相关的学习资源，帮助用户进一步理解 BFS、DFS 和 A*。
资源按照交互可视化、文字教程、视频课程和推荐书籍分类展示；
"""
    )

    st.info(
        "推荐学习顺序：先看中文图文资料理解基本概念 → 再看可视化网页观察搜索过程 → 最后看视频课程或经典教材系统补充。"
    )

    with st.expander("一、交互式网页与可视化工具", expanded=False):
        st.markdown(
            """
**1. Hello 算法：图的遍历**  
这是一个中文开源算法学习网站，内容比较适合初学者。它会先解释图的基本概念，例如节点、边、邻接关系，再引出 BFS 和 DFS 这两种常见遍历方法。  
这个资源适合用来补充本项目的底层逻辑：在迷宫中，每一个可走格子都可以看成图中的一个节点，两个相邻且中间没有墙的格子可以看成一条边。因此，迷宫寻路本质上就是在图中从起点搜索到终点。  
如果你想先用中文把“图搜索为什么能解决迷宫问题”理解清楚，可以先看这个网站。  
[打开网页：Hello 算法 - 图的遍历](https://www.hello-algo.com/chapter_graph/graph_traversal/)

---

**2. VisuAlgo 中文版：图的遍历（DFS / BFS）**  
这个网页最大的特点是“动态可视化”。它会把图中的节点访问顺序一步一步展示出来，适合观察 BFS 和 DFS 的搜索过程。  
对于 BFS，可以看到它像水波一样从起点向外一层层扩散；对于 DFS，可以看到它会沿着一条路径不断深入，走到底后再回退。  
这个资源和本项目的“算法对比”栏目很互补：本项目展示的是迷宫中的搜索结果，而 VisuAlgo 更适合单独观察算法本身的遍历顺序。  
[打开网页：VisuAlgo 中文版 - 图的遍历](https://visualgo.net/zh/dfsbfs)

---

**3. Red Blob Games：Introduction to A\\***  
这是学习 A* 算法非常经典的可视化网页。它用地图和路径示意图解释了 BFS、Dijkstra 和 A* 之间的关系，能够帮助理解 A* 为什么比普通搜索更“有方向感”。  
在本项目中，A* 会使用曼哈顿距离估计当前位置到终点的距离；这个网页可以进一步解释“启发函数”为什么能减少无效搜索。  
如果想理解游戏寻路、地图导航、路径规划中为什么常用 A*，这个网页很值得参考。  
[打开网页：Red Blob Games - Introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html)

---

**4. Red Blob Games：Pathfinding Pages**  
这是 Red Blob Games 的路径搜索专题页面，里面整理了 A*、BFS、Dijkstra、地图网格、启发函数、路径平滑等多个路径规划相关主题。  
它适合在已经了解 A* 基本思想之后继续扩展，例如思考：如果地图不是迷宫，而是有不同地形代价的地图，算法应该如何变化？如果移动方向不只是上下左右，还允许斜向移动，启发函数又该怎样设计？  
这个资源更适合作为进阶阅读。  
[打开网页：Red Blob Games - Pathfinding Pages](https://www.redblobgames.com/pathfinding/)

---

**5. Amit's A* Pages**  
这个网页更偏向游戏开发中的路径规划。它会从“游戏角色如何自动走到目标点”这个实际问题出发，解释图搜索、地图表示、启发函数和路径规划策略。  
它和本项目的迷宫自动寻路场景非常接近，因为本项目中的蓝色玩家圆点也可以看成一个游戏角色，而 BFS、DFS 和 A* 就是不同的“自动找路策略”。  
如果后续想把项目扩展成更像小游戏的形式，比如加入障碍物、地形代价或动态目标，可以参考这个网页。  
[打开网页：Amit's A* Pages](https://theory.stanford.edu/~amitp/GameProgramming/)
"""
        )

    with st.expander("二、BFS、DFS、A* 文字教程"):
        st.markdown(
            """
**6. OI Wiki：BFS（图论）**  
这个页面系统介绍了 BFS，也就是广度优先搜索。它会从图论角度说明 BFS 的核心过程：先访问起点，再访问距离起点为 1 的节点，然后访问距离为 2 的节点，依次向外扩展。  
这正好对应本项目中 BFS 的特点：由于迷宫中每一步移动代价相同，所以 BFS 第一次到达终点时，就能得到最短步数路径。  
如果想更正式地理解“为什么 BFS 能求无权图最短路”，可以看这个页面。  
[打开网页：OI Wiki - BFS（图论）](https://oi-wiki.org/graph/bfs/)

---

**7. OI Wiki：DFS（图论）**  
这个页面介绍 DFS，也就是深度优先搜索。DFS 的特点是从某个节点出发，尽可能向更深的节点继续搜索，直到无法继续后再回溯。  
这个过程和人在迷宫里“先沿着一条路走到底，走不通再退回来换路”很相似。  
在本项目中，DFS 不一定找到最短路径，但它可以展示一种非常典型的“探索—回退”搜索思想。  
[打开网页：OI Wiki - DFS（图论）](https://oi-wiki.org/graph/dfs/)

---

**8. OI Wiki：BFS（搜索）**  
这个页面从“搜索问题”的角度介绍 BFS，更强调 BFS 在状态空间中的应用。很多问题都可以转化为“从初始状态出发，每一步转移到新的状态，寻找目标状态”。  
本项目中的迷宫也是这样：玩家当前位置是一个状态，每次上下左右移动就是状态转移，红色终点就是目标状态。  
因此，这个页面适合理解 BFS 不只用于图，也可以用于最短步数、最少操作次数等问题。  
[打开网页：OI Wiki - BFS（搜索）](https://oi-wiki.org/search/bfs/)

---

**9. OI Wiki：DFS（搜索）**  
这个页面从搜索和回溯角度介绍 DFS，适合理解 DFS 在枚举、路径探索和回溯问题中的作用。  
如果后续想扩展本项目，例如不只是找一条路径，而是寻找所有可能路径，或者统计从起点到终点有多少种走法，DFS 会更常用。  
它可以帮助理解 DFS 为什么经常和递归、回溯、路径记录这些概念一起出现。  
[打开网页：OI Wiki - DFS（搜索）](https://oi-wiki.org/search/dfs/)

---

**10. 中文维基百科：A* 搜索算法**  
这个页面适合快速了解 A* 的基本定义、公式和应用场景。A* 通常用于路径查找和图遍历，常见场景包括游戏角色移动、地图导航、机器人路径规划等。  
在本项目中，A* 的核心公式可以理解为：综合已经走过的距离和到终点的估计距离，然后优先选择更有希望到达终点的位置。  
这个页面适合作为 A* 的中文入门补充。  
[打开网页：中文维基百科 - A* 搜索算法](https://zh.wikipedia.org/zh-cn/A%2A%E6%90%9C%E5%B0%8B%E6%BC%94%E7%AE%97%E6%B3%95)

---

**11. GeeksforGeeks：Difference between BFS and DFS**  
这个网页适合快速对比 BFS 和 DFS。它会从搜索策略、使用的数据结构、访问顺序、应用场景等角度整理二者区别。  
如果想做一个简洁的对比表，例如“BFS 用队列，DFS 用栈”“BFS 适合最短路，DFS 适合路径存在性和回溯”，这个网页很方便。  
它适合作为本项目“算法对比”栏目中理论解释的补充资料。  
[打开网页：Difference between BFS and DFS](https://www.geeksforgeeks.org/dsa/difference-between-bfs-and-dfs/)

---

**12. GeeksforGeeks：A* Search Algorithm**  
这个网页介绍 A* 的基本思想、评价函数和搜索流程。它会解释为什么 A* 要同时考虑实际代价和估计代价，也就是常见的 f(n)=g(n)+h(n)。  
在本项目中，g(n) 可以理解为从起点已经走了多少步，h(n) 可以理解为当前格子到终点的曼哈顿距离。  
如果想把本项目里的 `astar()` 函数和理论公式对应起来，可以参考这个页面。  
[打开网页：A* Search Algorithm](https://www.geeksforgeeks.org/dsa/a-search-algorithm/)

---

**13. Programiz：Graph BFS**  
这个网页用比较简洁的语言解释 BFS 的流程，并配有基础代码示例。它适合在已经有一点 Python 或数据结构基础后阅读。  
相比更理论化的教材，它更像一个快速教程，可以帮助理解队列在 BFS 中的作用，以及为什么需要记录访问过的节点。  
这个资源适合和本项目中的 `bfs()` 函数对照。  
[打开网页：Programiz - BFS Algorithm](https://www.programiz.com/dsa/graph-bfs)

---

**14. Programiz：Graph DFS**  
这个网页介绍 DFS 的基本流程和代码思路，适合理解栈结构、递归思想和访问标记。  
在本项目中，DFS 使用栈来保存待探索节点，因此它会优先处理最近加入的节点，这就形成了“深度优先”的效果。  
这个资源适合和本项目中的 `dfs()` 函数对照。  
[打开网页：Programiz - DFS Algorithm](https://www.programiz.com/dsa/graph-dfs)
"""
        )

    with st.expander("三、推荐视频课程"):
        st.markdown(
            """
**15. Bilibili：图 Graph、深度优先遍历 DFS、广度优先遍历 BFS**  
这个视频适合初学者理解图的基本结构，以及 DFS 和 BFS 是如何遍历图的。  
它和本项目中的核心建模思路很接近：把迷宫中的每个可走格子看成图中的节点，把相邻可通行格子之间的连接看成边。  
看完这个视频后，再回到本项目观察三种算法的访问节点数和最终路径，会更容易理解为什么不同算法表现不同。  
[打开视频：图 Graph、DFS、BFS](https://www.bilibili.com/video/BV1254y1976m/)

---

**16. Bilibili：搜索“BFS DFS 图遍历 可视化”**  
B 站上有很多中文动画讲解视频，这个搜索结果适合找到更直观的动态演示。  
如果你觉得文字说明比较抽象，可以先看动画：BFS 通常会像圆圈一样向外扩展，DFS 则会沿着一个方向不断深入。  
这类视频适合作为课堂展示或自学补充。  
[打开搜索：BFS DFS 图遍历 可视化](https://search.bilibili.com/all?keyword=BFS%20DFS%20%E5%9B%BE%E9%81%8D%E5%8E%86%20%E5%8F%AF%E8%A7%86%E5%8C%96)

---

**17. Bilibili：搜索“A* 算法 路径规划 可视化”**  
这个搜索适合寻找 A* 在地图导航、机器人路径规划和游戏寻路中的动画讲解。  
A* 相比 BFS 更难理解，因为它引入了启发函数。通过可视化视频，可以更直观看到算法为什么会优先朝终点方向搜索。  
如果想把 A* 和导航软件、游戏角色寻路联系起来，可以参考这类视频。  
[打开搜索：A* 算法 路径规划 可视化](https://search.bilibili.com/all?keyword=A%2A%20%E7%AE%97%E6%B3%95%20%E8%B7%AF%E5%BE%84%E8%A7%84%E5%88%92%20%E5%8F%AF%E8%A7%86%E5%8C%96)

---

**18. MIT OpenCourseWare：Breadth-First Search**  
这是 MIT 算法课程中的 BFS 讲解，适合系统理解 BFS 在图搜索和最短路径中的作用。  
它会比普通入门视频更正式，通常会涉及算法正确性、运行效率和图论背景。  
如果想进一步解释“为什么 BFS 在无权图中一定能找到最短路径”，可以参考这个课程。  
[打开课程页面：MIT OCW - Breadth-First Search](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-13-breadth-first-search-bfs/)

---

**19. MIT OpenCourseWare：Depth-First Search**  
这是 MIT 算法课程中的 DFS 讲解，除了 DFS 本身，还会涉及拓扑排序、环检测等图算法应用。  
它适合在理解 DFS 的基本遍历过程之后继续学习：DFS 不只是能用来“找路”，还可以用于很多图结构分析问题。  
这个资源更适合进阶学习。  
[打开课程页面：MIT OCW - Depth-First Search](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/resources/lecture-14-depth-first-search-dfs-topological-sort/)

---

**20. MIT 6.006 Introduction to Algorithms 播放列表**  
这是 MIT 的算法课程播放列表，内容比较系统，包含 BFS、DFS、最短路径、排序、动态规划等主题。  
如果想从本项目继续往算法课程深入学习，可以从这个播放列表中选择图搜索相关内容观看。  
它适合作为长期学习资源，而不是一次性全部看完。  
[打开播放列表：MIT 6.006 Introduction to Algorithms](https://www.youtube.com/playlist?list=PLUl4u3cNGP63EdVPNLG3ToM6LaEUuStEY)
"""
        )

    with st.expander("四、推荐书籍"):
        st.markdown(
            """
**21.《啊哈！算法》**  
这本书比较适合算法入门，语言风格比较轻松，很多内容会用故事化、生活化的方式解释算法思想。  
它适合刚开始接触搜索、图、队列、栈等概念的同学。对于本项目来说，可以帮助理解 BFS 和 DFS 的直观含义，而不是一上来就陷入复杂公式。  
如果想用比较轻松的方式理解“算法到底在做什么”，可以先看这本。  
[打开书籍介绍：图灵社区 - 啊哈！算法](https://www.ituring.com.cn/book/1430)

---

**22.《算法图解》**  
这本书的特点是图比较多，适合通过插图建立直观认识。它适合理解算法效率、搜索、递归、散列表、图算法等基础主题。  
它的理论深度不算很高，但很适合初学阶段建立整体框架。对于本项目来说，它可以帮助理解为什么不同算法的搜索方式不同，为什么访问节点数和运行时间会有差异。  
如果你喜欢“先看图再理解代码”，这本书比较合适。  
[打开书籍介绍：豆瓣读书 - 算法图解](https://book.douban.com/subject/26979890/)

---

**23.《算法竞赛入门经典》**  
这本书更适合想进一步学习搜索、图论和算法题的同学。它会接触更多实际题目，因此比纯入门书更偏训练和应用。  
对于本项目来说，DFS、BFS 不只是迷宫寻路算法，也常出现在连通性判断、最短步数、状态搜索、回溯枚举等问题中。  
如果想把本项目里的搜索算法扩展到更多题目场景，可以参考这本书。  
[打开书籍检索：当当 - 算法竞赛入门经典](https://search.dangdang.com/?key=%CB%E3%B7%A8%BE%BA%C8%FC%C8%EB%C3%C5%BE%AD%B5%E4)

---

**24.《数据结构（C语言版）》严蔚敏**  
这本书是国内数据结构课程中比较常见的教材，适合从课程角度理解栈、队列、图的存储、图的遍历等内容。  
本项目中的 BFS 使用队列思想，DFS 使用栈思想，迷宫可以抽象为图结构，这些都属于数据结构课程的核心内容。  
如果想从更规范的课程体系理解本项目背后的数据结构基础，可以参考这本书。  
[打开书籍检索：京东 - 数据结构 C语言版 严蔚敏](https://search.jd.com/Search?keyword=%E6%95%B0%E6%8D%AE%E7%BB%93%E6%9E%84%20C%E8%AF%AD%E8%A8%80%E7%89%88%20%E4%B8%A5%E8%94%9A%E6%95%8F)

---

**25.《Hello 算法》**  
这是一本开源免费的中文算法入门书，配有图解和代码示例，适合边看图边理解算法过程。  
它的优点是在线阅读方便，而且内容从数据结构到常见算法都有覆盖。对于本项目，可以重点看图、队列、栈、图遍历等部分。  
如果不想先买书，可以优先看这个在线资源。  
[打开在线书籍：Hello 算法](https://www.hello-algo.com/)

---

**26. Introduction to Algorithms, CLRS**  
这是经典算法教材，适合系统学习 BFS、DFS、最短路径、图算法等内容。  
它更偏理论，会讨论算法正确性、时间复杂度和严格证明。如果已经理解了本项目中的直观演示，想进一步学习更规范的算法分析，可以参考这本书。  
这本书难度较高，更适合作为进阶资料。  
[打开书籍介绍：MIT Press - Introduction to Algorithms](https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/)

---

**27. Algorithms, 4th Edition - Robert Sedgewick & Kevin Wayne**  
这本书配套网站内容丰富，图算法部分包括深度优先搜索、广度优先搜索、最短路径等内容，适合配合代码学习。  
它的优势是代码实现和算法思想结合比较紧密，适合想继续写更多图算法程序的同学。  
如果想从本项目继续扩展到 Dijkstra、最小生成树、连通分量等内容，可以参考这本书和配套网站。  
[打开书籍网站：Algorithms, 4th Edition](https://algs4.cs.princeton.edu/)

---

**28. The Algorithm Design Manual - Steven Skiena**  
这本书更偏实际问题建模和算法设计，适合想进一步理解“遇到一个问题时应该选择什么算法”的同学。  
它不像普通教材只讲公式，也会讨论算法在实际问题中的使用方式。对于本项目来说，它可以帮助理解路径搜索为什么属于图算法问题，以及如何根据问题特征选择 BFS、DFS、A* 或其他算法。  
这本书适合作为进阶阅读。  
[打开书籍介绍：Springer - The Algorithm Design Manual](https://link.springer.com/book/10.1007/978-3-030-54256-6)
"""
        )

    st.success(
        """
总结建议：
中文资料适合先建立直观理解，英文经典资料适合进一步深入。
本项目的重点不是堆资料，而是通过迷宫这个场景，把 BFS、DFS 和 A* 的搜索过程、路径结果和效率差异可视化展示出来。
"""
    )



# =========================================================
# 10. 页面底部说明
# =========================================================
st.markdown("---")

st.markdown(
    """
### 使用说明

1. 在左侧设置迷宫规模、随机种子和模式；
2. 点击“生成新迷宫”生成一个新的完美迷宫；
3. 在“手动挑战”中，先点击“开始挑战”，再用方向键 / WASD 或方向按钮控制蓝色圆点移动；
4. 蓝色圆点到达红色终点后，页面会显示挑战成功，并对比你的步数、最短路径和本局评级；
5. 在“自动寻路”中，可以选择 BFS、DFS 或 A* 算法自动寻找路径；
6. 在“算法对比”中，可以比较三种算法的路径长度、访问节点数、非路径探索节点、搜索效率和运行时间；
7. 在“算法介绍”中，可以查看 BFS、DFS 和 A* 的核心思想、生活化类比、伪代码和适用场景；
8. 在“推荐资源”中，可以查看可视化网页、文字教程、视频课程和推荐书籍；
9. 如果希望岔路更多、难度更高，可以在左侧选择“复杂”模式。

"""
)
