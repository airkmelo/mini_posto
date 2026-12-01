import datetime as dt
from decimal import Decimal, InvalidOperation

import pandas as pd
import streamlit as st
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.sql.sqltypes import (
    Date,
    DateTime,
    Integer,
    Numeric,
    String,
    Text,
    Time,
)

from database import SessionLocal, engine
from models import (
    Base,
    Abastecimento,
    Animal,
    AtendimentoPet,
    Carro,
    Cliente,
    ContatoPessoa,
    Funcionario,
    ItemVenda,
    Lavacao,
    LocalVenda,
    OSMecanica,
    Pessoa,
    Produto,
    ProdutoAdquirido,
    Servico,
    ServicoAtendimentoPet,
    ServicoRealizado,
    TipoContato,
    TipoServico,
    Venda,
)


st.set_page_config(page_title="Sup Gas", page_icon="⛽", layout="wide")

ENTITY_MODELS = {
    "Pessoas": Pessoa,
    "Tipos de contato": TipoContato,
    "Contatos de pessoas": ContatoPessoa,
    "Clientes": Cliente,
    "Funcionários": Funcionario,
    "Tipos de serviço": TipoServico,
    "Serviços": Servico,
    "Carros": Carro,
    "Lavações": Lavacao,
    "Animais": Animal,
    "Atendimentos Pet": AtendimentoPet,
    "Serviços em atendimentos Pet": ServicoAtendimentoPet,
    "Produtos": Produto,
    "Locais de venda": LocalVenda,
    "Vendas": Venda,
    "Itens de venda": ItemVenda,
    "Abastecimentos": Abastecimento,
    "Ordens de serviço": OSMecanica,
    "Produtos adquiridos": ProdutoAdquirido,
    "Serviços realizados": ServicoRealizado,
}


@st.cache_resource
def initialize_database():
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        if session.query(TipoContato).count() == 0:
            session.add_all([TipoContato(descricao="telefone"), TipoContato(descricao="email")])
        if session.query(TipoServico).count() == 0:
            session.add_all([TipoServico(descricao="mecanico"), TipoServico(descricao="pet shop")])
        if session.query(LocalVenda).count() == 0:
            session.add_all([
                LocalVenda(descricao="Loja de Conveniencia"),
                LocalVenda(descricao="Drive Thru"),
            ])
        session.commit()


initialize_database()


def display_name(model: type, row) -> str:
    for name in ("nome", "nome_servico", "descricao", "placa", "cpf"):
        value = getattr(row, name, None)
        if value:
            return str(value)
    primary_key = sa_inspect(model).primary_key
    if primary_key:
        key = primary_key[0].key
        return f"{key}={getattr(row, key)}"
    return str(row)


def foreign_key_choices(session: Session, column):
    fk = next(iter(column.foreign_keys), None)
    if fk is None:
        return None
    table_name = fk.column.table.name
    for model in Base.registry.mappers:
        candidate = model.class_
        if candidate.__table__.name == table_name:
            rows = session.query(candidate).all()
            return {display_name(candidate, row): getattr(row, fk.column.key) for row in rows}
    return None


def form_value(column, key: str, current=None, widget_prefix: str = ""):
    label = column.comment or column.key.replace("_", " ").title()
    nullable = column.nullable
    value = getattr(current, key, None) if current is not None else None
    widget_key = f"{widget_prefix}_{key}"

    choices = foreign_key_choices(st.session_state.session, column)
    if choices is not None:
        if nullable:
            choices = {"(nenhum)": None, **choices}
        labels = list(choices.keys())
        index = 0
        if value is not None:
            for i, choice_value in enumerate(choices.values()):
                if choice_value == value:
                    index = i
                    break
        selected_label = st.selectbox(label, labels, index=index, key=widget_key)
        return column.key, choices.get(selected_label)

    type_impl = column.type
    if isinstance(type_impl, (DateTime,)):
        base = value or dt.datetime.now()
        date_value = st.date_input(label + " - data", value=base.date() if base else None, key=f"{widget_key}_date")
        time_value = st.time_input(label + " - hora", value=base.time().replace(microsecond=0) if base else dt.time(9, 0), key=f"{widget_key}_time")
        return column.key, dt.datetime.combine(date_value, time_value)
    if isinstance(type_impl, Date):
        base = value or dt.date.today()
        return column.key, st.date_input(label, value=base, key=widget_key)
    if isinstance(type_impl, Time):
        base = value or dt.time(9, 0)
        return column.key, st.time_input(label, value=base, key=widget_key)
    if isinstance(type_impl, Numeric):
        base = float(value) if value is not None else 0.0
        result = st.number_input(label, value=base, step=0.01, format="%.2f", key=widget_key)
        return column.key, Decimal(str(result))
    if isinstance(type_impl, Integer):
        base = int(value) if value is not None else 0
        result = st.number_input(label, value=base, step=1, key=widget_key)
        return column.key, int(result)
    if isinstance(type_impl, Text):
        return column.key, st.text_area(label, value=value or "", key=widget_key)
    if isinstance(type_impl, (String,)):
        max_chars = type_impl.length
        base = value or ""
        if "status" in column.key:
            status = st.selectbox(label, ["EM_ANDAMENTO", "CONCLUIDA", "CANCELADA"], index=["EM_ANDAMENTO", "CONCLUIDA", "CANCELADA"].index(base) if base in ["EM_ANDAMENTO", "CONCLUIDA", "CANCELADA"] else 0, key=widget_key)
            return column.key, status
        if "sexo" in column.key:
            sex = st.selectbox(label, ["Macho", "Femea", "Outro"], index=["Macho", "Femea", "Outro"].index(base) if base in ["Macho", "Femea", "Outro"] else 0, key=widget_key)
            return column.key, sex
        return column.key, st.text_input(label, value=base, max_chars=max_chars, key=widget_key)
    return column.key, st.text_input(label, value=str(value or ""), key=widget_key)


