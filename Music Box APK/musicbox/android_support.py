"""Android-specific media access kept isolated from the desktop code paths."""
from pathlib import Path


SUPPORTED_MEDIA = {
    '.mp3', '.wav', '.ogg', '.m4a', '.lrc', '.txt',
    '.png', '.jpg', '.jpeg', '.webp',
}


def android_data_directory():
    """Return writable app-private storage on Android."""
    from android.storage import app_storage_path

    return Path(app_storage_path()) / 'data'


class AndroidMediaSound:
    """Small adapter exposing Android MediaPlayer through Kivy's sound API."""

    def __init__(self, media_player):
        self._player = media_player

    @property
    def length(self):
        return max(0.0, float(self._player.getDuration()) / 1000.0)

    @property
    def state(self):
        return 'play' if self._player.isPlaying() else 'stop'

    @property
    def volume(self):
        return getattr(self, '_volume', 1.0)

    @volume.setter
    def volume(self, value):
        self._volume = max(0.0, min(1.0, float(value)))
        self._player.setVolume(self._volume, self._volume)

    def play(self):
        self._player.start()

    def pause(self):
        if self._player.isPlaying():
            self._player.pause()

    def stop(self):
        self.pause()
        self.seek(0)

    def seek(self, position):
        self._player.seekTo(max(0, int(float(position) * 1000)))

    def get_pos(self):
        return max(0.0, float(self._player.getCurrentPosition()) / 1000.0)

    def release(self):
        self._player.release()


def load_android_sound(path):
    """Prepare a local file with Android's native decoder (including AAC/M4A)."""
    from jnius import autoclass

    MediaPlayer = autoclass('android.media.MediaPlayer')
    player = MediaPlayer()
    try:
        player.setDataSource(str(path))
        player.prepare()
    except Exception:
        player.release()
        raise
    return AndroidMediaSound(player)


def pick_android_documents(mime_type, allow_multiple, callback):
    """Open Android's Storage Access Framework picker and return content URIs."""
    from android import activity
    from jnius import autoclass

    Intent = autoclass('android.content.Intent')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    request_code = 48127

    def on_activity_result(code, result_code, data):
        if code != request_code:
            return
        activity.unbind(on_activity_result=on_activity_result)
        if result_code != -1 or data is None:
            callback([])
            return
        uris = []
        clip = data.getClipData()
        if clip is not None:
            for index in range(clip.getItemCount()):
                uris.append(clip.getItemAt(index).getUri())
        else:
            uri = data.getData()
            if uri is not None:
                uris.append(uri)
        callback(uris)

    intent = Intent(Intent.ACTION_OPEN_DOCUMENT)
    intent.addCategory(Intent.CATEGORY_OPENABLE)
    intent.setType(mime_type)
    intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, bool(allow_multiple))
    activity.bind(on_activity_result=on_activity_result)
    try:
        PythonActivity.mActivity.startActivityForResult(intent, request_code)
    except Exception:
        activity.unbind(on_activity_result=on_activity_result)
        raise


def copy_android_documents(uris, destination, allowed_extensions):
    """Copy selected SAF content into app storage; return copied names and errors."""
    from jnius import autoclass, jarray

    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    OpenableColumns = autoclass('android.provider.OpenableColumns')
    context = PythonActivity.mActivity
    resolver = context.getContentResolver()
    target_dir = Path(destination)
    target_dir.mkdir(parents=True, exist_ok=True)
    extensions = {suffix.lower() for suffix in allowed_extensions}
    copied, skipped, errors = [], 0, []

    for uri in uris:
        cursor = stream = None
        temporary = None
        try:
            cursor = resolver.query(uri, [OpenableColumns.DISPLAY_NAME], None, None, None)
            name = ''
            if cursor is not None and cursor.moveToFirst():
                column = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                if column >= 0:
                    name = str(cursor.getString(column) or '')
            name = Path(name).name
            suffix = Path(name).suffix.lower()
            mime_type = str(resolver.getType(uri) or '').lower()
            if suffix not in extensions:
                suffix = {
                    'audio/mpeg': '.mp3',
                    'audio/mp4': '.m4a',
                    'audio/ogg': '.ogg',
                    'audio/wav': '.wav',
                    'audio/x-wav': '.wav',
                    'image/jpeg': '.jpg',
                    'image/png': '.png',
                    'image/webp': '.webp',
                    'text/plain': '.txt',
                }.get(mime_type, '')
                if suffix:
                    name = Path(name).stem + suffix
            if not name or suffix not in extensions:
                skipped += 1
                continue

            stem = Path(name).stem
            target = target_dir / name
            counter = 2
            while target.exists():
                target = target_dir / f'{stem} ({counter}){suffix}'
                counter += 1
            temporary = target.with_name(target.name + '.part')
            stream = resolver.openInputStream(uri)
            if stream is None:
                raise OSError(f'No se pudo leer {name}.')
            buffer = jarray('b')([0] * 8192)
            with temporary.open('wb') as output:
                while True:
                    count = stream.read(buffer)
                    if count < 0:
                        break
                    output.write(bytes(value & 0xff for value in buffer[:count]))
            temporary.replace(target)
            copied.append(target)
        except Exception as exc:
            errors.append(str(exc))
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError as cleanup_error:
                    errors.append(str(cleanup_error))
        finally:
            for resource in (stream, cursor):
                if resource is not None:
                    try:
                        resource.close()
                    except Exception as exc:
                        errors.append(str(exc))
    return copied, skipped, errors
