import os
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class DriveSync:
    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    
    def __init__(self):
        self.service = self._authenticate()
        self.folder_id = getattr(settings, 'GOOGLE_DRIVE_FOLDER_ID', None)
    
    def _authenticate(self):
        """Autentica con Google Drive API"""
        creds = None
        token_path = os.path.join(settings.BASE_DIR, 'token.json')
        credentials_path = os.path.join(settings.BASE_DIR, 'credentials.json')
        
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if os.path.exists(credentials_path):
                    flow = InstalledAppFlow.from_client_secrets_file(
                        credentials_path, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                else:
                    logger.error("Archivo credentials.json no encontrado")
                    return None
            
            with open(token_path, 'w') as token:
                token.write(creds.to_json())
        
        return build('drive', 'v3', credentials=creds)
    
    def create_folder(self, name, parent_id=None):
        """Crea carpeta en Google Drive"""
        try:
            file_metadata = {
                'name': name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_id:
                file_metadata['parents'] = [parent_id]
            
            folder = self.service.files().create(body=file_metadata, fields='id').execute()
            return folder.get('id')
            
        except Exception as e:
            logger.error(f"Error creando carpeta en Drive: {e}")
            return None
    
    def upload_file(self, file_path, filename=None, folder_id=None):
        """Sube archivo a Google Drive"""
        try:
            if not filename:
                filename = os.path.basename(file_path)
            
            file_metadata = {'name': filename}
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            elif self.folder_id:
                file_metadata['parents'] = [self.folder_id]
            
            # Determinar tipo MIME
            mime_type = self._get_mime_type(file_path)
            media = MediaFileUpload(file_path, mimetype=mime_type)
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink'
            ).execute()
            
            logger.info(f"Archivo subido a Drive: {filename}")
            return file.get('id'), file.get('webViewLink')
            
        except Exception as e:
            logger.error(f"Error subiendo archivo a Drive: {e}")
            return None, None
    
    def sync_reports(self):
        """Sincroniza reportes locales con Google Drive"""
        try:
            reports_dir = os.path.join(settings.MEDIA_ROOT, 'reportes')
            
            if not os.path.exists(reports_dir):
                return
            
            # Crear carpeta de reportes si no existe
            if not self.folder_id:
                self.folder_id = self.create_folder('Reportes Mi Tienda')
            
            # Subir archivos nuevos
            for filename in os.listdir(reports_dir):
                file_path = os.path.join(reports_dir, filename)
                
                if os.path.isfile(file_path):
                    # Verificar si ya existe en Drive
                    if not self._file_exists_in_drive(filename):
                        file_id, link = self.upload_file(file_path, filename, self.folder_id)
                        if file_id:
                            logger.info(f"Reporte sincronizado: {filename}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sincronizando reportes: {e}")
            return False
    
    def _file_exists_in_drive(self, filename):
        """Verifica si archivo existe en Drive"""
        try:
            query = f"name='{filename}' and parents in '{self.folder_id}'"
            results = self.service.files().list(q=query).execute()
            items = results.get('files', [])
            return len(items) > 0
            
        except Exception as e:
            logger.error(f"Error verificando archivo en Drive: {e}")
            return False
    
    def _get_mime_type(self, file_path):
        """Determina tipo MIME del archivo"""
        extension = os.path.splitext(file_path)[1].lower()
        
        mime_types = {
            '.pdf': 'application/pdf',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg'
        }
        
        return mime_types.get(extension, 'application/octet-stream')
    
    def share_file(self, file_id, email, role='reader'):
        """Comparte archivo con usuario específico"""
        try:
            permission = {
                'type': 'user',
                'role': role,
                'emailAddress': email
            }
            
            self.service.permissions().create(
                fileId=file_id,
                body=permission
            ).execute()
            
            logger.info(f"Archivo compartido con {email}")
            return True
            
        except Exception as e:
            logger.error(f"Error compartiendo archivo: {e}")
            return False

class DropboxSync:
    """Integración con Dropbox como alternativa"""
    
    def __init__(self):
        self.access_token = getattr(settings, 'DROPBOX_ACCESS_TOKEN', '')
        self.app_key = getattr(settings, 'DROPBOX_APP_KEY', '')
        self.app_secret = getattr(settings, 'DROPBOX_APP_SECRET', '')
    
    def upload_file(self, file_path, dropbox_path):
        """Sube archivo a Dropbox"""
        try:
            import dropbox
            
            dbx = dropbox.Dropbox(self.access_token)
            
            with open(file_path, 'rb') as f:
                dbx.files_upload(f.read(), dropbox_path, mode=dropbox.files.WriteMode.overwrite)
            
            # Crear enlace compartido
            shared_link = dbx.sharing_create_shared_link(dropbox_path)
            
            logger.info(f"Archivo subido a Dropbox: {dropbox_path}")
            return shared_link.url
            
        except Exception as e:
            logger.error(f"Error subiendo a Dropbox: {e}")
            return None
    
    def sync_reports(self):
        """Sincroniza reportes con Dropbox"""
        try:
            reports_dir = os.path.join(settings.MEDIA_ROOT, 'reportes')
            
            if not os.path.exists(reports_dir):
                return
            
            for filename in os.listdir(reports_dir):
                file_path = os.path.join(reports_dir, filename)
                dropbox_path = f'/reportes/{filename}'
                
                if os.path.isfile(file_path):
                    self.upload_file(file_path, dropbox_path)
            
            return True
            
        except Exception as e:
            logger.error(f"Error sincronizando con Dropbox: {e}")
            return False