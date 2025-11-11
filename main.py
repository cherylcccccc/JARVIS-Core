```python
from flask import Flask, request, jsonify, render_template_string
import requests
import os
code
Code
app = Flask(__name__)

 # --- HTML & CSS & JavaScript (All in one for simplicity) ---
 HTML_TEMPLATE = """
 <!DOCTYPE html>
 <html>
 <head>
     <title>JARVIS Core</title>
     <meta name="viewport" content="width=device-width, initial-scale=1.0">
     <style>
         body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: #121212; color: #e0e0e0; margin: 0; display: flex; flex-direction: column; height: 100vh; }
         #chat-container { flex: 1; overflow-y: auto; padding: 20px; }
         .message { margin-bottom: 15px; line-height: 1.6; max-width: 90%; word-wrap: break-word; }
         .user-message { align-self: flex-end; color: #7aa2f7; text-align: right; }
         .bot-message-container { align-self: flex-start; }
         .bot-message { background-color: #24283b; padding: 10px 15px; border-radius: 12px; display: inline-block; text-align: left;}
         #input-container { display: flex; padding: 10px 20px; border-top: 1px solid #363b54; background-color: #1a1b26;}
         #user-input { flex: 1; background-color: #1e1e2e; border: 1px solid #363b54; border-radius: 8px; padding: 10px; color: #e0e0e0; font-size: 16px; }
         #send-btn { background-color: #7aa2f7; color: #1e1e2e; border: none; padding: 0 20px; border-radius: 8px; margin-left: 10px; cursor: pointer; font-weight: bold; }
         #chat-flex-container { display: flex; flex-direction: column; flex: 1; overflow-y: auto;}
     </style>
 </head>
 <body>
     <div id="chat-flex-container">
        <div id="chat-container">
            <div class="message bot-message-container"><div class="bot-message">JARVIS system online. Memory core connected. Awaiting your command.</div></div>
        </div>
     </div>
     <div id="input-container">
         <input type="text" id="user-input" placeholder="Converse with JARVIS..." autocomplete="off">
         <button id="send-btn">Send</button>
     </div>

     <script>
         const chatContainer = document.getElementById('chat-container');
         const userInput = document.getElementById('user-input');
         const sendBtn = document.getElementById('send-btn');

         async function sendMessage() {
             const userText = userInput.value.trim();
             if (!userText) return;

             appendMessage(userText, 'user');
             userInput.value = '';
             userInput.focus();

             const thinkingDiv = appendMessage('<span class="thinking-dot">.</span><span class="thinking-dot">.</span><span class="thinking-dot">.</span>', 'bot');

             try {
                 const response = await fetch('/chat', {
                     method: 'POST',
                     headers: { 'Content-Type': 'application/json' },
                     body: JSON.stringify({ message: userText })
                 });

                 if (!response.ok) {
                     const errorData = await response.json();
                     throw new Error(errorData.error || 'Network response was not ok');
                 }
                 
                 const data = await response.json();
                 thinkingDiv.querySelector('.bot-message').innerHTML = data.reply;

             } catch (error) {
                 thinkingDiv.querySelector('.bot-message').innerHTML = 'Error: ' + error.message;
             } finally {
                chatContainer.scrollTop = chatContainer.scrollHeight;
             }
         }

         function appendMessage(text, type) {
             const messageContainer = document.createElement('div');
             
             if (type === 'user') {
                 messageContainer.className = 'message user-message';
                 messageContainer.innerHTML = text;
             } else {
                 messageContainer.className = 'message bot-message-container';
                 const botMessage = document.createElement('div');
                 botMessage.className = 'bot-message';
                 botMessage.innerHTML = text;
                 messageContainer.appendChild(botMessage);
             }
             
             chatContainer.appendChild(messageContainer);
             chatContainer.scrollTop = chatContainer.scrollHeight;
             return messageContainer;
         }

         sendBtn.addEventListener('click', sendMessage);
         userInput.addEventListener('keypress', (e) => {
             if (e.key === 'Enter') {
                 sendMessage();
             }
         });
     </script>
 </body>
 </html>
 """

 # --- Secrets (will be loaded from Railway) ---
 MAKE_WEBHOOK_URL = os.environ.get('MAKE_WEBHOOK_URL')
 MAKE_API_KEY = os.environ.get('MAKE_API_KEY')
 DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY')
 DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

 @app.route('/')
 def index():
     return render_template_string(HTML_TEMPLATE)

 @app.route('/chat', methods=['POST'])
 def chat():
     # Basic validation
     if not all([MAKE_WEBHOOK_URL, MAKE_API_KEY, DEEPSEEK_API_KEY]):
         return jsonify({'error': 'Server environment variables are not configured correctly.'}), 500
    
     user_message = request.json.get('message')
     if not user_message:
         return jsonify({'error': 'No message provided.'}), 400

     # --- The Cognitive Loop ---
     try:
         # 1. Query Memory
         query_payload = {"action": "query", "query": user_message}
         headers = {"x-make-apikey": MAKE_API_KEY, "Content-Type": "application/json"}
         make_response = requests.post(MAKE_WEBHOOK_URL, json=query_payload, headers=headers, timeout=10)
         make_response.raise_for_status()
         
         memories = make_response.json().get('results', [])
         formatted_memories = ""
         if memories:
             formatted_memories = "\n--- Relevant Memories ---\n"
             for mem in memories:
                 props = mem.get('properties_value', {})
                 title = props.get('信息点', [{}])[0].get('plain_text', 'N/A')
                 details = props.get('详情', [{}])[0].get('plain_text', 'N/A')
                 formatted_memories += f"Title: {title}\nDetails: {details}\n"
             formatted_memories += "--- End of Memories ---\n"

     except requests.exceptions.RequestException as e:
         formatted_memories = f"\n--- Memory Query Failed: {e} ---\n"

     # 2. Build Augmented Prompt
     system_prompt = "You are JARVIS, my personal AI assistant. Based on my memories provided, answer my new question concisely and helpfully."
     final_prompt = f"{formatted_memories}\nMy new question is: {user_message}"

     # 3. Call DeepSeek API
     try:
         deepseek_payload = {
             "model": "deepseek-chat",
             "messages": [
                 {"role": "system", "content": system_prompt},
                 {"role": "user", "content": final_prompt}
             ]
         }
         deepseek_headers = {
             "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
             "Content-Type": "application/json"
         }
         deepseek_response = requests.post(DEEPSEEK_API_URL, json=deepseek_payload, headers=deepseek_headers, timeout=20)
         deepseek_response.raise_for_status()
         ai_reply = deepseek_response.json()['choices'][0]['message']['content']

     except requests.exceptions.RequestException as e:
         return jsonify({'error': f'Failed to contact AI core: {e}'}), 500
     except (KeyError, IndexError):
         return jsonify({'error': 'AI core returned an unexpected response format.'}), 500

     return jsonify({'reply': ai_reply})

 if __name__ == '__main__':
     # This part is for local testing, Railway will use the Procfile
     app.run(host='0.0.0.0', port=8080)

 ```