def primary_key_filter(session: Session, model, row):
    filters = []
    for column in sa_inspect(model).primary_key:
        filters.append(getattr(model, column.key) == getattr(row, column.key))
    return filters


st.title("⛽ Sup Gas")
st.caption("Sistema administrativo para conveniência, lavagem, pet shop e oficina")

if "session" not in st.session_state:
    st.session_state.session = SessionLocal()

selected_name = st.sidebar.selectbox("Entidade", list(ENTITY_MODELS.keys()))
model = ENTITY_MODELS[selected_name]
inspector = sa_inspect(model)

tab_list, tab_create = st.tabs(["Consultar / editar / excluir", "Cadastrar"])

with tab_list:
    session = st.session_state.session
    rows = session.query(model).all()
    if rows:
        data = []
        for row in rows:
            record = {}
            for column in inspector.columns:
                value = getattr(row, column.key)
                record[column.key] = str(value) if isinstance(value, (Decimal, dt.datetime, dt.date, dt.time)) else value
            data.append(record)
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        labels = [display_name(model, row) for row in rows]
        selected_label = st.selectbox(
            "Registro",
            labels,
            key=f"selected_row_{model.__tablename__}",
        )
        row = rows[labels.index(selected_label)]

        with st.expander("Editar registro"):
            with st.form("edit_form"):
                values = {}
                for column in inspector.columns:
                    if column.primary_key:
                        st.text_input(
                            column.key,
                            value=str(getattr(row, column.key)),
                            disabled=True,
                            key=f"edit_pk_{column.key}",
                        )
                        continue
                    row_key = "_".join(str(getattr(row, pk.key)) for pk in inspector.primary_key)
                    key, form_value_result = form_value(
                        column,
                        column.key,
                        row,
                        f"edit_{model.__tablename__}_{row_key}",
                    )
                    values[key] = form_value_result
                update = st.form_submit_button("Salvar alterações")
            if update:
                try:
                    for key, value in values.items():
                        setattr(row, key, value)
                    session.commit()
                    st.success("Registro atualizado.")
                    st.rerun()
                except (IntegrityError, ValueError) as error:
                    session.rollback()
                    st.error(f"Não foi possível atualizar: {error.orig if isinstance(error, IntegrityError) else error}")

        if st.button("Excluir registro", type="secondary"):
            try:
                session.delete(row)
                session.commit()
                st.success("Registro excluído.")
                st.rerun()
            except IntegrityError as error:
                session.rollback()
                st.error(f"Não foi possível excluir; existem registros vinculados. {error.orig}")
    else:
        st.info("Nenhum registro cadastrado.")

with tab_create:
    with st.form("create_form"):
        values = {}
        for column in inspector.columns:
            if column.primary_key:
                continue
            key, form_value_result = form_value(
                column,
                column.key,
                widget_prefix=f"create_{model.__tablename__}",
            )
            values[key] = form_value_result
        submitted = st.form_submit_button("Cadastrar")

    if submitted:
        try:
            new_row = model(**values)
            st.session_state.session.add(new_row)
            st.session_state.session.commit()
            st.success("Cadastro realizado.")
            st.rerun()
        except (IntegrityError, ValueError) as error:
            st.session_state.session.rollback()
            st.error(f"Não foi possível cadastrar: {error.orig if isinstance(error, IntegrityError) else error}")
