"""Bind Curator callers to the project configured by the trusted local host."""

import hashlib
import hmac
import re
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints

_Name = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,80}$")]
_Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
_TOKEN = re.compile(r"[A-Za-z0-9_-]{43,128}")


class CuratorError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        self.status, self.detail = status, detail


class _AgentPermissions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    allow_admit: StrictBool = False
    allow_acquire: StrictBool = False


class _AccessFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project: _Name
    portal_key: _Digest
    agents: dict[_Name, _Digest] = Field(default_factory=dict, max_length=32)
    portal_can_admit: StrictBool = True
    portal_can_acquire: StrictBool = True
    agent_permissions: dict[_Name, _AgentPermissions] = Field(
        default_factory=dict, max_length=32
    )


@dataclass(frozen=True)
class Caller:
    project: str
    key: str
    allow_admit: bool = False
    allow_acquire: bool = False


class CuratorAccess:
    def __init__(self, path: Path | None) -> None:
        self.path = path

    def _configuration(self) -> _AccessFile:
        if self.path is None:
            raise CuratorError(503, "本机工作区尚未配置 Curator 访问。")
        try:
            with self.path.open("rb") as source:
                raw = source.read(16385)
            if len(raw) > 16384:
                raise ValueError("Oversized access file")
            config = _AccessFile.model_validate_json(raw)
            if len(set(config.agents.values())) != len(config.agents):
                raise ValueError("Duplicate agent credential")
            return config
        except (OSError, ValueError) as exc:
            raise CuratorError(503, "Curator 工作区授权配置不可用。") from exc

    @staticmethod
    def _sign(config: _AccessFile, nonce: str) -> str:
        return hmac.digest(
            bytes.fromhex(config.portal_key),
            f"{config.project}:{nonce}".encode(),
            "sha256",
        ).hex()

    def open_portal(self, existing: str | None) -> str:
        config = self._configuration()
        if existing and self._portal(config, existing):
            return existing
        nonce = secrets.token_urlsafe(32)
        return f"{nonce}.{self._sign(config, nonce)}"

    def _portal(self, config: _AccessFile, token: str) -> Caller | None:
        nonce, _, signature = token.partition(".")
        if _TOKEN.fullmatch(nonce) and re.fullmatch(r"[a-f0-9]{64}", signature):
            if hmac.compare_digest(signature, self._sign(config, nonce)):
                return Caller(
                    config.project,
                    f"portal:{nonce}",
                    config.portal_can_admit,
                    config.portal_can_acquire,
                )
        return None

    def authorize(self, authorization: str | None, cookie: str | None) -> Caller:
        config = self._configuration()
        if authorization is not None:
            scheme, _, token = authorization.partition(" ")
            if scheme.lower() == "bearer" and _TOKEN.fullmatch(token):
                digest = hashlib.sha256(token.encode()).hexdigest()
                for agent, expected in config.agents.items():
                    if hmac.compare_digest(digest, expected):
                        permissions = config.agent_permissions.get(agent)
                        return Caller(
                            config.project,
                            f"agent:{agent}",
                            permissions is not None and permissions.allow_admit,
                            permissions is not None and permissions.allow_acquire,
                        )
        elif cookie and (caller := self._portal(config, cookie)):
            return caller
        raise CuratorError(401, "Curator 调用方凭据缺失、无效或已撤权。")
