# -*- coding: utf-8 -*-
import streamlit as st
from components import styles

def run():
    styles.apply()
    st.title("管理者用ページ (Admin Page)")
    st.write("ここではユーザー（選手、保護者、監督）の追加、編集、削除など、アプリケーション全体の管理を行います。")