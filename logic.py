from datetime import datetime, date


def calculate_days_left(target_date_str):
    """予定日の文字列（YYYY-MM-DD）を受け取り、今日からの残り日数を分かりやすい文字で返す"""
    try:
        target_date = datetime.strptime(str(target_date_str), "%Y-%m-%d").date()
        today = date.today()
        diff = (target_date - today).days

        if diff > 0:
            return f"あと {diff} 日"
        elif diff == 0:
            return "🔥 今日！"
        else:
            return f"終了（{abs(diff)}日前）"
    except Exception:
        return "-"


def count_characters(text):
    """改行を除いた文字数をカウントして返す（ESの文字数制限チェック用）"""
    if not text:
        return 0
    cleaned_text = text.replace("\n", "").replace("\r", "")
    return len(cleaned_text)


def format_qa_pairs(qa_df):
    """質問と回答のDataFrameから、空行を除いて読みやすいQ&Aテキストに整形する"""
    lines = []
    q_num = 1
    for _, row in qa_df.iterrows():
        q = str(row.get("された質問", "")).strip()
        a = str(row.get("自分の回答", "")).strip()
        if q in ("", "None", "nan") and a in ("", "None", "nan"):
            continue
        lines.append(f"**Q{q_num}. {q}**\n→ A. {a}")
        q_num += 1
    return "\n\n".join(lines)


def check_research_status(company_name, research_df):
    """指定された企業の研究ノートが作成済みか判定する"""
    if research_df.empty:
        return "⚠️ 未作成"
    if company_name in research_df["企業名"].values:
        return "✅ 作成済"
    return "⚠️ 未作成"