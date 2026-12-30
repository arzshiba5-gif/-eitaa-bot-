
import streamlit as st
import re
import time
from eitaa import Eitaa

st.set_page_config(page_title="Eitaa Hunter", page_icon="🔎")

st.title("🔎 شکارچی کانال ارزان ایتا")
st.caption("جست‌وجو و مقایسه آگهی‌های فروش کانال")

channels_text = st.text_area(
    "منابع عمومی ایتا (آیدی کانال‌ها، هرکدام یک خط)",
    placeholder="channel1\nchannel2"
)

keywords = ["فروش کانال", "فروش گروه", "کانال آماده", "واگذاری کانال"]

def get_text(item):
    if isinstance(item, dict):
        return str(item.get("text", item.get("message", "")))
    return str(item)

def extract_price(text):
    numbers = re.findall(r'[\d۰-۹٠-٩]+', text)
    values = []
    for n in numbers:
        n = n.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
                                     "01234567890123456789"))
        try:
            values.append(int(n))
        except ValueError:
            pass
    return max(values) if values else 0

if st.button("🔍 شروع جست‌وجوی آگهی‌ها"):
    channels = [x.strip().replace("@", "") for x in channels_text.splitlines() if x.strip()]

    if not channels:
        st.error("آیدی منابع عمومی را وارد کن.")
    else:
        results = []
        progress = st.progress(0)

        for i, channel in enumerate(channels):
            try:
                messages = Eitaa.get_latest_messages(channel)
                if isinstance(messages, dict):
                    messages = messages.get("result", messages.get("messages", []))
                for item in messages or []:
                    text = get_text(item)
                    if any(k in text for k in keywords):
                        results.append({
                            "channel": channel,
                            "text": text,
                            "price": extract_price(text)
                        })
            except Exception:
                pass
            progress.progress((i + 1) / len(channels))

        results.sort(key=lambda x: x["price"] or float("inf"))

        st.success(f"{len(results)} آگهی پیدا شد.")

        for ad in results:
            st.subheader(f"کانال: @{ad['channel']}")
            st.write(ad["text"])
            st.write("قیمت استخراج‌شده:", ad["price"] or "نامشخص")
            st.markdown(f"https://eitaa.com/{ad['channel']}")
            st.divider()

st.caption("Eitaa Hunter | نسخه آزمایشی")
