# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 12:50:28 2026

@author: jefferson.santos
"""

import streamlit as st
from streamlit_files_connection import FilesConnection
import pandas as pd
from datetime import datetime
import io

# Libs para geração do PDF e QR Code
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import qrcode

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Portal de Especificação Técnica", layout="centered")

st.title("📋 Registro de Requisitos Técnicos")
st.caption("Preencha os dados abaixo para gerar a Ficha Técnica e a Ordem de Tratamento Térmico.")

# --- CONEXÃO COM GOOGLE SHEETS ---
# Utiliza a conexão nativa do Streamlit (configurada via secrets)
conn = st.connection("gsheets", type=FilesConnection)

# --- FUNÇÃO PARA GERAR O PDF DA FICHA TÉCNICA ---
def gerar_pdf_ficha(dados):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    elements = []
    styles = getSampleStyleSheet()

    # Estilos customizados
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, leading=20, alignment=1, textColor=colors.HexColor("#1A365D"))
    subtitle_style = ParagraphStyle('SubTitleStyle', parent=styles['Normal'], fontSize=10, leading=12, alignment=1, textColor=colors.gray)
    cell_style = ParagraphStyle('CellStyle', parent=styles['Normal'], fontSize=9, leading=11)
    cell_bold = ParagraphStyle('CellBold', parent=styles['Normal'], fontSize=9, leading=11, fontName="Helvetica-Bold")

    # Gerar QR Code para o Número de Rastreio
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(dados['Codigo_Rastreio'])
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    
    qr_buffer = io.BytesIO()
    img_qr.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    qr_img_reportlab = Image(qr_buffer, width=70, height=70)

    # Cabeçalho da Ficha
    header_data = [
        [Paragraph("<b>UNIFORJA - SISTEMA DE QUALIDADE</b><br/>Ficha Técnica de Tratamento Térmico", title_style), qr_img_reportlab]
    ]
    header_table = Table(header_data, colWidths=[400, 100])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'RIGHT')
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # Tabela de Código de Rastreabilidade
    rastreio_data = [
        [Paragraph("<b>CÓDIGO DE RASTREABILIDADE:</b>", cell_bold), Paragraph(f"<font color='#C53030'><b>{dados['Codigo_Rastreio']}</b></font>", cell_style),
         Paragraph("<b>DATA:</b>", cell_bold), Paragraph(dados['Data_Hora'], cell_style)]
    ]
    t_rastreio = Table(rastreio_data, colWidths=[160, 180, 50, 110])
    t_rastreio.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    elements.append(t_rastreio)
    elements.append(Spacer(1, 15))

    # Tabela de Dados Gerais
    corpo_dados = [
        [Paragraph("<b>Cliente:</b>", cell_bold), Paragraph(dados['Cliente'], cell_style), Paragraph("<b>Nota Fiscal:</b>", cell_bold), Paragraph(dados['NF'], cell_style)],
        [Paragraph("<b>Part Info / Peça:</b>", cell_bold), Paragraph(dados['Part_Info'], cell_style), Paragraph("<b>Norma Principal:</b>", cell_bold), Paragraph(f"{dados['Norma_Principal']} (Rev: {dados['Revisao']})", cell_style)],
        [Paragraph("<b>Dureza Mínima:</b>", cell_bold), Paragraph(f"{dados['Dureza_Min']} HBW", cell_style), Paragraph("<b>Dureza Máxima:</b>", cell_bold), Paragraph(f"{dados['Dureza_Max']} HBW", cell_style)],
    ]
    t_corpo = Table(corpo_dados, colWidths=[100, 150, 100, 150])
    t_corpo.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#A0AEC0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    elements.append(t_corpo)
    elements.append(Spacer(1, 15))

    # Observações
    obs_data = [
        [Paragraph("<b>Observações Técnicas / Exigências do Cliente:</b>", cell_bold)],
        [Paragraph(dados['Observacoes'] if dados['Observacoes'] else "Nenhuma observação informada.", cell_style)]
    ]
    t_obs = Table(obs_data, colWidths=[500])
    t_obs.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#A0AEC0")),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    elements.append(t_obs)

    doc.build(elements)
    buffer.seek(0)
    return buffer

# --- FORMULÁRIO DO CLIENTE ---
with st.form("form_especificacao", clear_on_submit=False):
    col1, col2 = st.columns(2)
    with col1:
        nf = st.text_input("Número da Nota Fiscal (NF)*")
        cliente = st.text_input("Razão Social do Cliente*")
        part_info = st.text_input("Código da Peça / Part Info*")
    
    with col2:
        normas_padrao = ["API 6A", "ASTM A370", "NACE MR0175", "CQI-9", "OUTRA"]
        norma_principal = st.selectbox("Norma Principal*", normas_padrao)
        revisao = st.text_input("Revisão da Norma", value="Atual")
        
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        dureza_min = st.number_input("Dureza Mínima (HBW)", min_value=0, value=180)
    with col_d2:
        dureza_max = st.number_input("Dureza Máxima (HBW)", min_value=0, value=220)
        
    observacoes = st.text_area("Observações Técnicas Adicionais")

    submitted = st.form_submit_button(" Confirmar e Gerar Ficha Técnica")

# --- PROCESSAMENTO DO ENVIO ---
if submitted:
    if not nf or not cliente or not part_info:
        st.error("Por favor, preencha todos os campos obrigatórios (*).")
    else:
        # Gera o código de rastreabilidade único
        now = datetime.now()
        data_str = now.strftime("%Y-%m-%d %H:%M:%S")
        codigo_rastreio = f"TT-{now.strftime('%Y%m%d%H%M')}-{nf.strip()}"

        dados_registro = {
            "Data_Hora": data_str,
            "Codigo_Rastreio": codigo_rastreio,
            "NF": nf,
            "Cliente": cliente,
            "Part_Info": part_info,
            "Norma_Principal": norma_principal,
            "Revisao": revisao,
            "Dureza_Min": dureza_min,
            "Dureza_Max": dureza_max,
            "Observacoes": observacoes
        }

        # 1. Salvar no Google Sheets
        try:
            df_existente = conn.read(worksheet="Página1", ttl=0)
            df_novo = pd.DataFrame([dados_registro])
            df_atualizado = pd.concat([df_existente, df_novo], ignore_index=True)
            conn.update(worksheet="Página1", data=df_atualizado)
            st.success(f"Dados salvos com sucesso! Código de Rastreio: {codigo_rastreio}")
        except Exception as e:
            st.warning("Dados gerados, porém houve uma oscilação na gravação do Google Sheets.")

        # 2. Gerar PDF da Ficha Técnica
        pdf_bytes = gerar_pdf_ficha(dados_registro)

        # 3. Disponibilizar botão de Download
        st.download_button(
            label="📄 Baixar Ficha Técnica (PDF)",
            data=pdf_bytes,
            file_name=f"Ficha_Tecnica_{codigo_rastreio}.pdf",
            mime="application/pdf"
        )