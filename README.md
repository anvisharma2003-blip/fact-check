# Simple Fact-Check Agent

A Streamlit web app that uploads a PDF, extracts likely factual claims, and provides Google search links for manual fact-checking.

## Features

- Upload PDF
- Extract readable text from PDF
- Detect factual claims containing numbers, dates, percentages, money, and measurable terms
- Generate Google search links for each claim
- Download extracted claims as CSV

## Tech Stack

- Python
- Streamlit
- pypdf
- pandas

## How to Run Locally

Install dependencies:

```bash
pip install -r requirements.txt