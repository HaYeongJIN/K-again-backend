from datetime import datetime, timedelta
import secrets

from sqlalchemy.orm import Session

from app.auth.entities.naver_auth_transaction import (
    NaverLoginExchange,
    NaverOAuthState,
)


class AuthTransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def issue_naver_state(self, expires_in_seconds: int, client: str = "android") -> str:
        state = f"{client}.{secrets.token_urlsafe(32)}"
        self._delete_expired_states()
        self.db.add(
            NaverOAuthState(
                value=state,
                expires_at=datetime.utcnow() + timedelta(seconds=expires_in_seconds),
            )
        )
        self.db.commit()
        return state

    def consume_naver_state(self, state: str) -> bool:
        transaction = (
            self.db.query(NaverOAuthState)
            .filter(NaverOAuthState.value == state)
            .first()
        )
        if transaction is None:
            return False

        expires_at = transaction.expires_at
        self.db.delete(transaction)
        self.db.commit()
        return expires_at > datetime.utcnow()

    def issue_naver_exchange_code(
        self,
        user_id: int,
        expires_in_seconds: int,
    ) -> str:
        code = secrets.token_urlsafe(32)
        self._delete_expired_exchange_codes()
        self.db.add(
            NaverLoginExchange(
                code=code,
                user_id=user_id,
                expires_at=datetime.utcnow() + timedelta(seconds=expires_in_seconds),
            )
        )
        self.db.commit()
        return code

    def consume_naver_exchange_code(self, code: str) -> int | None:
        transaction = (
            self.db.query(NaverLoginExchange)
            .filter(NaverLoginExchange.code == code)
            .first()
        )
        if transaction is None:
            return None

        expires_at = transaction.expires_at
        user_id = transaction.user_id
        self.db.delete(transaction)
        self.db.commit()
        if expires_at <= datetime.utcnow():
            return None
        return user_id

    def _delete_expired_states(self) -> None:
        self.db.query(NaverOAuthState).filter(
            NaverOAuthState.expires_at <= datetime.utcnow()
        ).delete()
        self.db.commit()

    def _delete_expired_exchange_codes(self) -> None:
        self.db.query(NaverLoginExchange).filter(
            NaverLoginExchange.expires_at <= datetime.utcnow()
        ).delete()
        self.db.commit()
