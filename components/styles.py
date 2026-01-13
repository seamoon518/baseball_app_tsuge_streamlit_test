# -*- coding: utf-8 -*-
import streamlit as st
from typing import Final

# この変数がモジュールレベルに定義されている必要があります
CSS: Final[str] = """
<style>
:root {
    --primary-color: #2e7d32; /* メインの緑色 */
    --secondary-color: #8d6e63; /* サブの茶色 */
    --background-color: #f5f5f5; /* 背景色 */
    --text-color: #333; /* 基本テキスト色 */
}
body {
    background-color: var(--background-color);
    color: var(--text-color);
}
.app-header {
    background: linear-gradient(90deg, var(--primary-color), #1b5e20);
    padding: 12px;
    border-radius: 6px;
    color: white;
}
.card {
    border: 1px solid #ddd;
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 8px;
    background: white;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
/* Streamlitのサイドバーのスタイル調整 */
.css-1d391kg {
    background-color: #ffffff;
}
</style>
"""

def apply():
    """アプリ全体にカスタムCSSを適用する関数"""
    st.markdown(CSS, unsafe_allow_html=True)