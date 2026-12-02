import os
import pandas as pd

DATA_DIR = "data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")
INTERVIEWS_FILE = os.path.join(DATA_DIR, "interviews.csv")
GAKUCHIKA_FILE = os.path.join(DATA_DIR, "gakuchika.csv")
RESEARCH_FILE = os.path.join(DATA_DIR, "research.csv")

COMPANY_COLS = ["企業名", "業界", "志望度", "選考状況", "次の予定日"]
INTERVIEW_COLS = ["日付", "企業名", "選考段階", "質問と回答セット", "全体の手応え", "次回への改善点"]
GAKUCHIKA_COLS = ["タイトル", "文字数", "本文"]
RESEARCH_COLS = ["企業名", "事業内容・強み", "競合との違い", "志望動機", "逆質問リスト"]


def init_data():
    """dataフォルダや各CSVファイルがなければ新しく作成する"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(COMPANIES_FILE):
        pd.DataFrame(columns=COMPANY_COLS).to_csv(COMPANIES_FILE, index=False, encoding="utf-8-sig")
    if not os.path.exists(INTERVIEWS_FILE):
        pd.DataFrame(columns=INTERVIEW_COLS).to_csv(INTERVIEWS_FILE, index=False, encoding="utf-8-sig")
    if not os.path.exists(GAKUCHIKA_FILE):
        pd.DataFrame(columns=GAKUCHIKA_COLS).to_csv(GAKUCHIKA_FILE, index=False, encoding="utf-8-sig")
    if not os.path.exists(RESEARCH_FILE):
        pd.DataFrame(columns=RESEARCH_COLS).to_csv(RESEARCH_FILE, index=False, encoding="utf-8-sig")


# --- 1. 企業データ用 ---
def load_companies():
    init_data()
    return pd.read_csv(COMPANIES_FILE, encoding="utf-8-sig", dtype=str).fillna("")


def add_company(name, industry, priority, status, next_date):
    df = load_companies()
    new_row = pd.DataFrame([{
        "企業名": str(name),
        "業界": str(industry),
        "志望度": str(priority),
        "選考状況": str(status),
        "次の予定日": str(next_date)
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(COMPANIES_FILE, index=False, encoding="utf-8-sig")


def save_companies(df):
    init_data()
    df.to_csv(COMPANIES_FILE, index=False, encoding="utf-8-sig")


# --- 2. 面接振り返り用 ---
def load_interviews():
    init_data()
    df = pd.read_csv(INTERVIEWS_FILE, encoding="utf-8-sig", dtype=str).fillna("")
    if "質問と回答セット" not in df.columns:
        df = pd.DataFrame(columns=INTERVIEW_COLS)
        df.to_csv(INTERVIEWS_FILE, index=False, encoding="utf-8-sig")
    return df


def add_interview(interview_date, company, stage, qa_text, feedback, next_action):
    df = load_interviews()
    new_row = pd.DataFrame([{
        "日付": str(interview_date),
        "企業名": str(company),
        "選考段階": str(stage),
        "質問と回答セット": str(qa_text),
        "全体の手応え": str(feedback),
        "次回への改善点": str(next_action)
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(INTERVIEWS_FILE, index=False, encoding="utf-8-sig")


# --- 3. ガクチカ・自己PR用 ---
def load_gakuchika():
    init_data()
    return pd.read_csv(GAKUCHIKA_FILE, encoding="utf-8-sig", dtype=str).fillna("")


def add_gakuchika(title, char_count, body):
    df = load_gakuchika()
    new_row = pd.DataFrame([{
        "タイトル": str(title),
        "文字数": str(char_count),
        "本文": str(body)
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(GAKUCHIKA_FILE, index=False, encoding="utf-8-sig")


def update_gakuchika(row_index, title, char_count, body):
    df = load_gakuchika()
    if 0 <= row_index < len(df):
        df.at[row_index, "タイトル"] = str(title)
        df.at[row_index, "文字数"] = str(char_count)
        df.at[row_index, "本文"] = str(body)
        df.to_csv(GAKUCHIKA_FILE, index=False, encoding="utf-8-sig")


def delete_gakuchika(row_index):
    df = load_gakuchika()
    if 0 <= row_index < len(df):
        df = df.drop(index=row_index).reset_index(drop=True)
        df.to_csv(GAKUCHIKA_FILE, index=False, encoding="utf-8-sig")


# --- 4. 企業研究ノート用 ---
def load_research():
    init_data()
    return pd.read_csv(RESEARCH_FILE, encoding="utf-8-sig", dtype=str).fillna("")


def save_research(company, strengths, competitors, motivation, reverse_qa):
    """指定した企業の研究ノートを保存する（既に同じ企業があれば上書き更新）"""
    df = load_research()
    if company in df["企業名"].values:
        idx = df[df["企業名"] == company].index[0]
        df.at[idx, "事業内容・強み"] = str(strengths)
        df.at[idx, "競合との違い"] = str(competitors)
        df.at[idx, "志望動機"] = str(motivation)
        df.at[idx, "逆質問リスト"] = str(reverse_qa)
    else:
        new_row = pd.DataFrame([{
            "企業名": str(company),
            "事業内容・強み": str(strengths),
            "競合との違い": str(competitors),
            "志望動機": str(motivation),
            "逆質問リスト": str(reverse_qa)
        }])
        df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(RESEARCH_FILE, index=False, encoding="utf-8-sig")