import streamlit as st
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Download required NLTK data
@st.cache_resource
def download_nltk_data():
    resources = ['punkt', 'punkt_tab', 'stopwords', 'wordnet', 'omw-1.4']
    for resource in resources:
        try:
            nltk.data.find(f'tokenizers/{resource}')
        except LookupError:
            try:
                nltk.download(resource, quiet=True)
            except:
                pass
    return WordNetLemmatizer()

lemmatizer = download_nltk_data()

# Load FAQs dataset
@st.cache_data
def load_faqs():
    faqs = {
        "question": [
            "What are your business hours?",
            "How can I contact customer support?",
            "What is your return policy?",
            "Do you offer international shipping?",
            "How do I track my order?",
            "What payment methods do you accept?",
            "How long does shipping take?",
            "Can I cancel my order?",
            "Do you have a warranty?",
            "How do I create an account?",
            "What if my item arrives damaged?",
            "Do you offer gift cards?",
            "How can I change my shipping address?",
            "What is your privacy policy?",
            "Are there any discounts available?"
        ],
        "answer": [
            "Our business hours are Monday to Friday, 9 AM to 6 PM EST. We're closed on weekends and major holidays.",
            "You can contact our customer support team via email at support@company.com or call us at 1-800-123-4567.",
            "We offer a 30-day return policy. Items must be unused and in original packaging. Refunds are processed within 5-7 business days.",
            "Yes, we ship to over 50 countries worldwide. Shipping costs and delivery times vary by location.",
            "You can track your order using the tracking number sent to your email. Visit our 'Track Order' page and enter your number.",
            "We accept all major credit cards, PayPal, Apple Pay, and Google Pay for secure transactions.",
            "Standard shipping takes 5-7 business days. Express shipping is available and takes 2-3 business days.",
            "Yes, you can cancel your order within 24 hours of purchase. After that, the order enters processing and cannot be cancelled.",
            "Yes, all our products come with a 1-year manufacturer's warranty covering defects and malfunctions.",
            "Click 'Sign Up' at the top right, enter your email and create a password. Verify your email to activate your account.",
            "Contact us immediately with photos of the damage. We'll arrange a replacement or refund within 48 hours.",
            "Yes, we offer digital gift cards in denominations of $25, $50, $100, and $200. They never expire.",
            "Log into your account, go to 'My Orders', select the order, and click 'Change Shipping Address' before it ships.",
            "We protect your personal information and never share it with third parties. View our full privacy policy on our website.",
            "Yes! Sign up for our newsletter to get 10% off your first order. We also run seasonal sales and promotions."
        ]
    }
    return pd.DataFrame(faqs)

# Text preprocessing using NLTK
def preprocess_text(text):
    text = text.lower()
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words('english'))
    tokens = [lemmatizer.lemmatize(token) for token in tokens 
              if token.isalnum() and token not in stop_words]
    return " ".join(tokens)

# Find best matching FAQ using cosine similarity
def find_best_match(user_question, faq_df, threshold=0.3):
    processed_question = preprocess_text(user_question)
    processed_faqs = faq_df['question'].apply(preprocess_text)
    
    vectorizer = TfidfVectorizer()
    all_questions = list(processed_faqs) + [processed_question]
    tfidf_matrix = vectorizer.fit_transform(all_questions)
    
    user_vector = tfidf_matrix[-1]
    faq_vectors = tfidf_matrix[:-1]
    similarities = cosine_similarity(user_vector, faq_vectors)[0]
    
    best_idx = np.argmax(similarities)
    best_score = similarities[best_idx]
    
    if best_score >= threshold:
        return faq_df.iloc[best_idx]['answer'], best_score, faq_df.iloc[best_idx]['question']
    else:
        return None, best_score, None

# Streamlit UI
def main():
    st.set_page_config(page_title="FAQ Chatbot", page_icon="🤖", layout="wide")
    
    st.title("🤖 FAQ Chatbot Assistant")
    st.markdown("Ask me anything about our services and policies!")
    
    faq_df = load_faqs()
    
    with st.sidebar:
        st.header("📋 Quick Questions")
        st.markdown("Click to ask directly:")
        
        for idx, question in enumerate(faq_df['question'][:4]):
            if st.button(question, key=f"faq_{idx}", use_container_width=True):
                st.session_state.quick_question = question
        
        st.divider()
        st.info("💡 **Tip:** The bot uses NLTK for text processing and TF-IDF with cosine similarity for matching!")
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    user_input = st.chat_input("Type your question here...")
    
    # Handle quick question clicks
    if 'quick_question' in st.session_state:
        user_input = st.session_state.quick_question
        del st.session_state.quick_question
    
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        
        with st.spinner(""):
            answer, score, matched_question = find_best_match(user_input, faq_df)
            
            if answer:
                response = f"{answer}"
            else:
                response = "I'm sorry, I couldn't find a good match for your question. Please try rephrasing or contact our support team at support@company.com for assistance."
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

if __name__ == "__main__":
    main()