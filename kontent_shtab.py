import streamlit as st
from datetime import datetime
import json
import os

st.set_page_config(page_title="Контент-штаб | Тётя с планшетом", layout="wide")

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return {
            "blocks": [
                {"id": 1, "name": "БЛОК 1: Базовая финансовая оптика", "posts_total": 5, "done": 0},
                {"id": 2, "name": "БЛОК 2: Юнит-экономика и маржа", "posts_total": 6, "done": 0},
                {"id": 3, "name": "БЛОК 3: Точка безубыточности и запас прочности", "posts_total": 5, "done": 0},
                {"id": 4, "name": "БЛОК 4: Оборачиваемость и денежный цикл", "posts_total": 5, "done": 0},
                {"id": 5, "name": "БЛОК 5: Кассовые разрывы и ликвидность", "posts_total": 6, "done": 0},
                {"id": 6, "name": "БЛОК 6: Управленческий учёт и решения собственника", "posts_total": 7, "done": 0},
                {"id": 7, "name": "БЛОК 7: Связка финансов и отделов", "posts_total": 5, "done": 0},
                {"id": 8, "name": "БЛОК 8: Финансовый анализ бизнеса", "posts_total": 7, "done": 0},
                {"id": 9, "name": "БЛОК 9: Бизнес-план и стартапы", "posts_total": 6, "done": 0},
                {"id": 10, "name": "БЛОК 10: Личная финансовая грамотность", "posts_total": 6, "done": 0},
                {"id": 11, "name": "БЛОК 11: Как всё связать в мышление", "posts_total": 5, "done": 0},
            ],
            "posts": [],
            "images": []
        }

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

data = load_data()

if "blocks" not in st.session_state:
    st.session_state.blocks = data["blocks"]
if "posts" not in st.session_state:
    st.session_state.posts = data["posts"]
if "images" not in st.session_state:
    st.session_state.images = data["images"]

def save_all():
    data_to_save = {
        "blocks": st.session_state.blocks,
        "posts": st.session_state.posts,
        "images": st.session_state.images
    }
    save_data(data_to_save)

# ==================== ФУНКЦИИ ====================

def add_posts_from_text(text, default_topic):
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    new_count = 0
    for part in parts:
        new_post = {
            "id": max([p["id"] for p in st.session_state.posts] or [0]) + 1,
            "text": part[:400] + "..." if len(part) > 400 else part,
            "full_text": part,
            "topic": default_topic,
            "status": "Черновик",
            "date_added": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "rubric": ""
        }
        st.session_state.posts.append(new_post)
        new_count += 1
    save_all()
    return new_count

def update_progress():
    for block in st.session_state.blocks:
        done = sum(1 for p in st.session_state.posts 
                   if p.get("topic") == block["name"] and p.get("status") == "Опубликовано")
        block["done"] = done

# ==================== ИНТЕРФЕЙС ====================

st.title("Контент-штаб | Тётя с планшетом")
st.caption("Онлайн-версия • Данные сохраняются автоматически")

tab1, tab2, tab3 = st.tabs(["Посты", "План тем", "Банк картинок"])

with tab1:
    st.subheader("Импорт постов из чата")

    batch_text = st.text_area("Вставь пачку постов", height=180)

    col1, col2 = st.columns([2, 1])
    with col1:
        default_topic = st.selectbox("Тема по умолчанию", 
                                     [b["name"] for b in st.session_state.blocks])
    with col2:
        if st.button("Загрузить пачку", type="primary"):
            if batch_text.strip():
                count = add_posts_from_text(batch_text, default_topic)
                st.success(f"Добавлено {count} постов!")
                st.rerun()

    st.divider()
    st.subheader("Все посты")

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        filter_topic = st.selectbox("Тема", ["Все"] + [b["name"] for b in st.session_state.blocks])
    with col_f2:
        filter_status = st.selectbox("Статус", ["Все", "Черновик", "На доработке", "Опубликовано", "В архив"])
    with col_f3:
        search = st.text_input("Поиск")

    filtered = st.session_state.posts
    if filter_topic != "Все":
        filtered = [p for p in filtered if p.get("topic") == filter_topic]
    if filter_status != "Все":
        filtered = [p for p in filtered if p.get("status") == filter_status]
    if search:
        filtered = [p for p in filtered if search.lower() in p.get("full_text", "").lower()]

    for post in filtered:
        with st.container(border=True):
            cols = st.columns([5, 2, 2])
            with cols[0]:
                st.markdown(f"**{post.get('text', '')}**")
                st.caption(f"{post.get('topic', '')} • {post.get('date_added', '')}")
            with cols[1]:
                new_status = st.selectbox(
                    "Статус",
                    ["Черновик", "На доработке", "Опубликовано", "В архив"],
                    index=["Черновик", "На доработке", "Опубликовано", "В архив"].index(post.get("status", "Черновик")),
                    key=f"status_{post['id']}"
                )
                if new_status != post.get("status"):
                    post["status"] = new_status
                    save_all()
                    st.rerun()
            with cols[2]:
                if st.button("Удалить", key=f"del_{post['id']}"):
                    st.session_state.posts = [p for p in st.session_state.posts if p["id"] != post["id"]]
                    save_all()
                    st.rerun()

with tab2:
    st.subheader("План канала")
    update_progress()

    for block in st.session_state.blocks:
        progress = block["done"] / block["posts_total"] if block["posts_total"] > 0 else 0
        st.progress(progress, text=f"{block['name']} — {block['done']}/{block['posts_total']}")

    st.divider()
    new_topic = st.text_input("Добавить новую тему")
    if st.button("Добавить"):
        if new_topic.strip():
            new_id = max([b["id"] for b in st.session_state.blocks]) + 1
            st.session_state.blocks.append({
                "id": new_id,
                "name": new_topic.strip(),
                "posts_total": 0,
                "done": 0
            })
            save_all()
            st.success("Тема добавлена")
            st.rerun()

with tab3:
    st.subheader("Банк картинок")

    uploaded = st.file_uploader("Загрузи картинку", type=["png", "jpg", "jpeg"])
    img_cat = st.selectbox("Категория", ["Опубликовано", "На доработке", "Заготовки", "Идеи"])

    if uploaded and st.button("Сохранить картинку"):
        st.session_state.images.append({
            "name": uploaded.name,
            "category": img_cat,
            "date": datetime.now().strftime("%Y-%m-%d")
        })
        save_all()
        st.success("Картинка добавлена!")

    st.divider()
    if st.session_state.images:
        for img in st.session_state.images:
            st.write(f"**{img['name']}** | {img['category']} | {img['date']}")
    else:
        st.info("Пока нет картинок")

st.sidebar.header("Информация")
st.sidebar.write(f"Всего постов: **{len(st.session_state.posts)}**")
