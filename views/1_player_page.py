# -*- coding: utf-8 -*-
import streamlit as st
import components.styles as styles
from services import ai_service
from services.skill_service import get_tasks_for_rank, get_recommendations
import datetime

def setup_first_login(player_name):
    """初回ログイン時のプロフィール設定画面"""
    st.header(f"ようこそ、{player_name}さん！")
    st.subheader("最初にプロフィールを登録しよう")

    with st.form("profile_setup"):
        age = st.selectbox("あなたの年齢（学年）を教えてください", 
                         ["未選択", "小学1年生", "小学2年生", "小学3年生", "小学4年生", "小学5年生", "小学6年生", "中学生以上"])
        st.write("---")
        st.write("現在のあなたの実力について教えてください。これが最初のランクを決めるよ！")
        q1 = st.radio("打撃は得意？", ["未選択", "苦手", "普通", "得意"])
        q2 = st.radio("守備は得意？", ["未選択", "苦手", "普通", "得意"])
        
        submitted = st.form_submit_button("登録して始める")
        if submitted:
            if q1 == "未選択" or q2 == "未選択" or age == "未選択":
                st.error("すべての項目に回答してください。")
            else:
                # ランク計算
                score = (["未選択", "苦手", "普通", "得意"].index(q1) - 1) + \
                        (["未選択", "苦手", "普通", "得意"].index(q2) - 1)
                initial_rank = "10級"
                if score >= 4:
                    initial_rank = "8級"
                elif score >= 2:
                    initial_rank = "9級"

                # セッションに選手情報を保存
                user_id = st.session_state.user_id
                if "players" not in st.session_state:
                    st.session_state.players = {}
                
                st.session_state.players[user_id] = {
                    "id": user_id,
                    "name": player_name,
                    "role": "選手",
                    "age": age,
                    "rank": initial_rank,
                    "pending_notification": False
                }
                
                # 初回ログインフラグをOFFに
                st.session_state.is_first_login = False
                st.success(f"登録ありがとう！君は【{initial_rank}】からスタートだ！")
                st.rerun()

def run():
    """選手向けページのUIを構築・表示する"""
    styles.apply()
    
    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")

    # 選手データと初回ログインのチェック
    player_data = st.session_state.get("players", {}).get(user_id)
    if st.session_state.get("is_first_login") or not player_data:
        setup_first_login(user_name)
        return

    # --- ランクアップ通知 ---
    if player_data.get("pending_notification"):
        st.balloons()
        st.success(f"おめでとう！監督から承認されて【{player_data.get('rank', '新しい級')}】にランクアップしたよ！")
        st.session_state.players[user_id]["pending_notification"] = False

    st.title(f"{user_name}選手のページ")

    # --- メインコンテンツ (日誌入力など) ---
    st.header(f"現在のランク: {player_data.get('rank', 'N/A')}")
    st.subheader("練習日誌")
    
    recommendation = get_recommendations(player_data.get("rank", "10級"))
    with st.container(border=True):
        st.markdown("#### **今日のおすすめ練習**")
        st.markdown(f"**練習メニュー:** {recommendation['practice_name']}")
        st.markdown(f"**ポイント:** {recommendation['point']}")
        st.link_button(f"参考動画を見る: {recommendation['video_title']}", recommendation['url'])

    diary_text = st.text_area(
        "今日の練習内容や気づいたことを記録しましょう。",
        height=150,
        placeholder="おすすめ練習はやってみた？ よかった点や、うまくできなかった点などを書いてみよう！"
    )

    if st.button("日誌を保存"):
        if diary_text:
            with st.spinner("AIコーチが確認中..."):
                current_rank = player_data.get("rank", "10級")
                next_tasks = get_tasks_for_rank(current_rank)
                ai_fb = ai_service.get_ai_feedback(diary_text, current_rank, next_tasks)
                
                diaries = st.session_state.setdefault("diaries", {})
                new_entry = {
                    "text": diary_text,
                    "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "ai_fb": ai_fb,
                }
                diaries.setdefault(user_id, []).insert(0, new_entry)
            
            st.success("日誌を保存しました！AIコーチからのアドバイスも確認してみよう。")
            st.rerun()
        else:
            st.warning("日誌が入力されていません。")

    # 過去の日誌表示
    st.subheader("過去の日誌")
    player_diaries = st.session_state.get("diaries", {}).get(user_id, [])
    if player_diaries:
        for entry in player_diaries:
            st.markdown(f"**{entry['time']}**")
            st.text(entry['text'])
            
            if entry.get("ai_fb"):
                st.info(entry.get("ai_fb"))
            
            if entry.get("comments"):
                for comment in entry["comments"]:
                    st.warning(f"└ 監督からのコメント: {comment}")
            st.divider()
    else:
        st.info("まだ日誌はありません。")