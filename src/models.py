from decimal import Decimal
from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class Pessoa(Base):
    __tablename__ = "pessoa"
    pessoa_id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(120), nullable=False)
    cpf = Column(String(14), unique=True)
    endereco = Column(String(200), nullable=False)
    contatos = relationship("ContatoPessoa", back_populates="pessoa", cascade="all, delete-orphan")
    cliente = relationship("Cliente", back_populates="pessoa", uselist=False)
    funcionario = relationship("Funcionario", back_populates="pessoa", uselist=False)


class TipoContato(Base):
    __tablename__ = "tipo_contato"
    tipo_contato_id = Column(Integer, primary_key=True, autoincrement=True)
    descricao = Column(String(40), nullable=False, unique=True)
    contatos = relationship("ContatoPessoa", back_populates="tipo_contato")


class ContatoPessoa(Base):
    __tablename__ = "contato_pessoa"
    contato_id = Column(Integer, primary_key=True, autoincrement=True)
    pessoa_id = Column(Integer, ForeignKey("pessoa.pessoa_id", ondelete="CASCADE"), nullable=False)
    tipo_contato_id = Column(Integer, ForeignKey("tipo_contato.tipo_contato_id"), nullable=False)
    descricao = Column(String(120), nullable=False)
    pessoa = relationship("Pessoa", back_populates="contatos")
    tipo_contato = relationship("TipoContato", back_populates="contatos")
    __table_args__ = (UniqueConstraint("pessoa_id", "tipo_contato_id", "descricao"),)


class Cliente(Base):
    __tablename__ = "cliente"
    cliente_id = Column(Integer, primary_key=True, autoincrement=True)
    pessoa_id = Column(Integer, ForeignKey("pessoa.pessoa_id"), nullable=False, unique=True)
    pessoa = relationship("Pessoa", back_populates="cliente")
    carros = relationship("Carro", back_populates="cliente")
    vendas = relationship("Venda", back_populates="cliente")
    animais = relationship("Animal", back_populates="cliente")
    atendimentos = relationship("AtendimentoPet", back_populates="cliente")
    ordens = relationship("OSMecanica", back_populates="cliente")


class Funcionario(Base):
    __tablename__ = "funcionario"
    funcionario_id = Column(Integer, primary_key=True, autoincrement=True)
    pessoa_id = Column(Integer, ForeignKey("pessoa.pessoa_id"), nullable=False, unique=True)
    comissao = Column(Numeric(10, 2), nullable=False, default=Decimal("0"), server_default="0")
    pessoa = relationship("Pessoa", back_populates="funcionario")
    __table_args__ = (CheckConstraint("comissao >= 0"),)


class TipoServico(Base):
    __tablename__ = "tipo_servico"
    tipo_servico_id = Column(Integer, primary_key=True, autoincrement=True)
    descricao = Column(String(40), nullable=False, unique=True)
    servicos = relationship("Servico", back_populates="tipo_servico")


class Servico(Base):
    __tablename__ = "servico"
    servico_id = Column(Integer, primary_key=True, autoincrement=True)
    nome_servico = Column(String(100), nullable=False)
    descricao = Column(Text, nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)
    tipo_servico_id = Column(Integer, ForeignKey("tipo_servico.tipo_servico_id"), nullable=False)
    tipo_servico = relationship("TipoServico", back_populates="servicos")
    __table_args__ = (CheckConstraint("preco >= 0"),)


class Carro(Base):
    __tablename__ = "carro"
    carro_id = Column(Integer, primary_key=True, autoincrement=True)
    cliente_id = Column(Integer, ForeignKey("cliente.cliente_id"), nullable=False)
    placa = Column(String(10), nullable=False, unique=True)
    modelo = Column(String(100), nullable=False)
    cor = Column(String(40), nullable=False)
    cliente = relationship("Cliente", back_populates="carros")


class Lavacao(Base):
    __tablename__ = "lavacao"
    id_lavacao = Column(Integer, primary_key=True, autoincrement=True)
    carro_id = Column(Integer, ForeignKey("carro.carro_id"), nullable=False)
    hora_chegada = Column(DateTime, nullable=False)
    data_hora_entrega = Column(DateTime, nullable=False)
    preco = Column(Numeric(10, 2))
    status = Column(String(20), nullable=False, default="EM_ANDAMENTO")


