from datetime import datetime
from typing import Literal

from sqlalchemy.orm import Session

from models.movimentacao import Movimentacao
from repositories.movimentacao import MovimentacaoRepository
from repositories.produto import ProdutoRepository
from repositories.usuario import UsuarioRepository
from schemas.movimentacao import MovimentacaoCreate
from services.produto import ProdutoNaoEncontradoError
from services.usuario import UsuarioNaoEncontradoError


class EstoqueInsuficienteError(ValueError):
    pass


class UsuarioInativoError(ValueError):
    pass


class MovimentacaoNaoEncontradaError(LookupError):
    pass


class MovimentacaoService:
    def __init__(self) -> None:
        self.repository = MovimentacaoRepository()
        self.produto_repository = ProdutoRepository()
        self.usuario_repository = UsuarioRepository()

    def registrar(
        self, db: Session, dados: MovimentacaoCreate, usuario_id: int
    ) -> Movimentacao:
        with db.begin_nested():
            usuario = self.usuario_repository.buscar_por_id(db, usuario_id)
            if usuario is None:
                raise UsuarioNaoEncontradoError(
                    f"Usuário com ID {usuario_id} não encontrado."
                )

            if not usuario.ativo:
                raise UsuarioInativoError(
                    "Usuário inativo não pode registrar movimentações."
                )

            produto = self.produto_repository.buscar_para_movimentacao(
                db, dados.produto_id
            )
            if produto is None:
                raise ProdutoNaoEncontradoError(
                    f"Produto com ID {dados.produto_id} não encontrado."
                )

            if dados.tipo == "entrada":
                novo_saldo = produto.quantidade + dados.quantidade
            else:
                novo_saldo = produto.quantidade - dados.quantidade
                if novo_saldo < 0:
                    raise EstoqueInsuficienteError(
                        f"Estoque insuficiente. Disponível: {produto.quantidade}."
                    )

            self.produto_repository.atualizar_quantidade(db, produto, novo_saldo)
            return self.repository.criar(db, dados, usuario_id)

    def listar(self, db: Session) -> list[Movimentacao]:
        return list(self.repository.listar(db))

    def buscar_por_id(
        self, db: Session, movimentacao_id: int
    ) -> Movimentacao:
        movimentacao = self.repository.buscar_por_id(db, movimentacao_id)

        if movimentacao is None:
            raise MovimentacaoNaoEncontradaError(
                f"Movimentação com ID {movimentacao_id} não encontrada."
            )

        return movimentacao

    def buscar_por_produto(
        self, db: Session, produto_id: int
    ) -> list[Movimentacao]:
        return list(self.repository.buscar_por_produto(db, produto_id))

    def buscar_por_usuario(
        self, db: Session, usuario_id: int
    ) -> list[Movimentacao]:
        return list(self.repository.buscar_por_usuario(db, usuario_id))

    def buscar_por_tipo(
        self, db: Session, tipo: Literal["entrada", "saida"]
    ) -> list[Movimentacao]:
        return list(self.repository.buscar_por_tipo(db, tipo))

    def buscar_por_periodo(
        self, db: Session, data_inicio: datetime, data_fim: datetime
    ) -> list[Movimentacao]:
        return list(
            self.repository.buscar_por_periodo(db, data_inicio, data_fim)
        )