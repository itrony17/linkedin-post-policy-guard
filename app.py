import streamlit as st
import sqlite3
import datetime
import re

# Page configuration
st.set_page_config(page_title="LinkedIn Post Policy Guard", page_icon="🛡️", layout="centered")

# Built-in SQLite database connection
conn = sqlite3.connect("trash_bin.db", check_same_thread=False)
c = conn.cursor()

# 1. Table for storing blocked posts (Trash Bin)
c.execute('''
    CREATE TABLE IF NOT EXISTS trash_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        content TEXT,
        reason TEXT
    )
''')

# 2. Table for storing custom banned words
c.execute('''
    CREATE TABLE IF NOT EXISTS custom_keywords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keyword TEXT UNIQUE
    )
''')
conn.commit()

# Default banned keywords (populated if the table is empty)
default_words = [
    "earn $1000 daily", "guaranteed income", "click this link now", 
    "buy followers", "crypto giveaway", "100% free money", 
    "lottery winner", "hack account", "scam", "fraud"
]
c.execute("SELECT COUNT(*) FROM custom_keywords")
if c.fetchone()[0] == 0:
    for w in default_words:
        c.execute("INSERT OR IGNORE INTO custom_keywords (keyword) VALUES (?)", (w.lower(),))
    conn.commit()

# Fetch all banned keywords from the database
def get_banned_keywords():
    c.execute("SELECT id, keyword FROM custom_keywords ORDER BY id DESC")
    return c.fetchall()

# Custom rule-based policy verification function
def check_linkedin_policy(text):
    text_lower = text.lower()
    
    # 1. Check against custom and default banned keywords
    keywords_list = get_banned_keywords()
    for _, word in keywords_list:
        if re.search(rf'\b{re.escape(word)}\b', text_lower) or word in text_lower:
            return False, f"Restricted keyword/phrase detected: '{word}'"

    # 2. Check for excessive external links (spam indicator)
    links = re.findall(r'http[s]?://\S+', text_lower)
    if len(links) > 3:
        return False, "Too many external links detected (potential spam)."

    # 3. Check for excessive use of ALL CAPS
    if len(text) > 20 and text.isupper():
        return False, "Excessive use of ALL CAPS is against professional guidelines."

    return True, "Safe"

# Initialize session state for the text area directly using its widget key
if "post_editor" not in st.session_state:
    st.session_state.post_editor = ""

# Callback function to reliably clear the text area
def clear_editor():
    st.session_state.post_editor = ""

st.title("🛡️ LinkedIn Post Policy Guard")
st.caption("Verify your LinkedIn posts against Terms of Service (ToS) using a built-in rule engine—no API keys required.")

# Navigation tabs: Verify Post, Trash Bin, and Manage Banned Words
tab1, tab2, tab3 = st.tabs(["✍️ Create & Verify Post", "🗑️ Trash Bin", "⚙️ Manage Banned Words"])

with tab1:
    # Bind text_area directly to session_state via 'key'
    post_content = st.text_area(
        "Write or paste your LinkedIn post below:",
        key="post_editor",
        height=180,
        placeholder="Type your LinkedIn post content here..."
    )

    # Action buttons: Verify Post and Refresh / Clear Editor
    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        verify_clicked = st.button("✅ Verify Post", type="primary", use_container_width=True)
    with btn_col2:
        st.button("🔄 Refresh / Clear Editor", on_click=clear_editor, use_container_width=True)

    if verify_clicked:
        if not post_content.strip():
            st.warning("Please enter some text before verifying!")
        else:
            is_safe, reason = check_linkedin_policy(post_content)

            if not is_safe:
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                # Save blocked post to the SQLite trash table
                c.execute(
                    "INSERT INTO trash_posts (time, content, reason) VALUES (?, ?, ?)",
                    (current_time, post_content, reason)
                )
                conn.commit()

                st.error("🚫 Warning: This post violates policy guidelines! It has been blocked and moved to the Trash Bin.")
                st.info(f"Reason: {reason}")
            else:
                st.success("✅ Great! Your post complies with the guidelines and is safe to publish.")
                st.code(post_content, language=None)
                
                pub_col1, pub_col2 = st.columns([2, 1])
                with pub_col1:
                    st.markdown("[👉 Go to LinkedIn to Publish](https://linkedin.com)")
                with pub_col2:
                    st.button("🗑️ Discard / Delete Draft", on_click=clear_editor)

