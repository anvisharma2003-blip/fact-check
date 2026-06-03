import re
from urllib.parse import quote_plus

import pandas as pd
import streamlit as st
from pypdf import PdfReader


st.set_page_config(
    page_title="Simple Fact-Check Agent",
    page_icon="OK",
    layout="wide"
)


def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    text_parts = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            text_parts.append(f"Page {page_number}\n{page_text}")

    return "\n\n".join(text_parts)


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 25
    ]


def looks_like_claim(sentence: str) -> bool:
    has_number = bool(re.search(r"\d", sentence))
    has_year = bool(re.search(r"\b(19|20)\d{2}\b", sentence))
    has_percent = "%" in sentence or "percent" in sentence.lower()

    has_money = bool(
        re.search(
            r"[$]\s?\d|\b\d+(\.\d+)?\s?(million|billion|trillion|crore|lakh)\b",
            sentence,
            re.I,
        )
    )

    has_metric_word = bool(
        re.search(
            r"\b(users|customers|revenue|market|growth|sales|downloads|ranked|founded|launched|valuation|profit|loss)\b",
            sentence,
            re.I,
        )
    )

    return has_number or has_year or has_percent or has_money or has_metric_word


def claim_type(sentence: str) -> str:
    if re.search(
        r"[$]\s?\d|\b\d+(\.\d+)?\s?(million|billion|trillion|crore|lakh)\b",
        sentence,
        re.I,
    ):
        return "Financial"

    if "%" in sentence or "percent" in sentence.lower():
        return "Percentage"

    if re.search(r"\b(19|20)\d{2}\b", sentence):
        return "Date"

    if re.search(r"\d", sentence):
        return "Statistic"

    return "General"


def extract_claims(text: str, limit: int) -> list[dict[str, str]]:
    claims = []
    seen = set()

    for sentence in split_sentences(text):
        if not looks_like_claim(sentence):
            continue

        normalized = sentence.lower()

        if normalized in seen:
            continue

        seen.add(normalized)

        claims.append(
            {
                "Claim": sentence,
                "Type": claim_type(sentence),
                "Status": "Needs web check",
                "Google Search": f"https://www.google.com/search?q={quote_plus(sentence)}",
            }
        )

        if len(claims) >= limit:
            break

    return claims


def main() -> None:
    st.title("Simple Fact-Check Agent")
    st.caption("Upload a PDF. The app finds factual claims and creates web-check links.")

    with st.sidebar:
        st.header("Settings")
        claim_limit = st.slider("Maximum claims", 5, 50, 15)

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if not uploaded_file:
        st.info("Upload a PDF to begin.")
        return

    with st.spinner("Reading PDF..."):
        pdf_text = extract_pdf_text(uploaded_file)

    if not pdf_text.strip():
        st.error("No readable text found in this PDF.")
        return

    claims = extract_claims(pdf_text, claim_limit)

    with st.expander("PDF text preview"):
        st.text_area("Extracted text", pdf_text[:5000], height=220)

    if not claims:
        st.warning("No factual claims with numbers, dates, or measurable facts were found.")
        return

    st.subheader("Claims Found")
    st.write(f"Found {len(claims)} likely factual claims.")

    for index, item in enumerate(claims, start=1):
        with st.container(border=True):
            st.markdown(f"**Claim {index}**")
            st.write(item["Claim"])

            col1, col2, col3 = st.columns([1, 1, 2])

            col1.write(f"**Type:** {item['Type']}")
            col2.write(f"**Status:** {item['Status']}")
            col3.link_button("Check on Google", item["Google Search"])

    csv_data = pd.DataFrame(claims).to_csv(index=False)

    st.download_button(
        "Download claims CSV",
        data=csv_data,
        file_name="simple_fact_check_claims.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()