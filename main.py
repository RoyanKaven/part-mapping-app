# -*- coding: utf-8 -*-

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import pandas as pd

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

file_path = "data/CL2E_CL3E EBOM Master cross reference.xlsx"


# =========================
# ✅ MASTER SHEET 로딩
# =========================
raw = pd.read_excel(file_path, sheet_name="MASTER", engine="openpyxl", header=None)

# ✅ 헤더 행 찾기
header_row = None
for i in range(len(raw)):
    if raw.iloc[i].astype(str).str.contains("LS PART NUMBER").any():
        header_row = i
        break

if header_row is None:
    raise Exception("헤더 못찾음")

df = raw.iloc[header_row + 1:].copy()
df.columns = raw.iloc[header_row]
df.columns = df.columns.astype(str).str.strip()

# ✅ 컬럼 찾기
# ls_col = [c for c in df.columns if "LS PART NUMBER" in c][0]
# cnh_col = [c for c in df.columns if "EQUIVALENT CNH PN" in c][0]

ls_col = df.columns[1]
cnh_col = df.columns[2]
spring_col = df.columns[3]
plain_col = df.columns[4]
desc_col = df.columns[5]

# ✅ 🔥 Description 컬럼 정확히 찾기
# desc_col = None
# for col in df.columns:
#    if "Category/ Remarks" in col:
#        desc_col = col
#        break

if desc_col is None:
    raise Exception("Description 컬럼 없음")

# ✅ 데이터 정리
df = df[[ls_col, cnh_col, spring_col, plain_col, desc_col]]
df = df.dropna(subset=[ls_col, cnh_col])

for col in [ls_col, cnh_col]:
    df[col] = df[col].astype(str).str.replace(".0", "", regex=False).str.strip()

df[spring_col] = df[spring_col].fillna("").astype(str)
df[plain_col] = df[plain_col].fillna("").astype(str)
df[desc_col] = df[desc_col].fillna("").astype(str)

# ✅ LS 기준 dict
ls_dict = {}
# ✅ CNH 기준 dict (역검색용)
cnh_dict = {}

for _, r in df.iterrows():

    data = {
        "ls": r[ls_col],
        "cnh": r[cnh_col],
        "spring": r[spring_col],
        "plain": r[plain_col],
        "desc": r[desc_col]
    }

    ls_dict[r[ls_col]] = data
    cnh_dict[r[cnh_col]] = data


# =========================
# ✅ API
# =========================
class Query(BaseModel):
    part_no: str


# ✅ LS 검색
@app.post("/api/search_ls")
def search_ls(query: Query):
    key = query.part_no.strip().replace(".0", "")
    return ls_dict.get(key, {
        "ls": "",
        "cnh": "",
        "spring": "",
        "plain": "",
        "desc": "MASTER SHEET에 없음"
    })


# ✅ CNH 검색
@app.post("/api/search_cnh")
def search_cnh(query: Query):
    key = query.part_no.strip().replace(".0", "")
    return cnh_dict.get(key, {
        "ls": "",
        "cnh": "",
        "spring": "",
        "plain": "",
        "desc": "MASTER SHEET에 없음"
    })


# ✅ 메인 페이지
@app.get("/", response_class=HTMLResponse)
def home():
    with open("templates/index.html", encoding="utf-8") as f:
        return f.read()