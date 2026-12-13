🛡️ LinkedIn Post Policy Guard (API-Free Streamlit App)

A lightweight, self-contained web application built with Python and Streamlit that verifies LinkedIn posts against LinkedIn's Terms of Service (ToS) and custom content rules before publishing. It requires zero external API keys and uses a built-in rule engine alongside a local SQLite database to store blocked drafts in a Trash Bin.

✨ Features

• Zero API Keys Required: Works completely out-of-the-box without needing OpenAI, Gemini, or external cloud database credentials.
• Custom Rule-Based Policy Engine: Checks posts for restricted keywords/phrases, excessive external links (spam indicator), and excessive ALL CAPS formatting.
• Custom Banned Words Manager: Add or remove your own custom restricted words or phrases (supports both English and Bangla) directly from the UI.
• Automated Trash Bin: Flagged posts are blocked from publishing and automatically saved in a local SQLite database (trash_bin.db).
• Restore & Edit Workflow: Restore blocked drafts back into the main editor with one click to revise and re-verify them.

🛠️ Tech Stack

• Frontend & Backend: Streamlit (Python)
• Database: SQLite (sqlite3 — built into Python)
• Validation Engine: Python Regex (re) & Custom Keyword Matching
• Deployment: Streamlit Community Cloud

📂 Project Structure

Show Code
Download diagram SVG

🚀 Local Setup & Installation


1. Clone the Repository

bash
git clone https://github.com/your-username/linkedin-post-policy-guard.git
cd linkedin-post-policy-guard
Use code with caution.

2. Install Dependencies

bash
pip install -r requirements.txt
Use code with caution.

3. Run the App

bash
streamlit run app.py
Use code with caution.
(The SQLite database trash_bin.db and default banned keywords will be automatically created on the first run.)

☁️ Deployment on Streamlit Community Cloud

1. Push app.py, requirements.txt, README.md, LICENSE, and .gitignore to a public GitHub repository.
2. Log in to share.streamlit.io with your GitHub account.
3. Click New app, select your repository, and set app.py as the main file path.
4. Click Deploy! (No Secrets or API configuration needed).

📄 License

This project is open-source and available under the MIT License.