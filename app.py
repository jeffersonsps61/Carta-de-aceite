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
st.set_page_config(page_title="Engenharia - Especificação Técnica", layout="wide")

st.title("⚙️ Sistema da Qualidade - Engenharia / Especificação Técnica")
st.caption("Preencha os dados de especificação técnica conforme os requisitos da Ordem de Tratamento Térmico.")

# --- CONEXÃO COM GOOGLE SHEETS ---
conn = st.connection("gsheets", type=GSheetsConnection)

# --- FUNÇÃO PARA GERAR O PDF DA FICHA TÉCNICA COMPLETA ---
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
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=13, leading=15, alignment=1, textColor=colors.HexColor("#1A365D"))
    section_style = ParagraphStyle('SecStyle', parent=styles['Heading2'], fontSize=10, leading=12, textColor=colors.HexColor("#1A365D"), spaceBefore=8, spaceAfter=4)
    cell_style = ParagraphStyle('CellStyle', parent=styles['Normal'], fontSize=8, leading=10)
    cell_bold = ParagraphStyle('CellBold', parent=styles['Normal'], fontSize=8, leading=10, fontName="Helvetica-Bold")

    # Gerar QR Code para o Número de Rastreio
    qr = qrcode.QRCode(box_size=3, border=1)
    qr.add_data(dados['Codigo_Rastreio'])
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    
    qr_buffer = io.BytesIO()
    img_qr.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    qr_img_reportlab = Image(qr_buffer, width=55, height=55)

    # Cabeçalho da Ficha
    header_data = [
        [Paragraph("<b>UNIFORJA - SISTEMA DA QUALIDADE</b><br/>Ordem & Especificação de Tratamento Térmico", title_style), qr_img_reportlab]
    ]
    header_table = Table(header_data, colWidths=[490, 60])
    header_table.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (1,0), (1,0), 'RIGHT')]))
    elements.append(header_table)
    elements.append(Spacer(1, 8))

    # Identificação & Rastreio
    rastreio_data = [
        [Paragraph("<b>CÓDIGO DE RASTREIO:</b>", cell_bold), Paragraph(f"<font color='#C53030'><b>{dados['Codigo_Rastreio']}</b></font>", cell_style),
         Paragraph("<b>NF:</b>", cell_bold), Paragraph(dados['NF'], cell_style),
         Paragraph("<b>CLIENTE:</b>", cell_bold), Paragraph(dados['Cliente'], cell_style)]
    ]
    t_rastreio = Table(rastreio_data, colWidths=[110, 150, 30, 80, 50, 130])
    t_rastreio.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('PADDING', (0,0), (-1,-1), 4)
    ]))
    elements.append(t_rastreio)

    # Seção 1: Especificação Geral
    elements.append(Paragraph("<b>1. ESPECIFICAÇÃO & NORMAS</b>", section_style))
    spec_data = [
        [Paragraph("<b>Norma Principal:</b>", cell_bold), Paragraph(f"{dados['Norma']} (Rev: {dados['Revisao_Norma']})", cell_style), Paragraph("<b>Part Info / BOM:</b>", cell_bold), Paragraph(dados['Part_Info'], cell_style)],
        [Paragraph("<b>Aplicação:</b>", cell_bold), Paragraph(dados['Aplicacao'], cell_style), Paragraph("<b>Tipo Inspeção:</b>", cell_bold), Paragraph(dados['Tipo_Inspecao'], cell_style)],
        [Paragraph("<b>Normas Supl.:</b>", cell_bold), Paragraph(f"1: {dados['Norma_Supl_1']} | 2: {dados['Norma_Supl_2']}", cell_style), Paragraph("<b>Espessuras (Unif):</b>", cell_bold), Paragraph(f"Min: {dados['Espessura_Min']} / Max: {dados['Espessura_Max']} mm", cell_style)]
    ]
    t_spec = Table(spec_data, colWidths=[90, 185, 90, 185])
    t_spec.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_spec)

    # Seção 2: Material & Tratamento Térmico
    elements.append(Paragraph("<b>2. MATERIAL & TRATAMENTO TÉRMICO</b>", section_style))
    mat_data = [
        [Paragraph("<b>Material:</b>", cell_bold), Paragraph(dados['Material'], cell_style), Paragraph("<b>Norma Ref.:</b>", cell_bold), Paragraph(dados['Norma_Ref_Mat'], cell_style)],
        [Paragraph("<b>Produto / PSL:</b>", cell_bold), Paragraph(f"{dados['Produto']} (PSL: {dados['PSL']})", cell_style), Paragraph("<b>Dimensões QTC:</b>", cell_bold), Paragraph(f"{dados['Dim_QTC_1']} x {dados['Dim_QTC_2']} x {dados['Dim_QTC_3']} mm", cell_style)],
        [Paragraph("<b>Ciclos TT Exigidos:</b>", cell_bold), Paragraph(dados['Ciclos_TT'], cell_style), Paragraph("<b>Controles:</b>", cell_bold), Paragraph(f"Forno API: {dados['Forno_API']} | Debastar: {dados['Debastar_Antes_Tempera']}", cell_style)]
    ]
    t_mat = Table(mat_data, colWidths=[90, 185, 90, 185])
    t_mat.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_mat)

    # Seção 3: Propriedades Mecânicas Exigidas
    elements.append(Paragraph("<b>3. PROPRIEDADES MECÂNICAS EXIGIDAS</b>", section_style))
    prop_data = [
        [Paragraph("<b>Dureza Requerida:</b>", cell_bold), Paragraph(f"{dados['Dureza_Min']} - {dados['Dureza_Max']} {dados['Unidade_Dureza']}", cell_style), Paragraph("<b>Objetivada:</b>", cell_bold), Paragraph(f"{dados['Dureza_Min_Obj']} - {dados['Dureza_Max_Obj']} {dados['Unidade_Dureza']}", cell_style)],
        [Paragraph("<b>Lim. Escoamento:</b>", cell_bold), Paragraph(f"Min: {dados['Escoam_Min']} / Max: {dados['Escoam_Max']}", cell_style), Paragraph("<b>Lim. Resistência:</b>", cell_bold), Paragraph(f"Min: {dados['Resist_Min']} / Max: {dados['Resist_Max']}", cell_style)],
        [Paragraph("<b>Impacto Charpy:</b>", cell_bold), Paragraph(f"Temp: {dados['Temp_Impacto']}°C | Entalho: {dados['Tipo_Entalho']}", cell_style), Paragraph("<b>Energia Mínima:</b>", cell_bold), Paragraph(f"Indiv: {dados['Energia_Min_Indiv']}J | Média: {dados['Energia_Min_Media']}J", cell_style)]
    ]
    t_prop = Table(prop_data, colWidths=[90, 185, 90, 185])
    t_prop.setStyle(TableStyle([('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 3)]))
    elements.append(t_prop)

    # Observações
    elements.append(Spacer(1, 5))
    obs_data = [
        [Paragraph("<b>Observações Técnicas / Exigências Adicionais:</b>", cell_bold)],
        [Paragraph(dados['Observacoes'] if dados['Observacoes'] else "Nenhuma observação informada.", cell_style)]
    ]
    t_obs = Table(obs_data, colWidths=[550])
    t_obs.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor("#EDF2F7")), ('BOX', (0,0), (-1,-1), 0.5, colors.gray), ('PADDING', (0,0), (-1,-1), 4)]))
    elements.append(t_obs)

    doc.build(elements)
    buffer.seek(0)
    return buffer

