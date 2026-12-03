import pandas as pd
import streamlit as st

from config import COL_V, format_brl


def _fmt_dfc(v: float) -> str:
    """Formato de DFC: milhar com ponto, sem centavos, negativo entre parênteses."""
    txt = f"{abs(v):,.0f}".replace(",", ".")
    return f"({txt})" if round(v) < 0 else txt


def tabela_variacao_mensal(df_saidas_all: pd.DataFrame, df_rec_all: pd.DataFrame) -> pd.DataFrame:
    """Entradas, saídas e variação de caixa por mês (todas as categorias, sem filtro de grupo)."""
    ent = df_rec_all.groupby('Mes_Ano')[COL_V].sum()
    sai = df_saidas_all[df_saidas_all['Eh_Saida']].groupby('Mes_Ano')[COL_V].sum()
    meses = sorted(set(ent.index) | set(sai.index), key=lambda x: pd.to_datetime(x, format='%m/%Y'))
    tab = pd.DataFrame(
        {'Entradas': ent.reindex(meses, fill_value=0), 'Saídas': sai.reindex(meses, fill_value=0)}
    )
    tab['Variação de Caixa'] = tab['Entradas'] + tab['Saídas']
    tab = tab.T
    tab['Total'] = tab.sum(axis=1)
    return tab


def _render_variacao_mensal(df_saidas_all, df_rec_all):
    tab = tabela_variacao_mensal(df_saidas_all, df_rec_all)
    if tab.empty:
        return
    st.markdown("#### Variação de Caixa Mês a Mês")
    cab = "".join(f"<th style='padding:6px 10px;text-align:right'>{c}</th>" for c in tab.columns)
    linhas = ""
    for nome, row in tab.iterrows():
        negrito = "font-weight:700;" if nome == 'Variação de Caixa' else ""
        cels = "".join(
            f"<td style='padding:6px 10px;text-align:right;{negrito}"
            f"color:{'#FF4B4B' if round(v) < 0 else 'inherit'}'>{_fmt_dfc(v)}</td>"
            for v in row
        )
        linhas += f"<tr><td style='padding:6px 10px;{negrito}white-space:nowrap'>{nome.upper()}</td>{cels}</tr>"
    st.markdown(
        f"<div style='overflow-x:auto'><table style='width:100%;border-collapse:collapse;font-size:0.85rem'>"
        f"<tr><th></th>{cab}</tr>{linhas}</table></div>",
        unsafe_allow_html=True,
    )


def render(df, df_rec, meses_sel: list, df_saidas_all=None, df_rec_all=None):
    label = ", ".join(meses_sel) if meses_sel else "Geral"
    st.markdown(f"### Análise Financeira: {label}")

    v_ent = df_rec[COL_V].sum()
    v_sai = abs(df[df['Eh_Saida']][COL_V].sum())
    resultado = v_ent - v_sai
    cor = "#FF4B4B" if resultado < 0 else "#00D1FF"

    col1, col2 = st.columns(2)
    col1.metric("Entrou no Período", format_brl(v_ent))
    col2.metric("Saiu no Período", format_brl(v_sai))

    st.markdown("#### Saldo Líquido")
    st.markdown(f"<h2 style='color: {cor};'>{format_brl(resultado)}</h2>", unsafe_allow_html=True)

    chart_df = pd.DataFrame({'Valores': [v_ent, v_sai], 'Tipo': ['Entradas', 'Saídas']}).set_index('Tipo')
    st.bar_chart(chart_df, color="#00D1FF")

    if df_saidas_all is not None and df_rec_all is not None:
        st.write("---")
        _render_variacao_mensal(df_saidas_all, df_rec_all)
