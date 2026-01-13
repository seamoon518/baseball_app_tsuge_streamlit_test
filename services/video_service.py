# -*- coding: utf-8 -*-
from typing import List, Dict
import streamlit as st

# ダミーの動画データ。キーはランク。
VIDEOS: Dict[str, List[str]] = {
    f"ランク{i}": [f"https://youtu.be/dummy_{i}_1", f"https://youtu.be/dummy_{i}_2"]
    for i in range(1, 11)
}

def get_videos_by_rank(rank: str) -> List[str]:
    """
    指定されたランクに対応するおすすめ動画URLのリストを返します。
    """
    if 'video_master' not in st.session_state:
        st.session_state['video_master'] = VIDEOS
        
    # ランクに完全一致する動画がない場合は、デフォルトの動画リストを返す
    return st.session_state['video_master'].get(rank, VIDEOS.get("ランク1", []))