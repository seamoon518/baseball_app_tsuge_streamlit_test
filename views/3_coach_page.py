# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from components import styles
from services import skill_service, ai_service

def setup_first_login(coach_name):
    """初回ログイン時のダミーセットアップ"""
    user_id = st.session_state.user_id
    
    if "coaches" not in st.session_state:
        st.session_state.coaches = {}
    
    st.session_state.coaches[user_id] = {
        "id": user_id,
        "name": coach_name,
        "role": "監督"
    }
    
    st.session_state.is_first_login = False
    st.rerun()

def run():
    """監督向けページのUIを構築・表示する"""
    styles.apply()
    
    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")

    # 初回ログインのハンドリング
    if st.session_state.get("is_first_login"):
        setup_first_login(user_name)
        return

    st.title("監督・コーチ用ページ")

    players = st.session_state.get("players", {})
    if not players:
        st.info("管理対象の選手が登録されていません。選手がログインし、プロフィール登録を完了すると表示されます。")
        return

    player_names = {pid: pdata.get("name", pid) for pid, pdata in players.items()}
    selected_pid = st.selectbox(
        "確認したい選手を選択してください",
        options=list(player_names.keys()),
        format_func=lambda pid: f"{player_names.get(pid, '不明')} ({players.get(pid, {}).get('rank', 'N/A')})"
    )

    if not selected_pid:
        return

    selected_player = players[selected_pid]
    st.header(f"{selected_player.get('name', '')}選手の詳細データ")

    tab1, tab2, tab3 = st.tabs(["スキル評価", "ランクアップ課題", "練習日誌"])

    with tab2:
        st.subheader("ランクアップ課題")
        current_rank = selected_player.get("rank", "10級")
        tasks = skill_service.get_tasks_for_rank(current_rank)
        
        if not tasks:
            st.info(f"【{current_rank}】に設定された課題はありません。")
        else:
            st.write(f"**現在のランク: {current_rank}**")
            
            progress = skill_service.get_player_progress(selected_pid).get(current_rank, [])
            all_tasks_done = all(task in progress for task in tasks)

            for task in tasks:
                # チェックボックスの状態を変更するときのコールバックで状態を更新
                def on_change(p_id=selected_pid, r=current_rank, t=task):
                    is_checked = st.session_state[f"task_{p_id}_{r}_{t}"]
                    skill_service.update_player_progress(p_id, r, t, is_checked)

                st.checkbox(
                    task, 
                    value=(task in progress), 
                    key=f"task_{selected_pid}_{current_rank}_{task}",
                    on_change=on_change
                )
            
            st.divider()
            
            if st.button("🎉 このランクの達成を承認する", disabled=not all_tasks_done):
                success, new_rank = skill_service.approve_rank_up(selected_pid)
                if success:
                    st.success(f"{selected_player.get('name', '')}選手が【{new_rank}】にランクアップしました！")
                    st.rerun()
                else:
                    st.warning("これ以上ランクアップできません。")
    
    with tab3:
        st.subheader("練習日誌とコメント")
        diaries = st.session_state.get("diaries", {}).get(selected_pid, [])
        if not diaries:
            st.info("この選手はまだ日誌を記録していません。")
        else:
            for i, entry in enumerate(diaries):
                st.markdown(f"**{entry['time']}**")
                st.text(f"内容: {entry['text']}")
                
                if entry.get("ai_fb"):
                    st.info(f"🤖 AIからのFB: {entry['ai_fb']}")
                
                if entry.get("comments"):
                    for comment in entry["comments"]:
                        st.success(f"└ あなたからのコメント: {comment}")

                comment_key = f"comment_{selected_pid}_{i}"
                comment = st.text_input("コメントを記入", key=comment_key, placeholder="選手へのフィードバックを記入...")
                if st.button("コメントを送信", key=f"btn_{comment_key}"):
                    if comment:
                        entry_ref = st.session_state["diaries"][selected_pid][i]
                        entry_ref.setdefault("comments", []).append(comment)
                        st.success("コメントを送信しました。")
                        st.rerun()
                st.divider()
                
    with tab1:
        st.subheader("スキル評価 (未実装)")
        st.info("この機能は現在開発中です。")