class Animal(Base):
    __tablename__ = "animal"
    animal_id = Column(Integer, primary_key=True, autoincrement=True)
    cliente_id = Column(Integer, ForeignKey("cliente.cliente_id"), nullable=False)
    nome = Column(String(100), nullable=False)
    especie = Column(String(50), nullable=False)
    raca = Column(String(80), nullable=False)
    sexo = Column(String(15), nullable=False)
    cliente = relationship("Cliente", back_populates="animais")


class AtendimentoPet(Base):
    __tablename__ = "atendimento_pet"
    id_atendimento = Column(Integer, primary_key=True, autoincrement=True)
    cliente_id = Column(Integer, ForeignKey("cliente.cliente_id"), nullable=False)
    animal_id = Column(Integer, ForeignKey("animal.animal_id"), nullable=False)
    hora_chegada = Column(DateTime, nullable=False)
    hora_retirada = Column(DateTime)
    cliente = relationship("Cliente", back_populates="atendimentos")


class ServicoAtendimentoPet(Base):
    __tablename__ = "servico_atendimento_pet"
    id_servico_atendimento = Column(Integer, primary_key=True, autoincrement=True)
    id_atendimento = Column(Integer, ForeignKey("atendimento_pet.id_atendimento", ondelete="CASCADE"), nullable=False)
    servico_id = Column(Integer, ForeignKey("servico.servico_id"), nullable=False)
    funcionario_id = Column(Integer, ForeignKey("funcionario.funcionario_id"), nullable=False)
    preco_cobrado = Column(Numeric(10, 2), nullable=False)


class Produto(Base):
    __tablename__ = "produto"
    id_produto = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)
    qtd_atual = Column(Integer, nullable=False, default=0)
    __table_args__ = (CheckConstraint("preco >= 0"), CheckConstraint("qtd_atual >= 0"))


class LocalVenda(Base):
    __tablename__ = "local_venda"
    local_id = Column(Integer, primary_key=True, autoincrement=True)
    descricao = Column(String(60), nullable=False, unique=True)


class Venda(Base):
    __tablename__ = "venda"
    id_venda = Column(Integer, primary_key=True, autoincrement=True)
    cliente_id = Column(Integer, ForeignKey("cliente.cliente_id"))
    carro_id = Column(Integer, ForeignKey("carro.carro_id"))
    data = Column(Date, nullable=False)
    hora = Column(Time, nullable=False)
    local_id = Column(Integer, ForeignKey("local_venda.local_id"), nullable=False)
    cliente = relationship("Cliente", back_populates="vendas")


class ItemVenda(Base):
    __tablename__ = "item_venda"
    id_venda = Column(Integer, ForeignKey("venda.id_venda", ondelete="CASCADE"), primary_key=True)
    id_produto = Column(Integer, ForeignKey("produto.id_produto"), primary_key=True)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Numeric(10, 2), nullable=False)


class Abastecimento(Base):
    __tablename__ = "abastecimento"
    id_entrega = Column(Integer, primary_key=True, autoincrement=True)
    produto_id = Column(Integer, ForeignKey("produto.id_produto"), nullable=False)
    qtd_produto = Column(Integer, nullable=False)
    data_entrega = Column(Date, nullable=False)


class OSMecanica(Base):
    __tablename__ = "os_mecanica"
    id_osm = Column(Integer, primary_key=True, autoincrement=True)
    carro_id = Column(Integer, ForeignKey("carro.carro_id"), nullable=False)
    cliente_id = Column(Integer, ForeignKey("cliente.cliente_id"), nullable=False)
    hora_entrada = Column(DateTime, nullable=False)
    hora_saida = Column(DateTime)
    cliente = relationship("Cliente", back_populates="ordens")


class ProdutoAdquirido(Base):
    __tablename__ = "produto_adquirido"
    id_produto_adquirido = Column(Integer, primary_key=True, autoincrement=True)
    id_osm = Column(Integer, ForeignKey("os_mecanica.id_osm", ondelete="CASCADE"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produto.id_produto"), nullable=False)
    funcionario_id = Column(Integer, ForeignKey("funcionario.funcionario_id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)


class ServicoRealizado(Base):
    __tablename__ = "servico_realizado"
    id_servico_realizado = Column(Integer, primary_key=True, autoincrement=True)
    id_osm = Column(Integer, ForeignKey("os_mecanica.id_osm", ondelete="CASCADE"), nullable=False)
    funcionario_id = Column(Integer, ForeignKey("funcionario.funcionario_id"), nullable=False)
    servico_id = Column(Integer, ForeignKey("servico.servico_id"), nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)
    hora_inicio = Column(DateTime, nullable=False)
    hora_fim = Column(DateTime)
