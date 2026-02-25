"""
UI 樣式定義
===========
遊戲化友善風格 CSS 樣式
"""

# 主要 CSS 樣式 - 遊戲化友善風格
MAIN_CSS = """
<style>
    /* 遊戲化友善配色 */
    :root {
        --game-bg: #f0f4f8;
        --game-card: #ffffff;
        --game-primary: #4f46e5;
        --game-secondary: #7c3aed;
        --game-success: #10b981;
        --game-warning: #f59e0b;
        --game-danger: #ef4444;
        --game-info: #3b82f6;
        --game-text: #1f2937;
        --game-muted: #6b7280;
        --game-border: #e5e7eb;
        --game-gold: #fbbf24;
        --game-silver: #9ca3af;
        --game-bronze: #d97706;
    }
    
    .stApp { 
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
        font-family: "Noto Sans TC", -apple-system, sans-serif;
    }
    
    /* 主內容區域 */
    .main .block-container {
        background: var(--game-bg);
        border-radius: 24px;
        padding: 2rem !important;
        margin: 1rem;
        box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
    }
    
    /* 遊戲化標題 */
    .game-title {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 24px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        text-align: center;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.4);
    }
    .game-title h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    .game-title p {
        margin: 8px 0 0 0;
        font-size: 0.95rem;
        opacity: 0.9;
    }
    
    /* 進度條樣式 */
    .progress-container {
        background: var(--game-card);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
    }
    .progress-steps {
        display: flex;
        justify-content: space-between;
        position: relative;
    }
    .progress-step {
        display: flex;
        flex-direction: column;
        align-items: center;
        flex: 1;
        position: relative;
        z-index: 1;
    }
    .step-circle {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        font-weight: 700;
        margin-bottom: 8px;
        transition: all 0.3s ease;
    }
    .step-circle.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.5);
        transform: scale(1.1);
    }
    .step-circle.completed {
        background: var(--game-success);
        color: white;
    }
    .step-circle.pending {
        background: var(--game-border);
        color: var(--game-muted);
    }
    .step-label {
        font-size: 0.85rem;
        color: var(--game-text);
        font-weight: 500;
    }
    
    /* 任務卡片 */
    .quest-card {
        background: #ffffff !important;
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        border-left: 4px solid var(--game-primary);
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    .quest-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px -5px rgba(0,0,0,0.15);
    }
    .quest-card.completed {
        border-left-color: var(--game-success);
        background: #f0fdf4 !important;
    }
    .quest-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1f2937 !important;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .quest-desc {
        font-size: 0.9rem;
        color: #374151 !important;
    }
    
    /* 成就徽章 */
    .achievement-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .badge-gold {
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        color: #78350f;
    }
    .badge-silver {
        background: linear-gradient(135deg, #e5e7eb 0%, #9ca3af 100%);
        color: #374151;
    }
    .badge-bronze {
        background: linear-gradient(135deg, #fcd34d 0%, #d97706 100%);
        color: #78350f;
    }
    
    /* 分數顯示 */
    .score-display {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    .score-number {
        font-size: 4rem;
        font-weight: 800;
        line-height: 1;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    .score-label {
        font-size: 1rem;
        opacity: 0.9;
        margin-top: 8px;
    }
    .score-rank {
        font-size: 1.2rem;
        margin-top: 12px;
        padding: 8px 20px;
        background: rgba(255,255,255,0.2);
        border-radius: 20px;
        display: inline-block;
    }
    
    /* 統計卡片 - 遊戲化 */
    .stat-card {
        background: var(--game-card);
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        text-align: center;
        border: 2px solid transparent;
        transition: all 0.3s ease;
    }
    .stat-card:hover {
        border-color: var(--game-primary);
        transform: translateY(-4px);
        box-shadow: 0 12px 24px -8px rgba(0,0,0,0.2);
    }
    .stat-number { 
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .stat-label { 
        font-size: 0.9rem;
        color: var(--game-muted);
        margin-top: 8px;
        font-weight: 500;
    }
    
    /* 問題卡片 - 遊戲化 */
    .issue-card {
        background: var(--game-card);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
        border-left: 4px solid;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        transition: all 0.2s ease;
    }
    .issue-card:hover {
        transform: translateX(4px);
    }
    .issue-critical { border-left-color: var(--game-danger); background: linear-gradient(to right, rgba(239, 68, 68, 0.08), transparent); }
    .issue-high { border-left-color: var(--game-warning); background: linear-gradient(to right, rgba(245, 158, 11, 0.08), transparent); }
    .issue-medium { border-left-color: var(--game-info); background: linear-gradient(to right, rgba(59, 130, 246, 0.08), transparent); }
    .issue-low { border-left-color: var(--game-success); background: linear-gradient(to right, rgba(16, 185, 129, 0.08), transparent); }
    
    /* 按鈕樣式 - 遊戲化 */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5) !important;
    }
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    
    /* 次要按鈕 */
    .stButton > button[kind="secondary"] {
        background: var(--game-card) !important;
        color: var(--game-primary) !important;
        border: 2px solid var(--game-primary) !important;
        box-shadow: none !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background: var(--game-primary) !important;
        color: white !important;
    }
    
    /* 輸入框樣式 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: 12px !important;
        border: 2px solid var(--game-border) !important;
        transition: all 0.2s ease !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--game-primary) !important;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1) !important;
    }
    
    /* 展開面板 - 遊戲化 */
    div[data-testid="stExpander"] { 
        background: var(--game-card);
        border-radius: 16px !important;
        border: none !important;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        overflow: hidden;
    }
    div[data-testid="stExpander"] > div:first-child {
        border-radius: 16px !important;
    }
    
    /* 提示訊息樣式 - 高對比度 */
    .stAlert {
        border-radius: 12px !important;
        border: none !important;
    }
    
    /* 所有提示訊息強制高對比度 */
    .stAlert > div {
        border-radius: 12px !important;
    }
    
    /* 警告訊息 - 黃色背景深色文字 */
    .stAlert [data-baseweb="notification"][kind="warning"],
    .element-container .stAlert div[role="alert"][data-baseweb="notification"] {
        background-color: #fef3c7 !important;
        color: #92400e !important;
    }
    .stAlert [data-baseweb="notification"][kind="warning"] *,
    .stAlert [data-baseweb="notification"][kind="warning"] p,
    .stAlert [data-baseweb="notification"][kind="warning"] span,
    .stAlert [data-baseweb="notification"][kind="warning"] div {
        color: #92400e !important;
    }
    
    /* 成功訊息 - 綠色背景深色文字 */
    .stAlert [data-baseweb="notification"][kind="positive"],
    .stAlert [data-baseweb="notification"][kind="success"] {
        background-color: #d1fae5 !important;
        color: #065f46 !important;
    }
    .stAlert [data-baseweb="notification"][kind="positive"] *,
    .stAlert [data-baseweb="notification"][kind="positive"] p,
    .stAlert [data-baseweb="notification"][kind="positive"] span,
    .stAlert [data-baseweb="notification"][kind="positive"] div,
    .stAlert [data-baseweb="notification"][kind="success"] *,
    .stAlert [data-baseweb="notification"][kind="success"] p,
    .stAlert [data-baseweb="notification"][kind="success"] span,
    .stAlert [data-baseweb="notification"][kind="success"] div {
        color: #065f46 !important;
    }
    
    /* 錯誤訊息 - 紅色背景深色文字 */
    .stAlert [data-baseweb="notification"][kind="negative"],
    .stAlert [data-baseweb="notification"][kind="error"] {
        background-color: #fee2e2 !important;
        color: #991b1b !important;
    }
    .stAlert [data-baseweb="notification"][kind="negative"] *,
    .stAlert [data-baseweb="notification"][kind="negative"] p,
    .stAlert [data-baseweb="notification"][kind="negative"] span,
    .stAlert [data-baseweb="notification"][kind="negative"] div,
    .stAlert [data-baseweb="notification"][kind="error"] *,
    .stAlert [data-baseweb="notification"][kind="error"] p,
    .stAlert [data-baseweb="notification"][kind="error"] span,
    .stAlert [data-baseweb="notification"][kind="error"] div {
        color: #991b1b !important;
    }
    
    /* 資訊訊息 - 藍色背景深色文字 */
    .stAlert [data-baseweb="notification"][kind="info"] {
        background-color: #dbeafe !important;
        color: #1e40af !important;
    }
    .stAlert [data-baseweb="notification"][kind="info"] *,
    .stAlert [data-baseweb="notification"][kind="info"] p,
    .stAlert [data-baseweb="notification"][kind="info"] span,
    .stAlert [data-baseweb="notification"][kind="info"] div {
        color: #1e40af !important;
    }
    
    /* 通用備援 - 確保所有 notification 都有高對比 */
    div[data-testid="stAlert"] [data-baseweb="notification"] {
        background-color: #f0fdf4 !important;
    }
    div[data-testid="stAlert"] [data-baseweb="notification"] div,
    div[data-testid="stAlert"] [data-baseweb="notification"] p,
    div[data-testid="stAlert"] [data-baseweb="notification"] span {
        color: #166534 !important;
    }
    
    /* 分隔線 */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(to right, transparent, var(--game-border), transparent);
        margin: 24px 0;
    }
    
    /* 標籤頁樣式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--game-card);
        padding: 8px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        padding: 8px 16px !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
    }
    
    /* 動畫效果 */
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-pulse { animation: pulse 2s infinite; }
    .animate-slideIn { animation: slideIn 0.5s ease-out; }
    
    /* 成就解鎖動畫 */
    .achievement-unlock {
        animation: slideIn 0.5s ease-out, pulse 1s ease-in-out 0.5s;
    }
    
    /* 快速操作按鈕 */
    .quick-action {
        background: var(--game-card);
        border: 2px dashed var(--game-border);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .quick-action:hover {
        border-color: var(--game-primary);
        border-style: solid;
        background: linear-gradient(to bottom, rgba(79, 70, 229, 0.05), transparent);
    }
    .quick-action-icon {
        font-size: 2.5rem;
        margin-bottom: 12px;
    }
    .quick-action-text {
        font-size: 1rem;
        color: var(--game-text);
        font-weight: 500;
    }
    
    /* 隱藏 Streamlit 預設元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
"""


