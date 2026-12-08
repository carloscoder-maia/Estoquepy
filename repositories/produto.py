from sqlalchemy import select
from sqlalchemy.orm import Session

from models.produto import Produto
from schemas.produto import ProdutoCreate, ProdutoUpdate


class ProdutoRepository:

    # Cadastrar produto
    def criar(self, db: Session, dados: ProdutoCreate):
        produto = Produto(
            **dados.model_dump(),
            quantidade=0
        )

        db.add(produto)
        db.flush()
        db.refresh(produto)

        return produto

    # Listar produtos
    def listar(self, db: Session):
        consulta = select(Produto).order_by(Produto.id)

        return db.scalars(consulta).all()

    # Buscar produto por ID
    def buscar_por_id(self, db: Session, produto_id: int):
        return db.get(Produto, produto_id)

    # Buscar produto por SKU
    def buscar_por_sku(self, db: Session, sku: str):
        consulta = select(Produto).where(
            Produto.sku == sku
        )

        return db.scalars(consulta).first()

    # Buscar produtos por nome
    def buscar_por_nome(self, db: Session, nome: str):
        consulta = select(Produto).where(
            Produto.nome.ilike(f"%{nome}%")
        ).order_by(Produto.id)

        return db.scalars(consulta).all()

    # Buscar produtos por categoria
    def buscar_por_categoria(
        self, db: Session, categoria_id: int
    ):
        consulta = select(Produto).where(
            Produto.categoria_id == categoria_id
        ).order_by(Produto.id)

        return db.scalars(consulta).all()

    # Buscar produtos por fornecedor
    def buscar_por_fornecedor(
        self, db: Session, fornecedor_id: int
    ):
        consulta = select(Produto).where(
            Produto.fornecedor_id == fornecedor_id
        ).order_by(Produto.id)

        return db.scalars(consulta).all()

    # Listar produtos com estoque baixo
    def listar_estoque_baixo(self, db: Session):
        consulta = select(Produto).where(
            Produto.quantidade <= Produto.estoque_minimo
        ).order_by(Produto.quantidade)

        return db.scalars(consulta).all()

    # Buscar produto com bloqueio de registro
    def buscar_para_movimentacao(self, db: Session, produto_id: int):
        consulta = (
            select(Produto)
            .where(Produto.id == produto_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return db.scalars(consulta).first()

    # Atualizar produto
    def atualizar(
        self,
        db: Session,
        produto: Produto,
        dados: ProdutoUpdate
    ):
        for campo, valor in dados.model_dump(
            exclude_unset=True
        ).items():
            setattr(produto, campo, valor)

        db.flush()
        db.refresh(produto)

        return produto

    # Atualizar quantidade em estoque
    def atualizar_quantidade(
        self,
        db: Session,
        produto: Produto,
        quantidade: int
    ):
        produto.quantidade = quantidade

        db.flush()
        db.refresh(produto)

        return produto

    # Excluir produto
    def excluir(self, db: Session, produto: Produto):
        db.delete(produto)
        db.flush()