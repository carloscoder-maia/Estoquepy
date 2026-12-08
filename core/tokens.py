import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from jwt.exceptions import InvalidTokenError


class TokenInvalidoError(ValueError):
    pass


class TokenService:
    ALGORITMO = "HS256"
    DURACAO = timedelta(minutes=30)

    def __init__(self, chave: str) -> None:
        if len(chave.encode("utf-8")) < 32:
            raise ValueError("A chave JWT deve ter pelo menos 32 bytes.")

        self.chave = chave

    @classmethod
    def da_configuracao(cls) -> "TokenService":
        load_dotenv()
        return cls(os.getenv("JWT_SECRET_KEY", ""))

    def criar_token(self, usuario_id: int) -> str:
        if usuario_id <= 0:
            raise ValueError("O ID do usuário deve ser positivo.")

        agora = datetime.now(timezone.utc)

        return jwt.encode(
            {
                "sub": str(usuario_id),
                "iat": agora,
                "exp": agora + self.DURACAO,
            },
            self.chave,
            algorithm=self.ALGORITMO,
        )

    def obter_usuario_id(self, token: str) -> int:
        try:
            dados = jwt.decode(
                token,
                self.chave,
                algorithms=[self.ALGORITMO],
                options={"require": ["sub", "iat", "exp"]},
            )
            usuario_id = int(dados["sub"])
        except (InvalidTokenError, TypeError, ValueError) as erro:
            raise TokenInvalidoError("Token inválido ou expirado.") from erro

        if usuario_id <= 0:
            raise TokenInvalidoError("Token inválido ou expirado.")

        return usuario_id