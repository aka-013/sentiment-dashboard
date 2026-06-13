import streamlit as st
import pandas as pd
from datetime import datetime
import sqlite3
import os

# Sayfa ayarları
st.set_page_config(page_title="Sentiment Dashboard", layout="wide")
st.title("📊 Amazon Alexa Sentiment Analysis Dashboard")

# data klasörü oluştur
os.makedirs("data", exist_ok=True)

# Veritabanı bağlantısı
conn = sqlite3.connect("data/sentiment.db")
c = conn.cursor()

# Tablo oluştur
c.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    review TEXT,
    sentiment TEXT,
    confidence REAL,
    date TEXT
)
""")
conn.commit()

# Sidebar
st.sidebar.header("🔍 Yeni Yorum Analizi")
user_input = st.sidebar.text_area("Yorumunuzu buraya yazın:")

if st.sidebar.button("Analiz Et"):
    if user_input.strip():

        positive_words = [
            "good", "great", "excellent",
            "love", "amazing", "perfect", "best"
        ]

        sentiment = (
            "Positive"
            if any(word in user_input.lower() for word in positive_words)
            else "Negative"
        )

        confidence = 0.82

        c.execute(
            "INSERT INTO reviews VALUES (?, ?, ?, ?)",
            (
                user_input,
                sentiment,
                confidence,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        conn.commit()

        st.success(
            f"Tahmin: {sentiment} ({confidence * 100:.1f}% güven)"
        )

    else:
        st.warning("Lütfen bir yorum yazın.")

# İstatistikler
st.header("📈 Genel İstatistikler")

df = pd.read_sql_query(
    "SELECT * FROM reviews ORDER BY date DESC",
    conn
)

if not df.empty:

    positive_count = len(df[df["sentiment"] == "Positive"])
    negative_count = len(df[df["sentiment"] == "Negative"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Toplam Yorum", len(df))
    col2.metric("Positive", positive_count)
    col3.metric("Negative", negative_count)

    st.subheader("Son 10 Yorum")
    st.dataframe(df.head(10), use_container_width=True)

else:
    st.info("Henüz yorum yok. Sol taraftan yorum ekleyin.")

conn.close()