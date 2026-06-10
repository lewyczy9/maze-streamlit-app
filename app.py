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
    end_cell = (cell_count - 1, cell_count - 1)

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

    # 打开左侧入口和右侧出口，让迷宫更像纸面迷宫
    maze_grid[1][0] = 0
    maze_grid[grid_size - 2][grid_size - 1] = 0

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
def reset_game(cell_count, seed):
    maze_grid, start, end = generate_perfect_maze(cell_count, seed)
    base_img, pixel = build_base_maze_image(maze_grid, start, end)

    st.session_state.maze_grid = maze_grid
    st.session_state.start = start
    st.session_state.end = end
    st.session_state.base_maze_image = base_img
    st.session_state.base_maze_pixel = pixel

    st.session_state.player = start
    st.session_state.move_count = 0
    st.session_state.game_started = False
    st.session_state.game_won = False
    st.session_state.just_won = False

    st.session_state.message = "迷宫已生成。点击“开始挑战”后即可移动。"

    st.session_state.last_algorithm = None
    st.session_state.last_path = []
    st.session_state.last_visited = []
    st.session_state.last_elapsed = 0

    st.session_state.compare_result = []


def restart_current_maze():
    st.session_state.player = st.session_state.start
    st.session_state.move_count = 0
    st.session_state.game_started = False
    st.session_state.game_won = False
    st.session_state.just_won = False
    st.session_state.message = "本局已重新开始。点击“开始挑战”后即可移动。"


def start_challenge():
    st.session_state.game_started = True
    st.session_state.message = "挑战开始！请控制蓝色圆点走到红色终点。"


# =========================================================
# 6. 玩家移动
# =========================================================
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
        st.session_state.message = f"挑战成功！你一共走了 {st.session_state.move_count} 步。"
    else:
        st.session_state.message = "移动成功，继续寻找出口。"


def render_keyboard_controls():
    """
    为手动挑战模式添加键盘控制。
    使用方向键或 WASD 时，浏览器会触发对应的 Streamlit 方向按钮。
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

                if (clickDirectionButton(buttonText)) {
                    event.preventDefault();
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
st.title("🧩 迷宫生成与自动寻路可视化器")

st.markdown(
    """
    <div class="hero-panel">
        <div class="hero-kicker">Interactive Search Lab</div>
        <div class="hero-title">从随机迷宫到智能寻路的可视化实验台</div>
        <p class="hero-copy">
        使用 DFS 回溯法生成完美迷宫，手动挑战出口，并对比 BFS、DFS、A* 三种搜索算法的路径长度、
        访问节点数和运行时间。
        </p>
        <div class="hero-stats">
            <div class="hero-stat"><strong>Perfect Maze</strong><span>唯一通路迷宫生成</span></div>
            <div class="hero-stat"><strong>Keyboard Play</strong><span>方向键 / WASD 操作</span></div>
            <div class="hero-stat"><strong>Path Finding</strong><span>BFS / DFS / A*</span></div>
            <div class="hero-stat"><strong>Benchmark</strong><span>效率与路径对比</span></div>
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

if "maze_grid" not in st.session_state:
    reset_game(cell_count, seed)

if st.sidebar.button("🔄 生成新迷宫"):
    reset_game(cell_count, seed)

if st.sidebar.button("↩️ 重新开始本局"):
    restart_current_maze()

st.sidebar.markdown("---")

st.sidebar.markdown(
    """
### 🧭 操作提示

1. 设置迷宫规模和随机种子；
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
"""
)


# =========================================================
# 9. 三个功能标签页
# =========================================================
tab1, tab2, tab3 = st.tabs(["🎮 手动挑战", "🤖 自动寻路", "📊 算法对比"])


# =========================================================
# Tab 1：手动挑战
# =========================================================
with tab1:
    st.subheader("🎮 手动挑战模式")
    st.markdown('<span class="section-chip">PLAY MODE</span>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("当前步数", st.session_state.move_count)

    with col2:
        st.metric("当前位置", str(st.session_state.player))

    with col3:
        st.metric("终点位置", str(st.session_state.end))

    if st.session_state.game_won:
        st.success(st.session_state.message)
    else:
        st.info(st.session_state.message)

    if st.session_state.just_won:
        st.balloons()
        st.session_state.just_won = False

    st.markdown("### 当前迷宫与操作区")
    st.markdown(
        '<div class="panel-note">左侧为迷宫地图，蓝色圆点代表玩家位置；可用方向键 / WASD 或右侧按钮移动。</div>',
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
            args=(cell_count, seed)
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
        "点击按钮后，程序会在同一个迷宫上分别运行 BFS、DFS 和 A*，并比较路径长度、访问节点数和运行时间。"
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

            results.append({
                "算法": alg,
                "是否找到路径": "是" if path else "否",
                "路径长度": len(path) - 1 if path else "未找到",
                "访问节点数": len(visited),
                "运行时间/ms": round(elapsed, 4)
            })

        st.session_state.compare_result = results

    if st.session_state.compare_result:
        st.markdown("### 对比表格")
        st.markdown(
            '<div class="panel-note">三种算法运行在同一张迷宫上，因此访问节点数和运行时间更有可比性。</div>',
            unsafe_allow_html=True
        )
        st.table(st.session_state.compare_result)

        st.markdown("### 简易柱状图：访问节点数")

        max_visited = max(row["访问节点数"] for row in st.session_state.compare_result)

        for row in st.session_state.compare_result:
            ratio = row["访问节点数"] / max_visited if max_visited else 0
            st.write(f"{row['算法']}：{row['访问节点数']} 个节点")
            st.progress(ratio)

        st.markdown("### 简易柱状图：路径长度")

        valid_lengths = [
            row["路径长度"]
            for row in st.session_state.compare_result
            if isinstance(row["路径长度"], int)
        ]

        if valid_lengths:
            max_length = max(valid_lengths)

            for row in st.session_state.compare_result:
                alg = row["算法"]
                length = row["路径长度"]

                if isinstance(length, int):
                    ratio = length / max_length if max_length else 0
                    st.write(f"{alg}：{length} 步")
                    st.progress(ratio)
                else:
                    st.write(f"{alg}：未找到路径")

        st.markdown("### 结果解读")

        st.write(
            """
一般来说：

- **BFS** 能够保证找到最短路径，但可能访问较多节点；
- **DFS** 搜索方式更直接，但不一定找到最短路径；
- **A\\*** 会利用到终点的估计距离，通常搜索更有方向性。

在本项目生成的完美迷宫中，起点到终点的正确路径只有一条，因此不同算法找到的是同一条最终路径，但访问节点数量和搜索效率会有所不同。
"""
        )


# =========================================================
# 10. 页面底部说明
# =========================================================
st.markdown("---")

st.markdown(
    """
### 使用说明

1. 在左侧设置迷宫规模和随机种子；
2. 点击“生成新迷宫”生成一个新的完美迷宫；
3. 在“手动挑战”中，先点击“开始挑战”，再用方向键 / WASD 或方向按钮控制蓝色圆点移动；
4. 蓝色圆点到达红色终点后，页面会显示挑战成功；
5. 在“自动寻路”中，可以选择 BFS、DFS 或 A* 算法自动寻找路径；
6. 在“算法对比”中，可以比较三种算法的路径长度、访问节点数和运行时间。

"""
)
