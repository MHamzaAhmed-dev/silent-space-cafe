"""
Django Storage backend for Supabase Storage (REST API).

Uses Python's standard library (urllib) to avoid adding heavy SDK dependencies
in serverless environments like Vercel. The privileged service role key stays
strictly server-side and is never returned in URLs or error messages.
"""
from io import BytesIO
from pathlib import PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class SupabaseStorage(Storage):
    """Store uploaded media files in a Supabase Storage bucket."""

    def __init__(self, supabase_url=None, service_key=None, bucket=None, public_url=None, timeout=20):
        self.supabase_url = (supabase_url or getattr(settings, 'SUPABASE_URL', '')).rstrip('/')
        self.service_key = service_key or getattr(settings, 'SUPABASE_SECRET_KEY', '') or getattr(settings, 'SUPABASE_SERVICE_ROLE_KEY', '')
        self.bucket = bucket or getattr(settings, 'SUPABASE_STORAGE_BUCKET', 'cafe-media')
        self.public_url = (public_url or getattr(settings, 'SUPABASE_STORAGE_PUBLIC_URL', '')).rstrip('/')
        self.timeout = timeout
        if not self.supabase_url or not self.service_key or not self.bucket:
            raise ImproperlyConfigured(
                'SupabaseStorage requires SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, and SUPABASE_STORAGE_BUCKET.'
            )

    def _headers(self, content_type=None, upsert=False):
        headers = {
            'Authorization': f'Bearer {self.service_key}',
            'apikey': self.service_key,
        }
        if content_type:
            headers['Content-Type'] = content_type
        if upsert:
            headers['x-upsert'] = 'true'
        return headers

    def _object_url(self, name):
        clean_name = quote(name.lstrip('/'), safe='/')
        return f'{self.supabase_url}/storage/v1/object/{quote(self.bucket)}/{clean_name}'

    def _public_object_url(self, name):
        clean_name = quote(name.lstrip('/'), safe='/')
        base = self.public_url or f'{self.supabase_url}/storage/v1/object/public/{quote(self.bucket)}'
        return f'{base}/{clean_name}'

    def get_available_name(self, name, max_length=None):
        path = PurePosixPath(name.replace('\\', '/'))
        if not self.exists(str(path)):
            return str(path)
        return str(path.with_name(f'{path.stem}-{uuid4().hex[:8]}{path.suffix}'))

    def _save(self, name, content):
        clean_name = name.replace('\\', '/').lstrip('/')
        content.seek(0)
        data = content.read()
        content_type = getattr(content, 'content_type', None) or 'application/octet-stream'
        req = Request(
            self._object_url(clean_name),
            data=data,
            headers=self._headers(content_type=content_type, upsert=False),
            method='POST',
        )
        try:
            with urlopen(req, timeout=self.timeout):
                return clean_name
        except HTTPError as exc:
            raise OSError(f'Supabase Storage upload failed with HTTP {exc.code}.') from None
        except URLError:
            raise OSError('Supabase Storage is unreachable.') from None

    def _open(self, name, mode='rb'):
        req = Request(self._object_url(name), headers=self._headers(), method='GET')
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                return ContentFile(resp.read(), name=name)
        except HTTPError as exc:
            raise FileNotFoundError(f'Media object not found in Supabase Storage (HTTP {exc.code}).') from None
        except URLError:
            raise OSError('Supabase Storage is unreachable.') from None

    def delete(self, name):
        if not name:
            return
        req = Request(self._object_url(name), headers=self._headers(), method='DELETE')
        try:
            with urlopen(req, timeout=self.timeout):
                return
        except (HTTPError, URLError):
            return

    def exists(self, name):
        if not name:
            return False
        req = Request(self._object_url(name), headers=self._headers(), method='HEAD')
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                return 200 <= resp.status < 300
        except HTTPError:
            return False
        except URLError:
            return False

    def size(self, name):
        req = Request(self._object_url(name), headers=self._headers(), method='HEAD')
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                return int(resp.headers.get('Content-Length', 0))
        except (HTTPError, URLError, ValueError):
            return 0

    def url(self, name):
        return self._public_object_url(name)