# --- FORMULÁRIO INTERATIVO DIVIDIDO EM ABAS ---
with st.form("form_especificacao_completa", clear_on_submit=False):

    tab_spec, tab_mat, tab_tt, tab_prop = st.tabs([
        "📋 Especificação & Normas", 
        "🧪 Material & Química", 
        "🔥 Tratamento Térmico", 
        "💪 Propriedades Mecânicas"
    ])

    # --- ABA 1: ESPECIFICAÇÃO & NORMAS ---
    with tab_spec:
        st.subheader("Dados Cadastrais e Normas Técnicas")
        c1, c2, c3 = st.columns(3)
        with c1:
            nf = st.text_input("Nota Fiscal (NF)*")
            cliente = st.text_input("Cliente / Razão Social*")
            part_info = st.text_input("Part Info / BOM*")
        with c2:
            tipo_norma = st.selectbox("Tipo Norma", ["API", "ASTM", "ISO", "SAE", "DIN", "OUTRA"])
            norma = st.text_input("Norma Principal*", value="API 6A")
            revisao_norma = st.text_input("Revisão Norma", value="21st Ed.")
        with c3:
            aplicacao = st.text_input("Aplicação", value="Subsea / Surface")
            tipo_inspecao = st.selectbox("Tipo Inspeção", ["Nível 1", "Nível 2", "Nível 3", "PSL 1", "PSL 2", "PSL 3", "PSL 4"])
            data_geracao = st.date_input("Data de Geração", datetime.now())

        st.markdown("---")
        st.caption("Normas Suplementares")
        cs1, cs2, cs3, cs4 = st.columns(4)
        with cs1:
            norma_supl_1 = st.text_input("Norma Suplementar 1")
            rev_supl_1 = st.text_input("Rev. Supl. 1")
        with cs2:
            norma_supl_2 = st.text_input("Norma Suplementar 2")
            rev_supl_2 = st.text_input("Rev. Supl. 2")
        with cs3:
            norma_supl_3 = st.text_input("Norma Suplementar 3")
            rev_supl_3 = st.text_input("Rev. Supl. 3")
        with cs4:
            norma_supl_4 = st.text_input("Norma Suplementar 4")
            rev_supl_4 = st.text_input("Rev. Supl. 4")

        st.markdown("---")
        st.caption("Ensaios Solicitados & Espessuras")
        ce1, ce2, ce3, ce4 = st.columns(4)
        with ce1:
            ens_tracao = st.selectbox("Tração", ["SIM", "NÃO"])
            ens_impacto = st.selectbox("Impacto", ["SIM", "NÃO"])
            ens_micro = st.selectbox("Microestrutura", ["SIM", "NÃO"])
        with ce2:
            ens_microinc = st.selectbox("Microinclusão", ["SIM", "NÃO"])
            ens_tga = st.selectbox("TGA", ["SIM", "NÃO"])
            ens_check_quim = st.selectbox("Check Química", ["SIM", "NÃO"])
        with ce3:
            ens_us = st.selectbox("Ultrassom (US)", ["SIM", "NÃO"])
            ens_pm = st.selectbox("Part. Magnética (PM)", ["SIM", "NÃO"])
            ens_lp = st.selectbox("Líq. Penetrante (LP)", ["SIM", "NÃO"])
        with ce4:
            espessura_min = st.number_input("Espessura Min (Unif)", value=0.0)
            espessura_max = st.number_input("Espessura Max (Unif)", value=0.0)
            ens_jato = st.selectbox("Jato", ["SIM", "NÃO"])

    # --- ABA 2: MATERIAL & QUÍMICA ---
    with tab_mat:
        st.subheader("Composição Química e Requisitos do Aço")
        cm1, cm2, cm3 = st.columns(3)
        with cm1:
            material = st.text_input("Material / Liga*", value="AISI 4140")
            condicao_fornec = st.text_input("Condição de Fornecimento", value="Laminado / Forjado")
        with cm2:
            norma_ref_mat = st.text_input("Norma de Referência do Material")
            usinas_qualificadas = st.text_input("Usinas Qualificadas")
        with cm3:
            rev_mat = st.text_input("Revisão Norma Material")
            certificacao = st.text_input("Exigência de Certificação", value="EN 10204 3.1")

        st.markdown("---")
        st.caption("Composição Química (Faixas Mínimas e Máximas em %)")
        cq1, cq2, cq3, cq4, cq5 = st.columns(5)
        with cq1:
            c_min = st.number_input("C Min", value=0.38, format="%.3f")
            c_max = st.number_input("C Max", value=0.43, format="%.3f")
            mn_min = st.number_input("Mn Min", value=0.75, format="%.3f")
            mn_max = st.number_input("Mn Max", value=1.00, format="%.3f")
        with cq2:
            si_min = st.number_input("Si Min", value=0.15, format="%.3f")
            si_max = st.number_input("Si Max", value=0.35, format="%.3f")
            cr_min = st.number_input("Cr Min", value=0.80, format="%.3f")
            cr_max = st.number_input("Cr Max", value=1.10, format="%.3f")
        with cq3:
            mo_min = st.number_input("Mo Min", value=0.15, format="%.3f")
            mo_max = st.number_input("Mo Max", value=0.25, format="%.3f")
            p_max = st.number_input("P Max", value=0.025, format="%.3f")
            s_max = st.number_input("S Max", value=0.025, format="%.3f")
        with cq4:
            ni_max = st.number_input("Ni Max", value=0.25, format="%.3f")
            v_max = st.number_input("V Max", value=0.05, format="%.3f")
            ceq_max = st.number_input("Ceq Max", value=0.00, format="%.3f")
        with cq5:
            pcm_max = st.number_input("Pcm Max", value=0.00, format="%.3f")

    # --- ABA 3: TRATAMENTO TÉRMICO ---
    with tab_tt:
        st.subheader("Parâmetros do Processo Térmico")
        ct1, ct2, ct3 = st.columns(3)
        with ct1:
            produto = st.text_input("Produto / Tipo de Peça")
            psl = st.selectbox("PSL", ["N/A", "PSL 1", "PSL 2", "PSL 3", "PSL 4"])
        with ct2:
            dim_1 = st.number_input("Dimensão 1 (mm)", value=0.0)
            dim_2 = st.number_input("Dimensão 2 (mm)", value=0.0)
        with ct3:
            dim_qtc_1 = st.number_input("Dimensão Máx QTC 1 (mm)", value=0.0)
            dim_qtc_2 = st.number_input("Dimensão Máx QTC 2 (mm)", value=0.0)

        st.markdown("---")
        st.caption("Controles do Forno e Operação")
        ct_opt1, ct_opt2, ct_opt3 = st.columns(3)
        with ct_opt1:
            debastar = st.selectbox("Debastar Antes da Têmpera?", ["NÃO", "SIM"])
        with ct_opt2:
            forno_api = st.selectbox("Forno Qualificado API 6A?", ["SIM", "NÃO"])
        with ct_opt3:
            desempenar_frio = st.selectbox("Desempenar a Frio Permitido?", ["NÃO", "SIM"])

        st.markdown("---")
        st.caption("Ciclos Técnicos Requeridos")
        ciclos_selecionados = st.multiselect(
            "Selecione os Ciclos Obrigatórios",
            ["Normalização", "Têmpera em Água", "Têmpera em Óleo", "Revenimento", "Alívio de Tensões", "Solubilização"],
            default=["Têmpera em Água", "Revenimento"]
        )

    # --- ABA 4: PROPRIEDADES MECÂNICAS ---
    with tab_prop:
        st.subheader("Requisitos Mecânicos e Ensaios")
        
        st.markdown("**Dureza**")
        cd1, cd2, cd3, cd4 = st.columns(4)
        with cd1:
            unid_dureza = st.selectbox("Unidade Dureza", ["HBW", "HRC", "HV"])
            dureza_min = st.number_input("Dureza Min", value=217)
        with cd2:
            dureza_max = st.number_input("Dureza Max", value=238)
            qtde_pontos_dureza = st.number_input("Qtde Pontos", value=3)
        with cd3:
            dureza_min_obj = st.number_input("Dureza Min Objetivada", value=220)
        with cd4:
            dureza_max_obj = st.number_input("Dureza Max Objetivada", value=235)

        st.markdown("---")
        st.markdown("**Ensaio de Tração**")
        ctr1, ctr2, ctr3, ctr4 = st.columns(4)
        with ctr1:
            esc_min = st.number_input("Limite Escoamento Min (MPa)", value=550.0)
            esc_max = st.number_input("Limite Escoamento Max (MPa)", value=0.0)
        with ctr2:
            res_min = st.number_input("Limite Resistência Min (MPa)", value=750.0)
            res_max = st.number_input("Limite Resistência Max (MPa)", value=0.0)
        with ctr3:
            along_min = st.number_input("Alongamento Min (%)", value=18.0)
            red_area_min = st.number_input("Redução de Área Min (%)", value=40.0)
        with ctr4:
            dir_ensaio = st.selectbox("Direção do Ensaio", ["Longitudinal", "Transversal", "Tangencial"])
            qtde_cps = st.number_input("Qtde Cored/CPS", value=1)

        st.markdown("---")
        st.markdown("**Ensaio de Impacto (Charpy V-Notch)**")
        ci1, ci2, ci3, ci4 = st.columns(4)
        with ci1:
            temp_impacto = st.number_input("Temperatura Ensaio (°C)", value=-46)
            tipo_entalho = st.selectbox("Tipo de Entalho", ["V", "U"])
        with ci2:
            energ_indiv = st.number_input("Energia Min Individual (J)", value=34)
            energ_media = st.number_input("Energia Min Média (J)", value=42)
        with ci3:
            exp_lateral = st.number_input("Expansão Lateral Min (mm)", value=0.38)
            pct_fratura = st.number_input("% Fratura Frágil Max", value=0)
        with ci4:
            qtde_baterias = st.number_input("Qtde Baterias", value=1)

        st.markdown("---")
        observacoes = st.text_area("Observações Técnicas / Exigências do Cliente (Texto Livre)")

    submitted = st.form_submit_button(" Confirmar e Gerar Ficha Técnica")