with tab2:
    st.subheader("Blocked Posts (Trash Bin)")
    
    # Top controls: Refresh Trash & Clear All Trash
    top_col1, top_col2 = st.columns([1, 1])
    with top_col1:
        if st.button("🔄 Refresh Trash Bin", use_container_width=True):
            st.rerun()
    
    # Retrieve blocked posts from the database
    c.execute("SELECT id, time, content, reason FROM trash_posts ORDER BY id DESC")
    trash_data = c.fetchall()

    if not trash_data:
        st.info("Your Trash Bin is currently empty! 🎉")
    else:
        with top_col2:
            if st.button("🗑️ Clear All Trash", type="secondary", use_container_width=True):
                c.execute("DELETE FROM trash_posts")
                conn.commit()
                st.toast("All blocked posts deleted!")
                st.rerun()

        st.divider()

        for item in trash_data:
            item_id, item_time, item_content, item_reason = item
            with st.container(border=True):
                st.caption(f"Blocked on: {item_time} | Reason: {item_reason}")
                st.write(item_content)
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("♻️ Restore & Edit", key=f"res_{item_id}", use_container_width=True):
                        st.session_state.post_editor = item_content
                        c.execute("DELETE FROM trash_posts WHERE id = ?", (item_id,))
                        conn.commit()
                        st.toast("Post restored! Switch to 'Create & Verify Post' tab.")
                        st.rerun()
                with col2:
                    if st.button("🗑️ Delete Post", key=f"del_{item_id}", use_container_width=True):
                        c.execute("DELETE FROM trash_posts WHERE id = ?", (item_id,))
                        conn.commit()
                        st.toast("Post permanently deleted!")
                        st.rerun()

with tab3:
    st.subheader("Manage Restricted Words")
    st.write("Add custom words or phrases below. Any post containing these terms will be automatically blocked and sent to the Trash Bin.")

    # Form to add a new banned keyword
    with st.form("add_keyword_form", clear_on_submit=True):
        new_word = st.text_input("Enter a new restricted word or phrase:", placeholder="e.g., free money, spam link, clickbait")
        submitted = st.form_submit_button("➕ Add Banned Word")
        
        if submitted:
            clean_word = new_word.strip().lower()
            if not clean_word:
                st.warning("Please enter a valid word or phrase!")
            else:
                try:
                    c.execute("INSERT INTO custom_keywords (keyword) VALUES (?)", (clean_word,))
                    conn.commit()
                    st.success(f"'{clean_word}' has been added to the restricted list!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.warning("This word is already in the restricted list!")

    st.divider()
    
    kw_header_col1, kw_header_col2 = st.columns([3, 1])
    with kw_header_col1:
        st.write("**Current Restricted Words List:**")
    with kw_header_col2:
        if st.button("🔄 Refresh List", key="refresh_kw"):
            st.rerun()
    
    # Display and manage existing banned keywords
    all_keywords = get_banned_keywords()
    if not all_keywords:
        st.info("No restricted words found in the list.")
    else:
        for kw_id, kw_text in all_keywords:
            col_word, col_btn = st.columns([4, 1])
            with col_word:
                st.write(f"• `{kw_text}`")
            with col_btn:
                if st.button("🗑️", key=f"kw_del_{kw_id}", help="Delete this word"):
                    c.execute("DELETE FROM custom_keywords WHERE id = ?", (kw_id,))
                    conn.commit()
                    st.rerun()
