# -*- coding: utf-8 -*-
import streamlit as st
import importlib.util
from pathlib import Path

# --- 設定 ---
st.set_page_config(layout="wide")
PAGES_DIR = Path("views")
ROLES = {
    "選手": "1_player_page.py",
    "保護者": "2_parent_page.py",
    "監督": "3_coach_page.py",
}

# --- 共通関数 ---
def load_module(path: Path):
    """指定されたパスからモジュールを動的に読み込む"""
    spec = importlib.util.spec_from_file_location(path.stem, str(path))
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    return None

def initialize_session_state():
    """セッションステートの初期化"""
    if "is_logged_in" not in st.session_state:
        st.session_state.is_logged_in = False
        st.session_state.user_name = None
        st.session_state.user_role = None
        st.session_state.is_first_login = None
        st.session_state.user_id = None

def seed_dummy_data():
    """アプリケーションのデモ用にダミーの選手・日誌データを生成する"""
    if not st.session_state.get("players"):
        st.session_state.players = {
            "player_1": {"id": "player_1", "name": "悠太", "role": "選手", "rank": "8級", "age": "小学5年生"},
            "player_2": {"id": "player_2", "name": "健太", "role": "選手", "rank": "10級", "age": "小学3年生"},
            "player_3": {"id": "player_3", "name": "翔太", "role": "選手", "rank": "9級", "age": "小学4年生"},
        }
    
    if not st.session_state.get("diaries"):
        st.session_state.diaries = {
            "player_1": [
                {
                    "text": "今日はピッチング練習をした。コントロールが少し良くなった気がする。",
                    "time": "2026-01-11 19:00:00",
                    "ai_fb": "コントロールが良くなっているのは素晴らしい！軸足を意識するともっと安定するよ。",
                }
            ],
            "player_2": [
                {
                    "text": "初めて試合に出た！緊張したけど、楽しかった。",
                    "time": "2026-01-10 17:30:00",
                    "ai_fb": "初試合お疲れ様！緊張の中で楽しめたのは一番の収穫だね。",
                },
                {
                    "text": "今日は守備練習でゴロをたくさん捕った。",
                    "time": "2026-01-09 18:00:00",
                    "ai_fb": "ナイス練習！ゴロを捕るときは、ボールから最後まで目を離さないようにしよう。",
                }
            ],
             "player_3": [
                {
                    "text": "ティーバッティングで芯に当たるようになってきた。",
                    "time": "2026-01-11 18:30:00",
                    "ai_fb": "良い感触だね！次は、少しだけステップを速くしてみよう。",
                }
            ],
        }

# --- UIコンポーネント ---
def show_login_form():
    """ログインフォームを表示する"""
    st.title("⚾ 野球チームアプリ ログイン")
    with st.form("login_form"):
        name = st.text_input("あなたの名前")
        role = st.selectbox("あなたの役割", list(ROLES.keys()))
        submitted = st.form_submit_button("ログイン")

        if submitted:
            if not name:
                st.error("名前を入力してください。")
            else:
                st.session_state.is_logged_in = True
                st.session_state.user_name = name
                st.session_state.user_role = role
                st.session_state.is_first_login = True 
                # 簡単なユニークIDを生成
                st.session_state.user_id = f"{role}_{name}".lower()
                st.rerun()

def show_main_app():
    """ログイン後のメインアプリケーションを表示する"""
    role = st.session_state.user_role
    name = st.session_state.user_name

    st.sidebar.header(f"ようこそ、{name}さん")
    st.sidebar.write(f"**役割:** {role}")
    if st.sidebar.button("ログアウト"):
        # セッションステートをクリアして再実行
        for key in st.session_state.keys():
            del st.session_state[key]
        st.rerun()
    st.sidebar.divider()

    page_file = ROLES.get(role)
    if page_file:
        page_path = PAGES_DIR / page_file
        if page_path.exists():
            module = load_module(page_path)
            if hasattr(module, "run"):
                module.run()
            else:
                st.error(f"エラー: {page_file}に 'run()' 関数がありません。")
        else:
            st.error(f"エラー: ページファイルが見つかりません: {page_path}")
    else:
        st.error("選択された役割に対応するページが見つかりません。")

# --- メイン実行部 ---
def main():
    """アプリケーションのメイン実行関数"""
    initialize_session_state()
    seed_dummy_data() # ダミーデータを初期化
    
    if not st.session_state.is_logged_in:
        show_login_form()
    else:
        show_main_app()

if __name__ == '__main__':
    main()