# --- PROCESSAMENTO E GRAVAÇÃO DOS DADOS ---
if submitted:
    if not nf or not cliente or not part_info or not norma:
        st.error("Por favor, preencha os campos obrigatórios marcados com (*): NF, Cliente, Part Info e Norma Principal.")
    else:
        now = datetime.now()
        data_str = now.strftime("%Y-%m-%d %H:%M:%S")
        codigo_rastreio = f"TT-{now.strftime('%Y%m%d%H%M')}-{nf.strip()}"

        dados_registro = {
            "Data_Hora": data_str,
            "Codigo_Rastreio": codigo_rastreio,
            "NF": nf,
            "Cliente": cliente,
            "Part_Info": part_info,
            "Tipo_Norma": tipo_norma,
            "Norma": norma,
            "Revisao_Norma": revisao_norma,
            "Aplicacao": aplicacao,
            "Tipo_Inspecao": tipo_inspecao,
            "Norma_Supl_1": norma_supl_1,
            "Norma_Supl_2": norma_supl_2,
            "Espessura_Min": espessura_min,
            "Espessura_Max": espessura_max,
            "Material": material,
            "Norma_Ref_Mat": norma_ref_mat,
            "Produto": produto,
            "PSL": psl,
            "Dim_QTC_1": dim_qtc_1,
            "Dim_QTC_2": dim_qtc_2,
            "Dim_QTC_3": dim_qtc_3,
            "Debastar_Antes_Tempera": debastar,
            "Forno_API": forno_api,
            "Ciclos_TT": ", ".join(ciclos_selecionados),
            "Unidade_Dureza": unid_dureza,
            "Dureza_Min": dureza_min,
            "Dureza_Max": dureza_max,
            "Dureza_Min_Obj": dureza_min_obj,
            "Dureza_Max_Obj": dureza_max_obj,
            "Escoam_Min": esc_min,
            "Escoam_Max": esc_max,
            "Resist_Min": res_min,
            "Resist_Max": res_max,
            "Temp_Impacto": temp_impacto,
            "Tipo_Entalho": tipo_entalho,
            "Energia_Min_Indiv": energ_indiv,
            "Energia_Min_Media": energ_media,
            "Observacoes": observacoes
        }

        # 1. Tentar gravar na planilha do Google Sheets
        try:
            df_existente = conn.read(ttl=0)
            df_novo = pd.DataFrame([dados_registro])
            df_atualizado = pd.concat([df_existente, df_novo], ignore_index=True)
            conn.update(data=df_atualizado)
            st.success(f"Ficha cadastrada com sucesso! Código de Rastreio: {codigo_rastreio}")
        except Exception as e:
            st.warning("A Ficha Técnica em PDF foi gerada com sucesso! (Nota: verifique a conexão com o Google Sheets).")

        # 2. Gerar arquivo PDF da Ficha
        pdf_bytes = gerar_pdf_ficha(dados_registro)

        # 3. Botão para Download
        st.download_button(
            label="📄 Baixar Ficha Técnica / Ordem de TT (PDF)",
            data=pdf_bytes,
            file_name=f"Ficha_Tecnica_{codigo_rastreio}.pdf",
            mime="application/pdf"
        )