def get_score_gauge_html(score: int) -> str:
    """產生分數儀表 HTML - 遊戲化風格"""
    if score >= 90:
        color = "#fbbf24"
        status = "S級 完美"
        emoji = "👑"
    elif score >= 80:
        color = "#10b981"
        status = "A級 優秀"
        emoji = "🏆"
    elif score >= 70:
        color = "#3b82f6"
        status = "B級 良好"
        emoji = "⭐"
    elif score >= 60:
        color = "#f59e0b"
        status = "C級 及格"
        emoji = "📝"
    else:
        color = "#ef4444"
        status = "D級 待改善"
        emoji = "⚠️"
    
    return f"""
    <div style="text-align:center; padding:28px; 
                background: linear-gradient(135deg, {color}20 0%, {color}10 100%);
                border-radius:16px; border:2px solid {color};">
        <div style="font-size:1rem; color:{color}; margin-bottom:8px;">{emoji}</div>
        <div style="font-size:3.5rem; font-weight:700; color:{color}; 
                    line-height:1;">{score}</div>
        <div style="font-size:0.9rem; color:#6b7280; margin-top:8px;">審查分數</div>
        <div style="font-size:1rem; color:{color}; margin-top:8px;
                    font-weight:600;">{status}</div>
    </div>
    """


