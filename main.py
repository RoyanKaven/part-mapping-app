# -*- coding: utf-8 -*-

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import pandas as pd

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

file_path = "data/master_data.csv"


# =========================
# ✅ MASTER CSV 로딩 (속도 최적화)
# =========================
# 모든 컬럼을 문자열(str)로 강제 로드하여 자동 데이터 포맷팅 유실을 방지합니다.
df = pd.read_csv(file_path, dtype=str).fillna("")

# ✅ LS 기준 dict
ls_dict = {}
# ✅ CNH 기준 dict (역검색용)
cnh_dict = {}

for _, r in df.iterrows():

    data = {
        "ls": r["ls"],
        "cnh": r["cnh"],
        "spring": r["spring"],
        "plain": r["plain"],
        "desc": r["desc"]
    }

    ls_dict[r["ls"]] = data
    cnh_dict[r["cnh"]] = data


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