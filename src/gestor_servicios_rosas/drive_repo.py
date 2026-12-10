"""Subida y búsqueda de comprobantes en Google Drive."""
from __future__ import annotations

import logging
import mimetypes
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

logger = logging.getLogger(__name__)

SCOPES: list[str] = ["https://www.googleapis.com/auth/drive"]


class DriveRepo:
    """Encapsula Drive API v3. No sabe nada de Sheets ni de parseo."""

    def __init__(self, creds_path: str, folder_id: str) -> None:
        """Autentica con el mismo JSON de Service Account y apunta a carpeta fija."""
        try:
            creds = service_account.Credentials.from_service_account_file(
                creds_path, scopes=SCOPES
            )
            self._service = build("drive", "v3", credentials=creds)
            self._folder_id = folder_id
        except (FileNotFoundError, ValueError, HttpError) as exc:
            raise RuntimeError(f"No se pudo inicializar Drive: {exc}") from exc

    def get_existing_name_to_id(self) -> dict[str, str]:
        """Retorna dict drive_name -> file_id para no duplicar uploads si falló el append a Sheets."""
        mapping: dict[str, str] = {}
        page_token: str | None = None
        try:
            while True:
                resp = (
                    self._service.files()
                    .list(
                        q=f"'{self._folder_id}' in parents and trashed = false",
                        fields="files(id, name), nextPageToken",
                        pageSize=1000,
                        pageToken=page_token,
                    )
                    .execute()
                )
                files = resp.get("files", [])
                for f in files:
                    name = str(f.get("name", ""))
                    fid = str(f.get("id", ""))
                    if name and fid:
                        mapping[name] = fid
                page_token = resp.get("nextPageToken")
                if not page_token:
                    break
        except HttpError as exc:
            raise RuntimeError(f"Fallo listado Drive en carpeta {self._folder_id}: {exc}") from exc
        logger.info("Existen %d archivos en Drive", len(mapping))
        return mapping

    def upload_file(self, local_path: Path, drive_name: str) -> str:
        """Sube un archivo y retorna su file_id."""
        mime, _ = mimetypes.guess_type(str(local_path))
        media = MediaFileUpload(str(local_path), mimetype=mime or "application/octet-stream", resumable=False)
        body: dict[str, object] = {"name": drive_name, "parents": [self._folder_id]}
        try:
            created = self._service.files().create(body=body, media_body=media, fields="id").execute()
        except HttpError as exc:
            raise RuntimeError(f"Fallo upload Drive {local_path} -> {drive_name}: {exc}") from exc
        file_id = str(created.get("id", ""))
        logger.info("Subido a Drive %s -> %s id=%s", local_path, drive_name, file_id)
        return file_id

    @staticmethod
    def file_id_to_view_url(file_id: str) -> str:
        """Convierte file_id a link clicable sin hacer público el archivo."""
        return f"https://drive.google.com/file/d/{file_id}/view"