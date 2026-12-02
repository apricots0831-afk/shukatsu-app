import streamlit as st
import pandas as pd
from datetime import date
import data_manager as dm
import logic

st.set_page_config(page_title="就活支援アプリ", layout="wide")

st.title("🎓 就活支援アプリ")

tab1, tab2, tab3 = st.tabs([
    "📅 企業・選考スケジュール管理",
    "📝 面接振り返り・ガクチカノート",
    "🔍 企業研究・面接直前サマリー"
])

# ==========================================
# タブ1：企業・選考スケジュール管理
# ==========================================
with tab1:
    st.subheader("1. 企業・選考スケジュール登録")

    with st.form("company_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("企業名（必須）", placeholder="例：株式会社〇〇")
            industry = st.text_input("業界", placeholder="例：IT・通信")
            priority = st.selectbox("志望度", ["★★★★★", "★★★★", "★★★", "★★", "★"])
        with col2:
            status = st.selectbox(
                "選考状況",
                ["未エントリー", "ES作成中", "ES提出済", "Webテスト", "一次面接", "二次面接", "最終面接", "内定", "見送り"]
            )
            next_date = st.date_input("次の予定日（締切・面接日など）", value=date.today())

        submitted = st.form_submit_button("企業を登録する")

        if submitted:
            if name.strip() == "":
                st.error("企業名を入力してください！")
            else:
                dm.add_company(name, industry, priority, status, next_date)
                st.toast(f"✅ 「{name}」を登録しました！", icon="🎉")
                st.rerun()

    st.divider()

    st.subheader("2. 登録企業一覧（直接クリックして編集・行削除が可能）")
    df_companies = dm.load_companies()
    df_research = dm.load_research()

    if df_companies.empty:
        st.info("まだ企業が登録されていません。上のフォームから追加してください。")
    else:
        df_sorted = df_companies.sort_values(by="次の予定日").reset_index(drop=True)
        df_sorted["残り日数"] = df_sorted["次の予定日"].apply(logic.calculate_days_left)
        df_sorted["企業研究"] = df_sorted["企業名"].apply(lambda x: logic.check_research_status(x, df_research))

        display_cols = ["残り日数", "次の予定日", "企業名", "選考状況", "企業研究", "志望度", "業界"]
        df_display = df_sorted[display_cols]

        edited_df = st.data_editor(
            df_display,
            use_container_width=True,
            num_rows="dynamic",
            disabled=["残り日数", "企業研究"],
            column_config={
                "選考状況": st.column_config.SelectboxColumn(
                    "選考状況",
                    options=["未エントリー", "ES作成中", "ES提出済", "Webテスト", "一次面接", "二次面接", "最終面接", "内定", "見送り"],
                    required=True,
                ),
                "志望度": st.column_config.SelectboxColumn(
                    "志望度",
                    options=["★★★★★", "★★★★", "★★★", "★★", "★"],
                    required=True,
                ),
            },
            key="company_editor"
        )

        if st.button("表の変更を保存する", type="primary"):
            save_cols = ["企業名", "業界", "志望度", "選考状況", "次の予定日"]
            dm.save_companies(edited_df[save_cols])
            st.toast("✅ 表の変更を保存しました！", icon="💾")
            st.rerun()

# ==========================================
# タブ2：面接振り返り・ガクチカノート
# ==========================================
with tab2:
    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("🎤 面接・インターン振り返り")

        df_comp = dm.load_companies()
        company_options = df_comp["企業名"].tolist() if not df_comp.empty else ["（先にタブ1で企業を登録してください）"]

        c1, c2, c3 = st.columns(3)
        with c1:
            i_date = st.date_input("実施日", value=date.today())
        with c2:
            i_company = st.selectbox("企業名", company_options)
        with c3:
            i_stage = st.selectbox("選考段階", ["インターン", "カジュアル面談", "一次面接", "二次面接", "最終面接", "GD・その他"])

        st.markdown("**❓ された質問と自分の回答（下の「＋」行をクリックして何個でも追加できます）**")
        initial_qa = pd.DataFrame([
            {"された質問": "", "自分の回答": ""},
            {"された質問": "", "自分の回答": ""}
        ])
        edited_qa = st.data_editor(
            initial_qa,
            num_rows="dynamic",
            use_container_width=True,
            key="qa_editor"
        )

        i_feedback = st.text_area("💬 全体の手応え・面接官の反応", placeholder="例：結論ファーストで話せたが、数字の根拠が少し弱かった")
        i_next = st.text_area("🔥 次回への改善点", placeholder="例：次は具体的な改善率（〇〇％向上）を冒頭で伝える")

        if st.button("振り返りを保存する", type="primary"):
            qa_formatted = logic.format_qa_pairs(edited_qa)
            if qa_formatted == "":
                st.error("「された質問と自分の回答」を1つ以上入力してください！")
            else:
                dm.add_interview(i_date, i_company, i_stage, qa_formatted, i_feedback, i_next)
                st.toast("✅ 振り返りメモを保存しました！", icon="📝")
                st.rerun()

        st.divider()
        st.markdown("#### 📚 過去の振り返り履歴")
        df_interviews = dm.load_interviews()
        if df_interviews.empty:
            st.info("まだ振り返りメモがありません。")
        else:
            for _, row in df_interviews.iloc[::-1].iterrows():
                with st.expander(f"【{row['日付']}】 {row['企業名']}（{row['選考段階']}）"):
                    st.markdown(row["質問と回答セット"])
                    st.markdown("---")
                    st.markdown(f"**💬 全体の手応え：** {row['全体の手応え']}")
                    st.markdown(f"**🔥 次回への改善点：** {row['次回への改善点']}")

    with right_col:
        st.subheader("✍️ ガクチカ・自己PRストック")

        df_gakuchika = dm.load_gakuchika()

        mode_options = ["✨ 新規作成する"]
        if not df_gakuchika.empty:
            for idx, row in df_gakuchika.iterrows():
                mode_options.append(f"📝 編集：{row['タイトル']}（{row['文字数']}文字）")

        selected_mode = st.selectbox("作成・編集するガクチカを選択", mode_options)

        if selected_mode == "✨ 新規作成する":
            edit_index = None
            default_title = ""
            default_body = ""
        else:
            edit_index = mode_options.index(selected_mode) - 1
            default_title = str(df_gakuchika.at[edit_index, "タイトル"])
            default_body = str(df_gakuchika.at[edit_index, "本文"])

        g_title = st.text_input(
            "タイトル・文字数枠",
            value=default_title,
            placeholder="例：ガクチカ（サークル運営・400字版）",
            key=f"title_{selected_mode}"
        )
        g_body = st.text_area(
            "本文を入力",
            value=default_body,
            height=220,
            placeholder="ここにガクチカや自己PRを入力すると、下で文字数を自動カウントします。",
            key=f"body_{selected_mode}"
        )

        char_count = logic.count_characters(g_body)
        st.caption(f"現在の文字数（改行除く）： **{char_count} 文字**")

        if edit_index is None:
            if st.button("新規ガクチカを保存する", type="primary"):
                if g_title.strip() == "" or g_body.strip() == "":
                    st.error("タイトルと本文の両方を入力してください！")
                else:
                    dm.add_gakuchika(g_title, char_count, g_body)
                    st.toast(f"✅ 「{g_title}」を新規保存しました！", icon="✍️")
                    st.rerun()
        else:
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("変更を上書き保存する", type="primary", use_container_width=True):
                    if g_title.strip() == "" or g_body.strip() == "":
                        st.error("タイトルと本文の両方を入力してください！")
                    else:
                        dm.update_gakuchika(edit_index, g_title, char_count, g_body)
                        st.toast(f"✅ 「{g_title}」を上書き更新しました！", icon="💾")
                        st.rerun()
            with btn_col2:
                if st.button("🗑️ このガクチカを削除", use_container_width=True):
                    dm.delete_gakuchika(edit_index)
                    st.toast("🗑️ 削除しました。", icon="🗑️")
                    st.rerun()

        st.divider()
        st.markdown("#### 📂 保存済みのガクチカ一覧")
        if df_gakuchika.empty:
            st.info("まだガクチカが保存されていません。")
        else:
            for _, row in df_gakuchika.iloc[::-1].iterrows():
                with st.expander(f"📄 {row['タイトル']}（{row['文字数']}文字）"):
                    st.write(row["本文"])

# ==========================================
# タブ3：企業研究・面接直前サマリー
# ==========================================
with tab3:
    st.subheader("🔍 企業研究・面接直前サマリー")

    df_comp3 = dm.load_companies()
    if df_comp3.empty:
        st.info("まずは「📅 企業・選考スケジュール管理」タブから企業を登録してください。")
    else:
        target_company = st.selectbox("研究・確認する企業を選択してください", df_comp3["企業名"].tolist(), key="research_company_select")

        df_res3 = dm.load_research()
        existing_res = df_res3[df_res3["企業名"] == target_company]

        def_strengths = str(existing_res.iloc[0]["事業内容・強み"]) if not existing_res.empty and pd.notna(existing_res.iloc[0]["事業内容・強み"]) else ""
        def_comp = str(existing_res.iloc[0]["競合との違い"]) if not existing_res.empty and pd.notna(existing_res.iloc[0]["競合との違い"]) else ""
        def_mot = str(existing_res.iloc[0]["志望動機"]) if not existing_res.empty and pd.notna(existing_res.iloc[0]["志望動機"]) else ""
        def_rev = str(existing_res.iloc[0]["逆質問リスト"]) if not existing_res.empty and pd.notna(existing_res.iloc[0]["逆質問リスト"]) else ""

        r_col1, r_col2 = st.columns(2)
        with r_col1:
            st.markdown("#### ✍️ 企業研究メモ（自動呼び起こし・上書き保存）")
            r_strengths = st.text_area("🏢 主力事業・企業の強み", value=def_strengths, height=110, key=f"str_{target_company}")
            r_competitors = st.text_area("⚔️ 競合他社との違い・独自性", value=def_comp, height=110, key=f"cmp_{target_company}")
            r_motivation = st.text_area("❤️ この企業で実現したいこと（志望動機）", value=def_mot, height=120, key=f"mot_{target_company}")
            r_reverse = st.text_area("🙋 面接での逆質問リスト", value=def_rev, height=110, key=f"rev_{target_company}")

            if st.button(f"「{target_company}」の研究ノートを保存する", type="primary"):
                dm.save_research(target_company, r_strengths, r_competitors, r_motivation, r_reverse)
                st.toast(f"✅ 「{target_company}」の研究ノートを保存しました！", icon="🔍")
                st.rerun()

        with r_col2:
            st.markdown(f"#### 📋 {target_company} の面接直前サマリー")
            comp_info = df_comp3[df_comp3["企業名"] == target_company].iloc[0]
            st.info(f"**業界：** {comp_info['業界']} ｜ **志望度：** {comp_info['志望度']} ｜ **現在の状況：** {comp_info['選考状況']}（予定日：{comp_info['次の予定日']}）")

            st.markdown("##### 🎤 この企業の過去の面接履歴")
            df_int3 = dm.load_interviews()
            comp_interviews = df_int3[df_int3["企業名"] == target_company] if not df_int3.empty else pd.DataFrame()

            if comp_interviews.empty:
                st.caption("この企業の面接振り返りはまだ登録されていません。")
            else:
                for _, row in comp_interviews.iloc[::-1].iterrows():
                    with st.expander(f"【{row['日付']}】 {row['選考段階']} の記録", expanded=True):
                        st.markdown(row["質問と回答セット"])
                        st.markdown(f"**🔥 次回への改善点：** {row['次回への改善点']}")