# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Dict, Any, List
import streamlit as st

# --- データ永続化層 (JSON) ---
DATA_DIR = Path("data")
SKILLS_FILE = DATA_DIR / "skills.json"

def _load_all_stats() -> Dict[str, Any]:
    """JSONファイルからすべてのスキルデータを読み込む。"""
    if not SKILLS_FILE.exists():
        return {}
    with open(SKILLS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

def _save_all_stats(data: Dict[str, Any]):
    """すべてのスキルデータをJSONファイルに保存する。"""
    DATA_DIR.mkdir(exist_ok=True)
    with open(SKILLS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_player_stats(player_id: str) -> Dict[str, int]:
    """特定の選手のスキル評価データを取得する。"""
    all_stats = _load_all_stats()
    return all_stats.get(player_id, {})

def save_player_stats(player_id: str, stats: Dict[str, int]):
    """特定の選手のスキル評価データを保存する。"""
    all_stats = _load_all_stats()
    all_stats[player_id] = stats
    _save_all_stats(all_stats)

# --- ランクと課題管理 ---

MASTER_TASKS: Dict[str, List[str]] = {
    "10級": ["大きな声で挨拶ができる", "準備と片付けを率先して行う", "全力疾走を意識する"],
    "9級": ["正しいフォームでキャッチボールができる", "ゴロの基本姿勢を理解している", "バットの芯で捉えることを意識している"],
    "8級": ["内外角の打ち分けを試みる", "カットプレーの意味を理解している", "次の塁を狙う走塁意識がある"],
    # ... 上の級の課題を続ける
}

def get_tasks_for_rank(rank: str) -> List[str]:
    """指定されたランクの課題リストを取得する。"""
    return MASTER_TASKS.get(rank, [])

def get_player_progress(player_id: str) -> Dict[str, List[str]]:
    """選手の課題達成状況を取得する。"""
    if "player_progress" not in st.session_state:
        st.session_state.player_progress = {}
    return st.session_state.player_progress.get(player_id, {})

def update_player_progress(player_id: str, rank: str, task: str, completed: bool):
    """選手の課題達成状況を更新する。"""
    if "player_progress" not in st.session_state:
        st.session_state.player_progress = {}
    if player_id not in st.session_state.player_progress:
        st.session_state.player_progress[player_id] = {}
    
    progress = st.session_state.player_progress[player_id]
    if rank not in progress:
        progress[rank] = []
        
    if completed and task not in progress[rank]:
        progress[rank].append(task)
    elif not completed and task in progress[rank]:
        progress[rank].remove(task)
    
    # st.session_stateの更新を確実に反映させる
    st.session_state.player_progress = st.session_state.player_progress

def approve_rank_up(player_id: str):
    """選手を次のランクに昇格させ、通知フラグを立てる。"""
    if "players" not in st.session_state or player_id not in st.session_state.players:
        return
        
    player_data = st.session_state.players[player_id]
    current_rank_str = player_data.get("rank", "10級")
    
    try:
        current_rank_num = int(current_rank_str.replace("級", ""))
        if current_rank_num > 1:
            next_rank_num = current_rank_num - 1
            new_rank = f"{next_rank_num}級"
            
            # ランクを更新
            st.session_state.players[player_id]["rank"] = new_rank
            # 通知フラグを設定
            st.session_state.players[player_id]["pending_notification"] = True
            
            # 課題の進捗をリセット（任意）
            if player_id in st.session_state.get("player_progress", {}):
                st.session_state.player_progress.pop(player_id, None)

            # st.session_stateの更新を確実に反映させる
            st.session_state.players = st.session_state.players
            return True, new_rank
        else:
            # 1級が最高ランクの場合
            return False, current_rank_str
            
    except (ValueError, TypeError):
        return False, current_rank_str

# --- おすすめ練習機能 ---
RECOMMENDATIONS: Dict[str, Dict[str, str]] = {
    "10級": {
        "practice_name": "片手ティーバッティング",
        "point": "脇をしめて、ボールをよく見て振ろう。",
        "video_title": "【10級】基本のスイング動画",
        "url": "https://example.com/video10"
    },
    "9級": {
        "practice_name": "壁当てキャッチ",
        "point": "グローブの正面でボールを捕ることを意識しよう。",
        "video_title": "【9級】捕球の基本",
        "url": "https://example.com/video9"
    },
    "8級": {
        "practice_name": "緩いボールでのバッティング練習",
        "point": "しっかり踏み込んで、体の回転で打つ練習。",
        "video_title": "【8級】下半身を使ったバッティング",
        "url": "https://example.com/video8"
    },
    "7級": {
        "practice_name": "ショートバウンド捕球",
        "point": "体の正面に入って、下からグローブを出す。",
        "video_title": "【7級】内野守備のコツ",
        "url": "https://example.com/video7"
    },
    "6級": {
        "practice_name": "流し打ち練習",
        "point": "逆方向に打つ意識で、ボールを引きつけて打とう。",
        "video_title": "【6級】流し打ちの極意",
        "url": "https://example.com/video6"
    },
    "5級": {
        "practice_name": "ケースバッティング",
        "point": "ランナーのいる場面を想定して、どこに打つべきか考えよう。",
        "video_title": "【5級】状況判断力を磨く",
        "url": "https://example.com/video5"
    },
    "4級": {
        "practice_name": "変化球打ち",
        "point": "ボールの軌道を最後まで見て、タイミングを合わせる。",
        "video_title": "【4級】変化球への対応",
        "url": "https://example.com/video4"
    },
    "3級": {
        "practice_name": "連携プレーの確認",
        "point": "カットプレー、中継プレーでの自分の役割を理解しよう。",
        "video_title": "【3級】チームディフェンス",
        "url": "https://example.com/video3"
    },
    "2級": {
        "practice_name": "配球読み",
        "point": "相手ピッチャーの癖やカウントごとの傾向を分析しよう。",
        "video_title": "【2級】キャッチャーのリード術",
        "url": "https://example.com/video2"
    },
    "1級": {
        "practice_name": "メンタルトレーニング",
        "point": "プレッシャーのかかる場面でも、自分のプレーをするための心の持ち方。",
        "video_title": "【1級】勝者のメンタリティ",
        "url": "https://example.com/video1"
    }
}

def get_recommendations(rank: str) -> Dict[str, str]:
    """
    指定されたランクのおすすめ練習メニューを返す
    """
    return RECOMMENDATIONS.get(rank, RECOMMENDATIONS["10級"]) # デフォルトは10級
