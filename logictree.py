import streamlit as st
from graphviz import Digraph
import uuid

st.set_page_config(layout="wide")

# -----------------------------
# 🎨 미니멀 UI + 입력계열 연보라 강조
# -----------------------------
st.markdown("""
<style>
html, body {
    background-color: white !important;
    color: black !important;
}

/* 사이드바 제거 */
section[data-testid="stSidebar"] {
    display: none;
}

/* 버튼 스타일 */
button {
    background-color: black !important;
    color: white !important;
    border-radius: 4px;
}

/* 텍스트 입력, 텍스트 영역 */
input, textarea {
    background-color: #ACD1B0 !important;
}

/* selectbox 전체 */
div[data-baseweb="select"] > div {
    background-color: #ACD1B0 !important;
}

/* slider 배경 */
.stSlider > div {
    background-color: white !important;
}
</style>
""", unsafe_allow_html=True)

st.title("Logic Tree Builder🌲")

# -----------------------------
# 세션 상태 초기화
# -----------------------------
if "nodes" not in st.session_state:
    st.session_state.nodes = {}

if "edges" not in st.session_state:
    st.session_state.edges = []

# -----------------------------
# 중요도 → 색상 매핑
# -----------------------------
def get_color(importance):
    colors = {
        1: "#61A467",
        2: "#458F5A",
        3: "#3B7844",
        4: "#2B5A3A",
        5: "#1C3724"
    }
    return colors.get(importance, "#999999")

# -----------------------------
# 🔄 전체 초기화 버튼 (상단)
# -----------------------------
if st.button("🔄 트리 전체 초기화"):
    st.session_state.nodes = {}
    st.session_state.edges = []
    st.rerun()

# -----------------------------
# 1️⃣ 루트 문제 입력
# -----------------------------
root_problem = st.text_input("핵심 문제를 입력하세요")

if root_problem and "root" not in st.session_state.nodes:
    st.session_state.nodes["root"] = {
        "label": root_problem,
        "importance": 5
    }

# -----------------------------
# 2️⃣ 노드 추가 + 삭제
# -----------------------------
if "root" in st.session_state.nodes:

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("노드 추가")

        parent_node = st.selectbox(
            "부모 노드",
            list(st.session_state.nodes.keys()),
            format_func=lambda x: st.session_state.nodes[x]["label"]
        )

        new_label = st.text_input("원인 입력")
        importance = st.slider("중요도", 1, 5, 3)

        if st.button("추가"):
            if new_label:
                new_id = str(uuid.uuid4())
                st.session_state.nodes[new_id] = {
                    "label": new_label,
                    "importance": importance
                }
                st.session_state.edges.append((parent_node, new_id))

        st.divider()

        # -----------------------------
        # 🗑 노드 삭제 기능
        # -----------------------------
        st.subheader("노드 삭제")

        deletable_nodes = [
            node_id for node_id in st.session_state.nodes.keys()
            if node_id != "root"
        ]

        if deletable_nodes:
            delete_node = st.selectbox(
                "삭제할 노드 선택",
                deletable_nodes,
                format_func=lambda x: st.session_state.nodes[x]["label"]
            )

            if st.button("삭제"):
                to_delete = {delete_node}

                # 자식 노드까지 재귀 삭제
                changed = True
                while changed:
                    changed = False
                    for parent, child in list(st.session_state.edges):
                        if parent in to_delete and child not in to_delete:
                            to_delete.add(child)
                            changed = True

                for node in to_delete:
                    st.session_state.nodes.pop(node, None)

                st.session_state.edges = [
                    (p, c) for p, c in st.session_state.edges
                    if p not in to_delete and c not in to_delete
                ]

    # -----------------------------
    # 🌳 트리 시각화
    # -----------------------------
    dot = Digraph()

    for node_id, data in st.session_state.nodes.items():
        color = get_color(data["importance"])
        fontcolor = "white" 

        dot.node(
            node_id,
            data["label"],
            shape = 'box',
            style="rounded,filled",
            fillcolor=color,
            fontcolor=fontcolor
        )

    for parent, child in st.session_state.edges:
        dot.edge(parent, child)

    with col2:
        st.graphviz_chart(dot)






