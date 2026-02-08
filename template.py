# template.py
import streamlit as st

def inject_css():
    st.markdown("""
        <style>
        /* Import Google Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
        
        /* Full page background with gradient */
        .stApp {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            font-family: 'Poppins', sans-serif;
        }
        
        /* Animated background text */
        .background-text {
            position: fixed;
            top: 35%;
            left: 50%;
            transform: translate(-50%, -50%);
            font-size: 80px;
            font-weight: 700;
            color: rgba(255, 255, 255, 0.08);
            z-index: 0;
            letter-spacing: 5px;
            text-transform: uppercase;
            animation: float 6s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translate(-50%, -50%) translateY(0px); }
            50% { transform: translate(-50%, -50%) translateY(-20px); }
        }
        
        /* Chat container - Modern glassmorphism */
        .chat-window {
            position: fixed;
            bottom: 30px;
            right: 30px;
            width: 400px;
            max-height: 600px;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 25px;
            box-shadow: 0px 10px 40px rgba(0, 0, 0, 0.3);
            padding: 0;
            overflow: hidden;
            z-index: 9999;
            animation: slideUp 0.4s ease-out;
        }
        
        @keyframes slideUp {
            from {
                transform: translateY(100px);
                opacity: 0;
            }
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }
        
        /* Chat header with gradient */
        .chat-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            font-weight: 600;
            font-size: 20px;
            border-radius: 25px 25px 0 0;
            display: flex;
            align-items: center;
            gap: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .chat-header::before {
            content: "🤖";
            font-size: 24px;
        }
        
        /* Messages container */
        .messages-container {
            padding: 20px;
            max-height: 450px;
            overflow-y: auto;
            background: linear-gradient(to bottom, #f8f9ff 0%, #ffffff 100%);
        }
        
        /* Scrollbar styling */
        .messages-container::-webkit-scrollbar {
            width: 6px;
        }
        
        .messages-container::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 10px;
        }
        
        .messages-container::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
        }
        
        /* User message */
        .user-message {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 18px;
            border-radius: 20px 20px 5px 20px;
            margin: 10px 0;
            max-width: 75%;
            float: right;
            clear: both;
            box-shadow: 0 3px 10px rgba(102, 126, 234, 0.3);
            animation: messageSlide 0.3s ease-out;
            font-size: 14px;
            line-height: 1.5;
        }
        
        /* Bot message */
        .bot-message {
            background: white;
            color: #333;
            padding: 12px 18px;
            border-radius: 20px 20px 20px 5px;
            margin: 10px 0;
            max-width: 75%;
            float: left;
            clear: both;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
            border: 1px solid #e0e0e0;
            animation: messageSlide 0.3s ease-out;
            font-size: 14px;
            line-height: 1.5;
        }
        
        @keyframes messageSlide {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        /* Clear float helper */
        .clear {
            clear: both;
        }
        
        /* Typing indicator */
        .typing-indicator {
            display: flex;
            gap: 5px;
            padding: 10px;
        }
        
        .typing-indicator span {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #667eea;
            animation: bounce 1.4s infinite ease-in-out;
        }
        
        .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
        .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }
        
        /* Status dot */
        .status-dot {
            width: 10px;
            height: 10px;
            background: #10b981;
            border-radius: 50%;
            display: inline-block;
            margin-left: auto;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        /* Footer text styling */
        .footer-text {
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            color: rgba(255, 255, 255, 0.7);
            font-size: 14px;
            font-weight: 300;
        }
        </style>
    """, unsafe_allow_html=True)

def background_text():
    st.markdown('<div class="background-text">SinghGPT AI</div>', unsafe_allow_html=True)

def chat_window(messages):
    st.markdown('''
        <div class="chat-window">
            <div class="chat-header">
                SinghGPT
                <div class="status-dot"></div>
            </div>
            <div class="messages-container">
    ''', unsafe_allow_html=True)
    
    for msg in messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-message">{msg["content"]}</div><div class="clear"></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bot-message">{msg["content"]}</div><div class="clear"></div>', unsafe_allow_html=True)
    
    st.markdown('''
            </div>
        </div>
    ''', unsafe_allow_html=True)
    
    st.markdown('<div class="footer-text">Powered by Advanced AI Technology</div>', unsafe_allow_html=True)