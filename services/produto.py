from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.produto import Produto
from repositories.produto import ProdutoRepository
from schemas.produto import ProdutoCreate, ProdutoUpdate


class ProdutoDuplicadoError(ValueError):
    pass


class VinculoProdutoInvalidoError(ValueError):
    pass


class ProdutoNaoEncontradoError(LookupError):
    pass


class ProdutoService:
    def __init__(self) -> None:
        self.repository = ProdutoRepository()

    @contextmanager
    def _tratar_erros_de_gravacao(
        self, db: Session, dados: ProdutoCreate | ProdutoUpdate
    ) -> Iterator[None]:
        try:
            with db.begin_nested():
                yield
        except IntegrityError as erro:
            diagnostico = getattr(erro.orig, "diag", None)
            restricao = getattr(diagnostico, "constraint_name", None)

            if restricao == "produtos_sku_key":
                raise ProdutoDuplicadoError(
                    "Já existe um produto com esse SKU."
                ) from erro

            if restricao == "produtos_categoria_id_fkey":
                raise VinculoProdutoInvalidoError(
                    f"Categoria com ID {dados.categoria_id} não encontrada."
                ) from erro

            if restricao == "produtos_fornecedor_id_fkey":
                raise VinculoProdutoInvalidoError(
                    f"Fornecedor com ID {dados.fornecedor_id} não encontrado."
                ) from erro

            raise

    def criar(self, db: Session, dados: ProdutoCreate) -> Produto:
        with self._tratar_erros_de_gravacao(db, dados):
            produto = self.repository.criar(db, dados)

        return produto

    def listar(self, db: Session) -> list[Produto]:
        return list(self.repository.listar(db))

    def buscar_por_id(self, db: Session, produto_id: int) -> Produto:
        produto = self.repository.buscar_por_id(db, produto_id)

        if produto is None:
            raise ProdutoNaoEncontradoError(
                f"Produto com ID {produto_id} não encontrado."
            )

        return produto

    def buscar_por_sku(self, db: Session, sku: str) -> Produto:
        produto = self.repository.buscar_por_sku(db, sku)

        if produto is None:
            raise ProdutoNaoEncontradoError(
                f"Produto com SKU '{sku}' não encontrado."
            )

        return produto

    def buscar_por_nome(self, db: Session, nome: str) -> list[Produto]:
        return list(self.repository.buscar_por_nome(db, nome))

    def buscar_por_categoria(
        self, db: Session, categoria_id: int
    ) -> list[Produto]:
        return list(self.repository.buscar_por_categoria(db, categoria_id))

    def buscar_por_fornecedor(
        self, db: Session, fornecedor_id: int
    ) -> list[Produto]:
        return list(self.repository.buscar_por_fornecedor(db, fornecedor_id))

    def listar_estoque_baixo(self, db: Session) -> list[Produto]:
        return list(self.repository.listar_estoque_baixo(db))

    def atualizar(
        self, db: Session, produto_id: int, dados: ProdutoUpdate
    ) -> Produto:
        produto = self.buscar_por_id(db, produto_id)

        with self._tratar_erros_de_gravacao(db, dados):
            atualizado = self.repository.atualizar(db, produto, dados)

        return atualizado

    def excluir(self, db: Session, produto_id: int) -> None:
        produto = self.buscar_por_id(db, produto_id)
        self.repository.excluir(db, produto)