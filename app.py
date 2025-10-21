from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader
from langchain_google_genai import ChatGoogleGenerativeAI
import os

load_dotenv()
api_key = os.environ.get("GOOGLE_API_KEY")

app = Flask(__name__)
CORS(app)  # Enable CORS for all origins

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,
    max_tokens=1824,
    api_key=api_key
)

current_url = ""
document_text = ""

@app.route("/update_url", methods=["POST"])
def update_url():
    global current_url, document_text
    data = request.get_json()
    new_url = data.get("url", "")

    # Only reload if URL changed
    if new_url and new_url != current_url:
        current_url = new_url
        print(f"🔄 Loading new URL: {current_url}")
        try:
            loader = WebBaseLoader(current_url)
            docs = loader.load()
            document_text = docs[0].page_content
            print("✅ Page content updated successfully.")
        except Exception as e:
            document_text = ""
            print(f"❌ Error loading URL: {e}")

    return jsonify({"message": "URL updated", "url": current_url})

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")

    if not document_text:
        return jsonify({"answer": "No page data loaded yet or failed to fetch content."})

    prompt = f"Use the following context to answer the question:\n\n{document_text}\n\nQuestion: {question}"
    response = llm.invoke(prompt)
    return jsonify({"answer": response.content})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
