"""Manual labeling helper for data/labels/labeling_sample.csv (star rating and predictions are never shown).

    streamlit run tools/label_app.py
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.preprocessing.text_cleaning import clean_text  # noqa: E402

SAMPLE = ROOT / "data" / "labels" / "labeling_sample.csv"
OUTPUT = ROOT / "data" / "labels" / "manual_labels.csv"
LABELS = ["POSITIVE", "NEUTRAL", "NEGATIVE"]


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def load():
    return read(OUTPUT if OUTPUT.exists() else SAMPLE)


def save(df):
    df.to_csv(OUTPUT, index=False, encoding="utf-8")


st.set_page_config(page_title="Manual labeling")
st.title("Manual labeling")
st.caption("POSITIVE: satisfied overall · NEGATIVE: dissatisfied overall · "
           "NEUTRAL: mixed with no clear side, factual, or just OK. Not sure? Skip.")
df = load()

name = st.sidebar.text_input("Your name (required)").strip()
start, end = st.sidebar.slider("Your rows", 1, len(df), (1, len(df)))
done = (df.manual_label != "").sum()
st.sidebar.metric("Labeled (all rows)", f"{done} / {len(df)}")

upload = st.sidebar.file_uploader("Merge a teammate's manual_labels.csv", type="csv")
if upload is not None and st.sidebar.button("Merge"):
    other = pd.read_csv(upload, dtype=str, keep_default_na=False).set_index("source_review_id")
    added = 0
    for i, row in df.iterrows():
        sid = row.source_review_id
        if row.manual_label == "" and sid in other.index and other.at[sid, "manual_label"] != "":
            df.loc[i, ["manual_label", "labeler"]] = [other.at[sid, "manual_label"], other.at[sid, "labeler"]]
            added += 1
    save(df)
    st.sidebar.success(f"Added {added} labels")

if not name:
    st.info("Write your name in the sidebar to start.")
    st.stop()

skipped = st.session_state.setdefault("skipped", set())
part = df.iloc[start - 1:end]
todo = part[(part.manual_label == "") & ~part.source_review_id.isin(skipped)]
st.progress(float((part.manual_label != "").mean()), text=f"{(part.manual_label != '').sum()} / {len(part)} in your rows")

history = st.session_state.setdefault("history", [])
if history and st.button("Undo last label"):
    df.loc[df.source_review_id == history.pop(), ["manual_label", "labeler"]] = ["", ""]
    save(df)
    st.rerun()

if todo.empty:
    st.success("No rows left in your range.")
    if skipped and st.button("Show skipped rows again"):
        skipped.clear()
        st.rerun()
    st.stop()

row = todo.iloc[0]
st.subheader(f"Row {todo.index[0] + 1}")
st.text_area("Review", clean_text(row.review), height=320, disabled=True, key=f"t_{row.source_review_id}")
cols = st.columns(4)
for col, label in zip(cols, LABELS):
    if col.button(label, use_container_width=True):
        df = load()  # re-read so a second open tab does not overwrite labels
        df.loc[df.source_review_id == row.source_review_id, ["manual_label", "labeler"]] = [label, name]
        save(df)
        history.append(row.source_review_id)
        st.rerun()
if cols[3].button("Skip", use_container_width=True):
    skipped.add(row.source_review_id)
    st.rerun()
