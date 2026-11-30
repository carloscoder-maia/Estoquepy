from sqlalchemy import select
from sqlalchemy.orm import Session

from models.usuario import Usuario
from schemas.usuario import UsuarioCreate, UsuarioUpdate
from schemas.usuario import UsuarioPermissaoUpdate


class UsuarioRepository:

    # Cadastrar usuário
    def criar(
        self,
        db: Session,
        dados: UsuarioCreate,
        senha_hash: str
    ):
        usuario = Usuario(
            nome=dados.nome,
            email=dados.email,
            senha_hash=senha_hash,
            permissao="operador",
            ativo=True
        )

        db.add(usuario)
        db.flush()
        db.refresh(usuario)

        return usuario

    # Listar usuários
    def listar(self, db: Session):
        consulta = select(Usuario).order_by(Usuario.id)

        return db.scalars(consulta).all()

    # Buscar usuário por ID
    def buscar_por_id(self, db: Session, usuario_id: int):
        return db.get(Usuario, usuario_id)

    # Buscar usuário por e-mail
    def buscar_por_email(self, db: Session, email: str):
        consulta = select(Usuario).where(
            Usuario.email == email
        )

        return db.scalars(consulta).first()

    # Buscar usuários por nome
    def buscar_por_nome(self, db: Session, nome: str):
        consulta = select(Usuario).where(
            Usuario.nome.ilike(f"%{nome}%")
        ).order_by(Usuario.id)

        return db.scalars(consulta).all()

    # Listar usuários ativos
    def listar_ativos(self, db: Session):
        consulta = select(Usuario).where(
            Usuario.ativo.is_(True)
        ).order_by(Usuario.id)

        return db.scalars(consulta).all()

    # Atualizar usuário
    def atualizar(
        self,
        db: Session,
        usuario: Usuario,
        dados: UsuarioUpdate
    ):
        for campo, valor in dados.model_dump(
            exclude_unset=True
        ).items():
            setattr(usuario, campo, valor)

        db.flush()
        db.refresh(usuario)

        return usuario

    # Atualizar senha
    def atualizar_senha(
        self,
        db: Session,
        usuario: Usuario,
        senha_hash: str
    ):
        usuario.senha_hash = senha_hash

        db.flush()
        db.refresh(usuario)

        return usuario

    # Atualizar permissões
    def atualizar_permissao(
        self,
        db: Session,
        usuario: Usuario,
        dados: UsuarioPermissaoUpdate
    ):
        usuario.permissao = dados.permissao
        usuario.ativo = dados.ativo

        db.flush()
        db.refresh(usuario)

        return usuario

    # Desativar usuário
    def desativar(self, db: Session, usuario: Usuario):
        usuario.ativo = False

        db.flush()
        db.refresh(usuario)

        return usuario