def get_issue_card_html(issue, index: int) -> str:
    """產生問題卡片 HTML - 日式簡約風格"""
    severity_color = issue.severity.color
    severity_label = issue.severity.label
    
    legal_html = ""
    if issue.legal_basis:
        legal_html = f"""
        <div style='font-size:0.75rem; color:#9B9B9B; margin-top:12px;
                    padding-top:12px; border-top:1px solid #E8E4DC;
                    letter-spacing:0.05em;'>
            法規依據：{issue.legal_basis}
        </div>
        """
    
    return f"""
    <div style="background:#FAFAF8; border-left:3px solid {severity_color}; padding:20px; 
                margin:12px 0; border-radius:0 4px 4px 0;
                box-shadow:0 2px 8px rgba(0,0,0,0.02);">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
            <span style="font-size:0.8rem; font-weight:500; color:{severity_color};
                        letter-spacing:0.1em;">{severity_label}</span>
            <span style="font-size:0.75rem; color:#9B9B9B; background:#F5F3EF; 
                        padding:4px 12px; border-radius:2px; letter-spacing:0.05em;">{issue.category}</span>
        </div>
        <div style="color:#3D3D3D; margin-bottom:12px; line-height:1.7;">{issue.content}</div>
        <div style="background:#F5F3EF; padding:14px; border-radius:4px;">
            <span style="color:#9B9B9B; font-size:0.8rem;">建議：</span>
            <span style="color:#3D3D3D; font-size:0.9rem;">{issue.suggestion}</span>
        </div>
        {legal_html}
    </div>
    """


def get_stat_card_html(value: str, label: str, color: str = "#3D3D3D") -> str:
    """產生統計卡片 HTML - 日式簡約風格"""
    return f"""
    <div class="stat-card">
        <div class="stat-number" style="color:{color};">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def get_empty_state_html() -> str:
    """產生空狀態提示 HTML - 日式簡約風格"""
    return """
    <div style="background:#FAFAF8; padding:60px 40px; border-radius:4px; text-align:center;
                border:1px solid #E8E4DC; min-height:400px;
                display:flex; flex-direction:column; justify-content:center; align-items:center;">
        <div style="font-size:3rem; margin-bottom:20px; opacity:0.6;">📋</div>
        <div style="font-size:1.1rem; color:#3D3D3D; font-weight:400; letter-spacing:0.1em;">
            準備就緒
        </div>
        <div style="color:#9B9B9B; margin-top:12px; font-size:0.9rem; letter-spacing:0.05em; line-height:1.8;">
            請在左側輸入規格書內容<br>或上傳 PDF 檔案
        </div>
    </div>
    """


def get_highlighted_content_html(html_content: str) -> str:
    """包裝高亮內容的容器 HTML - 日式簡約風格"""
    return f"""
    <div style="background:#FAFAF8; padding:24px; border-radius:4px; 
                height:400px; overflow-y:auto; line-height:2;
                border:1px solid #E8E4DC; font-size:0.95rem;">
        {html_content}
    </div>
    """
