import streamlit as st
import pandas as pd
from processor import parse_pdf_invoice, generate_excel

st.set_page_config(page_title="Customs Clearance Pro", layout="wide")

st.title("📦 منصة التخليص الجمركي الآلية")
st.write("قم برفع ملف الأكواد الجمركية وفواتير الـ PDF للحصول على قائمة الإكسيل الجاهزة.")

# 1. رفع ملف الأكواد الجمركية
master_file = st.file_uploader("1. ارفع ملف الأكواد (Netzsch Zolltarifnummern)", type=['xlsx', 'csv'])
# 2. رفع فواتير الـ PDF
pdf_files = st.file_uploader("2. ارفع فواتير الـ PDF (يمكن اختيار ملفات متعددة)", type=['pdf'], accept_multiple_files=True)

if master_file and pdf_files:
    # قراءة قاعدة البيانات
    if master_file.name.endswith('.csv'):
        df_master = pd.read_csv(master_file)
    else:
        df_master = pd.read_excel(master_file)

    all_data = []

    for pdf_file in pdf_files:
        invoice_data = parse_pdf_invoice(pdf_file, df_master)
        all_data.extend(invoice_data)

    if all_data:
        # إنشاء ملف الإكسيل النهائي مع التلوين
        excel_data = generate_excel(all_data)

        st.success("✅ تمت المعالجة بنجاح!")
        st.download_button(label="📥 تحميل ملف الإكسيل الجاهز", data=excel_data, file_name="Customs_List.xlsx")
    else:
        st.warning("⚠️ لم يتم العثور على بيانات في ملفات الـ PDF المرفوعة.")
