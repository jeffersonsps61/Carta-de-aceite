# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 12:50:28 2026

@author: jefferson.santos
"""

import streamlit as st
from streamlit_gsheets import GSheetsConnection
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
st.set_page_config(page_title="Engenharia - Especificação & Relatório", layout="wide")

st.title("⚙️ Sistema da Qualidade - Especificação & Cadastro Único")
st.caption("Preenchimento unificado para Ordem de Tratamento Térmico (OT) e Relatórios de Ensaio.")

# --- CONEXÃO COM GOOGLE SHEETS ---
conn = st.connection("gsheets", type=GSheetsConnection)

# --- FUNÇÃO PARA GERAR O PDF UNIFICADO ---
def gerar_pdf_ficha(dados):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter, 
        rightMargin=20, 
        leftMargin=20, 
        topMargin=20, 
        bottomMargin=20
    )
    elements = []
    styles = getSampleStyleSheet()

    # Estilos customizados
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=12, leading=14, alignment=1, textColor=colors.HexColor("#1A365D"))
    section_style = ParagraphStyle('SecStyle', parent=styles['Heading2'], fontSize=9, leading=11, textColor=colors.HexColor("#1A365D"), spaceBefore=6, spaceAfter=3)
    cell_style = ParagraphStyle('CellStyle', parent=styles['Normal'], fontSize=7.5, leading=9.5)
    cell_bold = ParagraphStyle('CellBold', parent=styles['Normal'], fontSize=7.5, leading=9.5, fontName="Helvetica-Bold")

    # QR Code
    qr = qrcode.QRCode(box_size=3, border=1)
    qr.add_data(dados['Codigo_Rastreio'])
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    
    qr_buffer = io.BytesIO()
    img_qr.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    qr_img = Image(qr_buffer, width=50, height=50)

    # Cabeçalho
    header_data = [
        [Paragraph("<b>UNIFORJA - SISTEMA DA QUALIDADE</b><br/>Especificação Unificada: OT & Relatório de Ensaios", title_style), qr_img]
    ]
    header_table = Table(header_data, colWidths=[490, 60])
    header_table.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (1,0), (1,0), 'RIGHT')]))
    elements.append(header_table)
    elements.append(Spacer(1, 6))

    # Identificação & Rastreio Rápido
    rastreio_data = [
        [Paragraph("<b>RASTREIO:</b>", cell_bold), Paragraph(f"<font color='#C53030'><b>{dados['Codigo_Rastreio']}</b></font>", cell_style),
         Paragraph("<b>NF:</b>", cell_bold), Paragraph(dados['NF'], cell_style),
         Paragraph("<b>OS:</b>", cell_bold), Paragraph(dados['OS'], cell_style),
         Paragraph("<b>CLIENTE:</b>", cell_bold), Paragraph(dados['Cliente'], cell_style)]
    ]
    t_rastreio = Table(rastreio_data, colWidths=[65, 120, 25, 75, 25, 75, 50, 115])
    t_rastreio.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('PADDING', (0,0), (-1,-1), 3)
    ]))
    elements.append(t_rastreio)

    # Seção 1: Dados Gerais & Material
    elements.append(Paragraph("<b>1. INFORMAÇÕES DO MATERIAL & RASTREABILIDADE DO RELATÓRIO</b>", section_style))
    spec_data = [
        [Paragraph("<b>Norma:</b>", cell_bold), Paragraph(f"{dados['Norma']} (Rev: {dados['Revisao_Norma']})", cell_style), Paragraph("<b>Produto (mm):</b>", cell_bold), Paragraph(dados['Produto_Dim'], cell_style)],
        [Paragraph("<b>Material / Usina:</b>", cell_bold), Paragraph(f"{dados['Material']} / {dados['Usina']}", cell_style), Paragraph("<b>Tipo CP (mm):</b>", cell_bold), Paragraph(dados['Tipo_CP'], cell_style)],
        [Paragraph("<b>Corrida / CE (%):</b>", cell_bold), Paragraph(f"{dados['Corrida']} (CE: {dados['CE_Pct']}%)", cell_style), Paragraph("<b>Quantidade:</b>", cell_bold), Paragraph(dados['Quantidade'], cell_style)]
    ]
    t_spec = Table(spec_data, colWidths=[90, 185, 90, 185])
    t_spec.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_spec)

    # Seção 2: Parâmetros do Tratamento Térmico
    elements.append(Paragraph("<b>2. ESPECIFICAÇÃO DE TRATAMENTO TÉRMICO E TEMPERATURAS</b>", section_style))
    tt_data = [
        [Paragraph("<b>Tratamentos Exigidos:</b>", cell_bold), Paragraph(dados['Ciclos_TT'], cell_style), Paragraph("<b>Forno API / Debastar:</b>", cell_bold), Paragraph(f"API: {dados['Forno_API']} | Debastar: {dados['Debastar']}", cell_style)],
        [Paragraph("<b>Normalização:</b>", cell_bold), Paragraph(f"{dados['Temp_Norm_Min']}°C a {dados['Temp_Norm_Max']}°C (Tempo: {dados['Tempo_Norm']}h)", cell_style), Paragraph("<b>Têmpera:</b>", cell_bold), Paragraph(f"{dados['Temp_Temp_Min']}°C a {dados['Temp_Temp_Max']}°C em {dados['Meio_Resfr']}", cell_style)],
        [Paragraph("<b>Revenimento:</b>", cell_bold), Paragraph(f"{dados['Temp_Rev_Min']}°C a {dados['Temp_Rev_Max']}°C (Tempo: {dados['Tempo_Rev']}h)", cell_style), Paragraph("<b>Alívio Tensões:</b>", cell_bold), Paragraph(f"{dados['Temp_Aliv_Min']}°C a {dados['Temp_Aliv_Max']}°C", cell_style)]
    ]
    t_tt = Table(tt_data, colWidths=[100, 175, 100, 175])
    t_tt.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_tt)

    # Seção 3: Requisitos de Ensaio de Tração e Impacto
    elements.append(Paragraph("<b>3. REQUISITOS ESPECIFICADOS DE PROPRIEDADES MECÂNICAS</b>", section_style))
    prop_data = [
        [Paragraph("<b>Tração (LE 0,2% / LR):</b>", cell_bold), Paragraph(f"LE ≥ {dados['LE_Spec']} MPa | LR ≥ {dados['LR_Spec']} MPa", cell_style), Paragraph("<b>Along / Estricção:</b>", cell_bold), Paragraph(f"AL ≥ {dados['AL_Spec']}% | RA ≥ {dados['RA_Spec']}%", cell_style)],
        [Paragraph("<b>Impacto Charpy:</b>", cell_bold), Paragraph(f"Temp: {dados['Temp_Impacto']}°C | Entalho: {dados['Tipo_Entalho']} ({dados['Orient_CP']})", cell_style), Paragraph("<b>Energia Min:</b>", cell_bold), Paragraph(f"Indiv ≥ {dados['Energia_Indiv_Spec']}J | Média ≥ {dados['Energia_Media_Spec']}J", cell_style)],
        [Paragraph("<b>Dureza Requerida:</b>", cell_bold), Paragraph(f"{dados['Dureza_Min']} - {dados['Dureza_Max']} {dados['Unid_Dureza']}", cell_style), Paragraph("<b>Descarte / Localiz:</b>", cell_bold), Paragraph(f"Descarte: {dados['Descarte_CP']} | Localiz: {dados['Localiz_CP']}", cell_style)]
    ]
    t_prop = Table(prop_data, colWidths=[110, 165, 100, 175])
    t_prop.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_prop)

    # Observações
    elements.append(Spacer(1, 4))
    obs_data = [
        [Paragraph("<b>Observações / Exigências do Cliente:</b>", cell_bold)],
        [Paragraph(dados['Observacoes'] if dados['Observacoes'] else "Nenhuma observação cadastrada.", cell_style)]
    ]
    t_obs = Table(obs_data, colWidths=[550])
    t_obs.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor("#EDF2F7")), ('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_obs)

    doc.build(elements)
    buffer.seek(0)
    return buffer

# --- FORMULÁRIO COMPLETO ---
with st.form("form_cadastro_unificado", clear_on_submit=False):

    tab_geral, tab_tt_temp, tab_tracao, tab_impacto = st.tabs([
        "📋 Dados Gerais & Relatório", 
        "🔥 Tratamento Térmico & Temperaturas", 
        "📐 Ensaio de Tração", 
        "🔨 Ensaio de Impacto & Dureza"
    ])

    # --- ABA 1: DADOS GERAIS E RELATÓRIO ---
    with tab_geral:
        st.subheader("Informações da Nota Fiscal e Rastreabilidade do Relatório")
        cg1, cg2, cg3 = st.columns(3)
        with cg1:
            nf = st.text_input("Nota Fiscal (Invoice Order)*")
            cliente = st.text_input("Cliente / Razão Social*")
            os = st.text_input("Ordem de Serviço (OS)")
        with cg2:
            norma = st.text_input("Norma (Specification)*", value="EM 09.67 REV.03")
            revisao_norma = st.text_input("Revisão da Norma", value="03")
            part_info = st.text_input("Part Info / BOM")
        with cg3:
            material = st.text_input("Material*", value="8630")
            usina = st.text_input("Usina (Steel Mill)", value="VILLARES METALS")
            corrida = st.text_input("Corrida (Heat)")

        st.markdown("---")
        st.caption("Detalhes das Peças e Corpos de Prova")
        cp1, cp2, cp3 = st.columns(3)
        with cp1:
            produto_dim = st.text_input("Produto / Dimensão (mm)", value="Ø 440 X 193/160/198")
            quantidade = st.text_input("Quantidade (PÇS + CP)", value="(02 + 01 + 01) PÇS + 01 CP")
        with cp2:
            tipo_cp = st.text_input("Tipo de Corpo de Prova (mm)", value="130 X 263 X 170")
            cev_pct = st.number_input("Carbono Equivalente - CE (%)", value=0.78, format="%.2f")
        with cp3:
            aplicacao = st.text_input("Aplicação", value="Subsea")
            tipo_inspecao = st.selectbox("Tipo de Inspeção", ["Nível 1", "Nível 2", "Nível 3", "PSL 1", "PSL 2", "PSL 3"])

    # --- ABA 2: TRATAMENTO TÉRMICO E TEMPERATURAS ---
    with tab_tt_temp:
        st.subheader("Parâmetros do Processo e Faixas de Temperatura Exigidas")
        
        ciclos_selecionados = st.multiselect(
            "Tratamentos Térmicos Requeridos",
            ["Normalização", "Têmpera", "Revenimento", "Alívio de Tensões", "Solubilização"],
            default=["Normalização", "Têmpera", "Revenimento"]
        )
        
        co1, co2, co3 = st.columns(3)
        with co1:
            forno_api = st.selectbox("Forno Qualificado API 6A?", ["SIM", "NÃO"])
        with co2:
            debastar = st.selectbox("Debastar Antes da Têmpera?", ["NÃO", "SIM"])
        with co3:
            meio_resfr = st.selectbox("Meio de Resfriamento na Têmpera", ["Água", "Óleo", "Polímero", "Ar"])

        st.markdown("---")
        st.markdown("**Temperaturas Solicitadas pelo Cliente (°C) e Tempos**")
        ct1, ct2, ct3 = st.columns(3)
        
        with ct1:
            st.caption("Normalização")
            temp_norm_min = st.number_input("Temp Min Norm (°C)", value=880)
            temp_norm_max = st.number_input("Temp Max Norm (°C)", value=920)
            tempo_norm = st.number_input("Tempo Patamar Norm (h)", value=4.0)
            
        with ct2:
            st.caption("Têmpera")
            temp_temp_min = st.number_input("Temp Min Têmpera (°C)", value=850)
            temp_temp_max = st.number_input("Temp Max Têmpera (°C)", value=890)
            tempo_temp = st.number_input("Tempo Patamar Têmpera (h)", value=4.0)

        with ct3:
            st.caption("Revenimento")
            temp_rev_min = st.number_input("Temp Min Rev (°C)", value=600)
            temp_rev_max = st.number_input("Temp Max Rev (°C)", value=650)
            tempo_rev = st.number_input("Tempo Patamar Rev (h)", value=6.0)

        st.caption("Alívio de Tensões (Se Aplicável)")
        ca1, ca2 = st.columns(2)
        with ca1:
            temp_aliv_min = st.number_input("Temp Min Alívio (°C)", value=0)
        with ca2:
            temp_aliv_max = st.number_input("Temp Max Alívio (°C)", value=0)

    # --- ABA 3: ENSAIO DE TRAÇÃO ---
    with tab_tracao:
        st.subheader("Especificações do Ensaio de Tração (Conforme IT-17 / ASTM A370)")
        ct_r1, ct_r2, ct_r3 = st.columns(3)
        
        with ct_r1:
            le_spec = st.number_input("LE 0,2% Especificado (MPa) ≥", value=517)
            lr_spec = st.number_input("LR Especificado (MPa) ≥", value=655)
        with ct_r2:
            al_spec = st.number_input("Alongamento Especificado (%) ≥", value=17)
            ra_spec = st.number_input("Estricção Especificada (%) ≥", value=35)
        with ct_r3:
            orient_cp = st.selectbox("Orientação do CP", ["Longitudinal", "Transversal", "Tangencial"])
            metodo_prep_tracao = st.text_input("Método Preparação CP Tração", value="ASTM A370-23 – Fig. 5")

        descarte_cp = st.text_input("Localização / Descarte do CP Tração", value="T/4")

    # --- ABA 4: ENSAIO DE IMPACTO & DUREZA ---
    with tab_impacto:
        st.subheader("Especificações do Ensaio de Impacto Charpy (Conforme IT-16) e Dureza")
        
        ci1, ci2, ci3 = st.columns(3)
        with ci1:
            temp_impacto = st.number_input("Temperatura do Teste Impacto (°C)", value=-18)
            tipo_entalho = st.selectbox("Tipo de Entalho", ["V-Notch", "U-Notch"])
        with ci2:
            energ_indiv_spec = st.number_input("Energia Min Individual (J) ≥", value=20)
            energ_media_spec = st.number_input("Energia Min Média (J) ≥", value=27)
        with ci3:
            dim_cp_impacto = st.text_input("Dimensão CP Impacto (mm)", value="10 x 10 x 55 mm")
            localiz_cp = st.text_input("Localização Entalho", value="T/4")

        st.markdown("---")
        st.markdown("**Dureza**")
        cd1, cd2, cd3 = st.columns(3)
        with cd1:
            unid_dureza = st.selectbox("Unidade Dureza", ["HBW", "HRC", "HV"])
        with cd2:
            dureza_min = st.number_input("Dureza Mínima", value=217)
        with cd3:
            dureza_max = st.number_input("Dureza Máxima", value=238)

        st.markdown("---")
        observacoes = st.text_area("Observações Técnicas / Exigências do Cliente")

    submitted = st.form_submit_button(" Confirmar e Gerar Documentação Única")

# --- PROCESSAMENTO E ENVIO ---
if submitted:
    if not nf or not cliente or not norma or not material:
        st.error("Por favor, preencha os campos obrigatórios (*): NF, Cliente, Norma e Material.")
    else:
        now = datetime.now()
        data_str = now.strftime("%Y-%m-%d %H:%M:%S")
        codigo_rastreio = f"TT-{now.strftime('%Y%m%d%H%M')}-{nf.strip()}"

        dados_registro = {
            "Data_Hora": data_str,
            "Codigo_Rastreio": codigo_rastreio,
            "NF": nf,
            "Cliente": cliente,
            "OS": os,
            "Norma": norma,
            "Revisao_Norma": revisao_norma,
            "Part_Info": part_info,
            "Material": material,
            "Usina": usina,
            "Corrida": corrida,
            "Produto_Dim": produto_dim,
            "Quantidade": quantidade,
            "Tipo_CP": tipo_cp,
            "CE_Pct": cev_pct,
            "Aplicacao": aplicacao,
            "Tipo_Inspecao": tipo_inspecao,
            "Ciclos_TT": ", ".join(ciclos_selecionados),
            "Forno_API": forno_api,
            "Debastar": debastar,
            "Meio_Resfr": meio_resfr,
            "Temp_Norm_Min": temp_norm_min,
            "Temp_Norm_Max": temp_norm_max,
            "Tempo_Norm": tempo_norm,
            "Temp_Temp_Min": temp_temp_min,
            "Temp_Temp_Max": temp_temp_max,
            "Tempo_Temp": tempo_temp,
            "Temp_Rev_Min": temp_rev_min,
            "Temp_Rev_Max": temp_rev_max,
            "Tempo_Rev": tempo_rev,
            "Temp_Aliv_Min": temp_aliv_min,
            "Temp_Aliv_Max": temp_aliv_max,
            "LE_Spec": le_spec,
            "LR_Spec": lr_spec,
            "AL_Spec": al_spec,
            "RA_Spec": ra_spec,
            "Orient_CP": orient_cp,
            "Metodo_Prep_Tracao": metodo_prep_tracao,
            "Descarte_CP": descarte_cp,
            "Temp_Impacto": temp_impacto,
            "Tipo_Entalho": tipo_entalho,
            "Energia_Indiv_Spec": energ_indiv_spec,
            "Energia_Media_Spec": energ_media_spec,
            "Dim_CP_Impacto": dim_cp_impacto,
            "Localiz_CP": localiz_cp,
            "Unid_Dureza": unid_dureza,
            "Dureza_Min": dureza_min,
            "Dureza_Max": dureza_max,
            "Observacoes": observacoes
        }

        # 1. Enviar ao Google Sheets
        try:
            df_existente = conn.read(ttl=0)
            df_novo = pd.DataFrame([dados_registro])
            df_atualizado = pd.concat([df_existente, df_novo], ignore_index=True)
            conn.update(data=df_atualizado)
            st.success(f"Cadastro gravado com sucesso! Rastreio: {codigo_rastreio}")
        except Exception as e:
            st.warning("Gerando Ficha Técnica localmente. Verifique a conexão com o Google Sheets.")

        # 2. Gerar PDF
        pdf_bytes = gerar_pdf_ficha(dados_registro)

        # 3. Botão para Download
        st.download_button(
            label="📄 Baixar Ficha Unificada / OT (PDF)",
            data=pdf_bytes,
            file_name=f"Ficha_Unificada_{codigo_rastreio}.pdf",
            mime="application/pdf"
        )