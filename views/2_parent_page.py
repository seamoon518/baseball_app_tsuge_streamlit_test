# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from components import styles
from services import skill_service

def setup_first_login(parent_name):
    """初回ログイン時の子ども選択画面"""
    st.header(f"ようこそ、{parent_name}さん！")
    st.subheader("あなたのお子様を登録してください")

    # 登録済みの選手リストを取得
    players = st.session_state.get("players", {})
    
    if not players:
        st.warning("現在、選手が一人も登録されていません。先に選手がログイン・登録を完了する必要があります。")
        # 初回ログインフラグは維持したまま終了
        return

    player_options = {pid: pdata.get("name", "名称未設定") for pid, pdata in players.items()}

    with st.form("child_selection"):
        selected_child_id = st.selectbox(
            "リストからお子様を選択してください",
            options=list(player_options.keys()),
            format_func=lambda pid: player_options[pid]
        )
        submitted = st.form_submit_button("この選手を登録する")

        if submitted:
            user_id = st.session_state.user_id

            # 親の情報を保存
            if "parents" not in st.session_state:
                st.session_state.parents = {}
            
            st.session_state.parents[user_id] = {
                "id": user_id,
                "name": parent_name,
                "role": "保護者",
                "child_id": selected_child_id
            }

            st.session_state.is_first_login = False
            st.success(f"{player_options[selected_child_id]}さんをあなたのお子様として登録しました。")
            st.rerun()

def run():
    """保護者向けページのUIを構築・表示する"""
    styles.apply()
    
    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")

    # 親データと初回ログインのチェック
    parent_data = st.session_state.get("parents", {}).get(user_id)
    if st.session_state.get("is_first_login") or not parent_data:
        setup_first_login(user_name)
        return

    st.title("保護者用ページ")
    
    child_id = parent_data.get("child_id")
    child_data = st.session_state.get("players", {}).get(child_id)

    if not child_data:
        st.error("お子様の情報が見つかりません。管理者にお問い合わせください。")
        return

    st.header(f"お子様 ({child_data.get('name', '')}) の活動記録")

    # スキル評価
    st.subheader("現在のスキル評価")
    stats = skill_service.get_player_stats(child_id)
    if not stats:
        st.info("まだスキル評価データがありません。")
    else:
        df = pd.DataFrame(list(stats.items()), columns=["スキル", "評価値"])
        st.bar_chart(df.set_index("スキル"))

    # 練習日誌
    st.subheader("練習日誌")
    diaries = st.session_state.get("diaries", {}).get(child_id, [])
    if not diaries:
        st.info("まだ日誌の記録がありません。")
    else:
        for entry in diaries: # reversedを削除し、最新のものが上に来るように
            st.markdown(f"**{entry['time']}**")
            st.text(entry['text'])
            
            if entry.get("ai_fb"):
                with st.expander("🤖 AIコーチからのアドバイス"):
                    st.info(entry.get("ai_fb"))

            if entry.get("comments"):
                st.warning(f"└ 監督からのコメント: {entry.get('comments')}")
            st.divider()
